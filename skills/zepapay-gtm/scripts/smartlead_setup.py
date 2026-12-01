#!/usr/bin/env python3
"""Get draft campaigns ready and, on the rep's confirmation, start them: attach
mailboxes, send a test email, apply the sending settings, start.

  smartlead_setup.py <run_dir> status
  smartlead_setup.py <run_dir> attach   --mailboxes a@brand.com,b@brand.com [--apply]
  smartlead_setup.py <run_dir> test     --to rep@company.com [--send]
  smartlead_setup.py <run_dir> settings --timezone Europe/Berlin [--apply]
  smartlead_setup.py <run_dir> start    [--confirmed]

Each command works on the campaigns listed in <run_dir>/push_result.json, the
file smartlead_push.py wrote when it created them. Add --campaign "<name or id>"
to work on one of them only.

Without --apply (--send for test, --confirmed for start) a command only reads
from Smartlead and prints what it would do.

start sends real email to real people and cannot be undone. Run it with
--confirmed only after the rep asked in the chat for these campaigns to be
started and then said yes to the list that `start` printed. It refuses a
campaign that has TEST in its name, no ready mailbox, no schedule, no leads or
no recorded test email, and it starts nothing if any campaign in the list is
refused.

What this script will not do, by design:

- It never pauses or stops a campaign. That is the rep's own action in
  Smartlead.
- It never deletes anything and never detaches a mailbox.
- It only touches campaigns this skill created (push_result.json), and only
  while they are still drafts.
- It only attaches mailboxes that pass the warmup check in
  smartlead_mailboxes.py.
- A test email goes to the --to address only, never to a lead.

The API key comes from SMARTLEAD_API_KEY or a .env file in the project folder.
Standard library only.
"""
import argparse
import datetime as dt
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import smartlead_mailboxes as boxes  # noqa: E402  (same folder; read-only helpers)

BASE = "https://server.smartlead.ai/api/v1"
DAY_NAMES = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
CAMPAIGN_URL = "https://app.smartlead.ai/app/email-campaign/%s/analytics"


def call(method, path, key, payload=None, query=None):
    """One Smartlead request. Exits with a plain message on any failure."""
    url = "%s%s?%s" % (BASE, path, urllib.parse.urlencode(dict(query or {}, api_key=key)))
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    for attempt in range(5):
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Content-Type": "application/json",
                                              "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                time.sleep(0.25)  # stay under Smartlead's rate limit
                return json.loads(resp.read().decode("utf-8") or "{}")
        except urllib.error.HTTPError as err:
            if err.code == 429 and attempt < 4:
                time.sleep(2 + attempt * 2)
                continue
            detail = err.read().decode("utf-8", "replace")[:400]
            # Never echo the URL: it carries the API key.
            sys.exit("Smartlead returned %s on %s %s: %s" % (err.code, method, path, detail))
        except (urllib.error.URLError, socket.timeout, TimeoutError) as err:
            # Only retry reads. A write that timed out may have gone through.
            if method == "GET" and attempt < 4:
                time.sleep(3)
                continue
            sys.exit("Could not reach Smartlead (%s %s): %s" % (method, path, getattr(err, "reason", err)))


def run_campaigns(run_dir, only):
    """The campaigns this skill created for the run, as [(name, id)]."""
    path = os.path.join(run_dir, "push_result.json")
    if not os.path.isfile(path):
        sys.exit("No push_result.json in %s. Load the campaigns first (smartlead_push.py --push); "
                 "this script only works on campaigns the skill created." % run_dir)
    with open(path, encoding="utf-8") as fh:
        done = json.load(fh)
    found = [(name, entry.get("campaign_id")) for name, entry in done.items() if entry.get("campaign_id")]
    if only:
        found = [(n, c) for n, c in found if only == n or only == str(c)]
        if not found:
            sys.exit('"%s" is not a campaign of this run. The run has: %s'
                     % (only, "; ".join("%s (%s)" % (n, c) for n, c in run_campaigns(run_dir, None))))
    if not found:
        sys.exit("push_result.json lists no campaigns.")
    return found


def draft_or_stop(key, name, cid):
    """Return the campaign, or stop if it is anything but a draft."""
    camp = call("GET", "/campaigns/%s" % cid, key)
    status = (camp.get("status") or "").upper()
    if status != "DRAFTED":
        sys.exit("%s (%s) is %s, not a draft. This script only changes drafts; a campaign that has "
                 "been started is changed in Smartlead by the rep." % (name, cid, status or "in an unknown state"))
    return camp


def attached(key, cid):
    res = call("GET", "/campaigns/%s/email-accounts" % cid, key)
    return res if isinstance(res, list) else []


def schedule_text(camp):
    cron = camp.get("scheduler_cron_value") or {}
    if not cron:
        return "no schedule"
    days = ", ".join(DAY_NAMES[d] for d in cron.get("days") or [] if isinstance(d, int) and 0 <= d <= 6)
    return "%s, %s to %s, %s" % (days, cron.get("startHour"), cron.get("endHour"), cron.get("tz"))


def tracking_text(camp):
    off = set(camp.get("track_settings") or [])
    return "opens %s, clicks %s" % ("off" if "DONT_TRACK_EMAIL_OPEN" in off else "on",
                                    "off" if "DONT_TRACK_LINK_CLICK" in off else "on")


def read_result(run_dir):
    """What this script has done for the run so far, by campaign name."""
    path = os.path.join(run_dir, "setup_result.json")
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_result(run_dir, name, cid, **fields):
    path = os.path.join(run_dir, "setup_result.json")
    data = read_result(run_dir)
    entry = data.setdefault(name, {"campaign_id": cid})
    for field, value in fields.items():
        if field == "tests":
            entry.setdefault("tests", []).extend(value)
        else:
            entry[field] = value
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


# ---------------------------------------------------------------- status

def cmd_status(args, key):
    record = read_result(args.run_dir)
    for name, cid in run_campaigns(args.run_dir, args.campaign):
        camp = call("GET", "/campaigns/%s" % cid, key)
        tests = (record.get(name) or {}).get("tests") or []
        mail = [a.get("from_email") for a in attached(key, cid)]
        leads = call("GET", "/campaigns/%s/leads" % cid, key, None, {"offset": 0, "limit": 1}).get("total_leads")
        print("%s\n   %s" % (name, CAMPAIGN_URL % cid))
        print("   status: %s | leads: %s" % (camp.get("status"), leads))
        print("   mailboxes: %s" % (", ".join(mail) if mail else "none attached"))
        print("   schedule: %s" % schedule_text(camp))
        print("   %s min between emails | %s new leads a day | tracking: %s | stops on: %s"
              % (camp.get("min_time_btwn_emails"), camp.get("max_leads_per_day"),
                 tracking_text(camp), (camp.get("stop_lead_settings") or "").replace("_", " ").lower()))
        print("   test email: %s" % ("%d sent, the last at %s" % (len(tests), tests[-1].get("at"))
                                     if tests else "none sent from this run folder"))
    print("\nRead only. Nothing was changed.")


# ---------------------------------------------------------------- attach

def cmd_attach(args, key):
    wanted = [m.strip().lower() for m in args.mailboxes.split(",") if m.strip()]
    if not wanted:
        sys.exit("Name at least one mailbox: --mailboxes a@brand.com,b@brand.com")

    today = dt.date.today()
    by_email = {(b.get("from_email") or "").lower(): b for b in boxes.all_mailboxes(key)}
    problems, chosen = [], []
    for email in wanted:
        box = by_email.get(email)
        if not box:
            problems.append("%s: no such mailbox in Smartlead" % email)
            continue
        verdict = boxes.judge(box, today, args.min_reputation, args.min_days)
        if verdict["ready"] != "yes":
            problems.append("%s: not ready (%s)" % (email, verdict["why_not"]))
            continue
        chosen.append((email, box.get("id"), verdict))
    if problems:
        sys.exit("Nothing was attached. Fix the list first:\n   " + "\n   ".join(problems))

    domains = sorted({email.split("@")[-1] for email, _, _ in chosen})
    if len(domains) > 1:
        print("WARNING: these mailboxes are on %d domains (%s). A campaign should send from its "
              "brand's own domain only." % (len(domains), ", ".join(domains)))

    for name, cid in run_campaigns(args.run_dir, args.campaign):
        draft_or_stop(key, name, cid)
        have = {(a.get("from_email") or "").lower() for a in attached(key, cid)}
        new = [(email, bid) for email, bid, _ in chosen if email not in have]
        print("%s (%s)" % (name, cid))
        for email, _, verdict in chosen:
            print("   %-38s %s  reputation %s, %s days, %s/day"
                  % (email, "already attached" if email in have else "to attach     ",
                     verdict["reputation"], verdict["warmup_days"], verdict["daily_limit"]))
        if not new:
            print("   Nothing to do: all of them are attached.")
            continue
        if not args.apply:
            continue
        call("POST", "/campaigns/%s/email-accounts" % cid, key, {"email_account_ids": [bid for _, bid in new]})
        now = sorted((a.get("from_email") or "").lower() for a in attached(key, cid))
        missing = [email for email, _ in new if email not in now]
        if missing:
            sys.exit("   Smartlead accepted the request, but these are not on the campaign: %s" % ", ".join(missing))
        save_result(args.run_dir, name, cid, mailboxes=now)
        print("   Attached. The campaign now has %d mailbox(es): %s" % (len(now), ", ".join(now)))

    print("\nAttached. The campaigns are still drafts." if args.apply
          else "\nCheck only. Nothing was changed. Add --apply to attach.")


# ---------------------------------------------------------------- settings

def cmd_settings(args, key):
    try:
        days = sorted({int(d) for d in args.days.split(",")})
    except ValueError:
        sys.exit("--days is a list of numbers, 0 for Sunday to 6 for Saturday: 1,2,3,4,5")
    if not days or days[0] < 0 or days[-1] > 6:
        sys.exit("--days is a list of numbers, 0 for Sunday to 6 for Saturday: 1,2,3,4,5")
    for label, value in (("--start", args.start), ("--end", args.end)):
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", value):
            sys.exit("%s must be a 24-hour time like 09:00, not %s" % (label, value))
    if args.start >= args.end:
        sys.exit("--start (%s) must be earlier than --end (%s)" % (args.start, args.end))
    try:
        import zoneinfo
        zoneinfo.ZoneInfo(args.timezone)
    except ImportError:
        pass
    except Exception:
        sys.exit('"%s" is not a timezone name. Use one like Europe/Berlin or America/New_York.' % args.timezone)
    if not 0 <= args.follow_up_percent <= 100:
        sys.exit("--follow-up-percent is a number from 0 to 100.")

    track = [flag for flag, off in (("DONT_TRACK_EMAIL_OPEN", args.no_open_tracking),
                                    ("DONT_TRACK_LINK_CLICK", args.no_click_tracking)) if off]
    # The live API takes these fields at the top level, with days_of_the_week.
    # Smartlead's reference page shows a {"schedule": {...}} wrapper with "days";
    # the API answers 400 to that (tried 2026-11-28).
    schedule = {"timezone": args.timezone, "days_of_the_week": days, "start_hour": args.start,
                "end_hour": args.end, "min_time_btw_emails": args.gap}
    settings ={"track_settings": track, "stop_lead_settings": "REPLY_TO_AN_EMAIL",
                "send_as_plain_text": bool(args.plain_text), "follow_up_percentage": args.follow_up_percent}

    print("Settings to apply:")
    print("   days: %s | hours: %s to %s | timezone: %s" % (", ".join(DAY_NAMES[d] for d in days), args.start, args.end, args.timezone))
    print("   %d min between emails | new leads a day: %s" % (args.gap, args.max_new_leads or "left as it is"))
    print("   tracking: opens %s, clicks %s | plain text: %s | follow-ups: %d%% | stops when the lead replies"
          % ("off" if args.no_open_tracking else "on", "off" if args.no_click_tracking else "on",
             "yes" if args.plain_text else "no", args.follow_up_percent))

    for name, cid in run_campaigns(args.run_dir, args.campaign):
        before = draft_or_stop(key, name, cid)
        print("\n%s (%s)\n   now: %s" % (name, cid, schedule_text(before)))
        if not args.apply:
            continue
        # Keep the campaign's own number of new leads a day unless the rep's rules give one.
        call("POST", "/campaigns/%s/schedule" % cid, key, dict(
            schedule, max_new_leads_per_day=args.max_new_leads or before.get("max_leads_per_day") or 100))
        call("POST", "/campaigns/%s/settings" % cid, key, settings)

        # Read it back: Smartlead answers "ok" even for fields it ignored.
        after = call("GET", "/campaigns/%s" % cid, key)
        cron = after.get("scheduler_cron_value") or {}
        checks = [("timezone", cron.get("tz"), args.timezone),
                  ("days", sorted(cron.get("days") or []), days),
                  ("start", cron.get("startHour"), args.start),
                  ("end", cron.get("endHour"), args.end),
                  ("minutes between emails", after.get("min_time_btwn_emails"), args.gap),
                  ("tracking", sorted(after.get("track_settings") or []), sorted(track)),
                  ("stop on reply", after.get("stop_lead_settings"), "REPLY_TO_AN_EMAIL"),
                  ("plain text", bool(after.get("send_as_plain_text")), bool(args.plain_text)),
                  ("follow-up percent", after.get("follow_up_percentage"), args.follow_up_percent)]
        if args.max_new_leads:
            checks.append(("new leads a day", after.get("max_leads_per_day"), args.max_new_leads))
        wrong = ["%s is %s, wanted %s" % (label, got, want) for label, got, want in checks if got != want]
        print("   set: %s" % schedule_text(after))
        if wrong:
            sys.exit("   NOT APPLIED on this campaign: " + "; ".join(wrong))
        save_result(args.run_dir, name, cid, settings={
            "schedule": schedule_text(after), "minutes_between_emails": after.get("min_time_btwn_emails"),
            "new_leads_a_day": after.get("max_leads_per_day"), "tracking": tracking_text(after),
            "plain_text": bool(after.get("send_as_plain_text")),
            "follow_up_percent": after.get("follow_up_percentage")})
        print("   Applied and read back.")

    print("\nApplied. The campaigns are still drafts, and start only when the rep asks for it." if args.apply
          else "\nCheck only. Nothing was changed. Add --apply to apply.")


# ---------------------------------------------------------------- test email

def lead_emails(key, cid):
    """Every lead of the campaign as [(lead id, email, company)]."""
    out, offset = [], 0
    while True:
        page = call("GET", "/campaigns/%s/leads" % cid, key, None, {"offset": offset, "limit": 100})
        rows = page.get("data") or []
        for row in rows:
            lead = row.get("lead") or {}
            out.append((lead.get("id"), (lead.get("email") or "").lower(), lead.get("company_name") or ""))
        offset += 100
        if len(rows) < 100 or offset >= int(page.get("total_leads") or 0):
            return out


def cmd_test(args, key):
    to = args.to.strip().lower()
    if not re.fullmatch(r"[^@\s,]+@[^@\s,]+\.[^@\s,]+", to):
        sys.exit("--to must be one email address: the rep's own.")

    for name, cid in run_campaigns(args.run_dir, args.campaign):
        draft_or_stop(key, name, cid)
        mailboxes = attached(key, cid)
        if not mailboxes:
            sys.exit("%s (%s) has no mailbox attached, so it cannot send a test. Attach mailboxes first." % (name, cid))
        sender = mailboxes[0]
        if args.sender:
            match = [m for m in mailboxes if (m.get("from_email") or "").lower() == args.sender.strip().lower()]
            if not match:
                sys.exit("%s is not attached to %s. Attached: %s"
                         % (args.sender, name, ", ".join(m.get("from_email") or "" for m in mailboxes)))
            sender = match[0]

        leads = lead_emails(key, cid)
        if not leads:
            sys.exit("%s (%s) has no leads, so there is nothing to fill the merge fields from." % (name, cid))
        if to in {email for _, email, _ in leads}:
            sys.exit("%s is a lead in %s. A test email goes to the rep's own address, never to a lead." % (to, name))
        lead_id, _, company = leads[0]

        numbers = sorted(s.get("seq_number") for s in call("GET", "/campaigns/%s/sequences" % cid, key)
                         if s.get("seq_number"))
        if args.email:
            if args.email not in numbers:
                sys.exit("%s has emails %s, not email %d." % (name, numbers, args.email))
            numbers = [args.email]

        print("%s (%s)" % (name, cid))
        print("   to: %s | from: %s | merge fields from the lead at: %s" % (to, sender.get("from_email"), company or "(no company name)"))
        sent = []
        for number in numbers:
            if not args.send:
                print("   email %d: would be sent" % number)
                continue
            res = call("POST", "/campaigns/%s/send-test-email" % cid, key, {
                "leadId": lead_id, "sequenceNumber": number,
                "selectedEmailAccountId": sender.get("id"),
                # Always set. Without it Smartlead may fall back to the lead's own address.
                "customEmailAddress": to})
            ok = res.get("success") or res.get("ok")
            print("   email %d: %s" % (number, "sent" if ok else "Smartlead did not confirm: %s" % json.dumps(res)[:200]))
            if not ok:
                sys.exit("Stopped. Check the campaign in Smartlead before trying again.")
            sent.append({"email": number, "to": to, "from": sender.get("from_email"),
                         "at": dt.datetime.now().isoformat(timespec="seconds")})
        if sent:
            save_result(args.run_dir, name, cid, tests=sent)

    print("\nTest emails sent to %s. The campaigns are still drafts. Next: the rep reads the test, "
          "then the timing is set." % to if args.send
          else "\nCheck only. Nothing was sent. Add --send to send the test emails.")


# ---------------------------------------------------------------- start

def is_test_name(name):
    """True when TEST is one part of '<List> | TEST | <Brand> | <Segment>'."""
    return "TEST" in [part.strip().upper() for part in (name or "").split("|")]


def cmd_start(args, key):
    today = dt.date.today()
    by_email = {(b.get("from_email") or "").lower(): b for b in boxes.all_mailboxes(key)}
    record = read_result(args.run_dir)

    # Check every campaign before starting any: one refusal and nothing starts.
    to_start, problems = [], []
    for name, cid in run_campaigns(args.run_dir, args.campaign):
        camp = call("GET", "/campaigns/%s" % cid, key)
        status = (camp.get("status") or "").upper()
        print("%s (%s)\n   %s" % (name, cid, CAMPAIGN_URL % cid))
        if status == "ACTIVE":
            print("   Already started. Nothing to do.")
            continue
        why = []
        if status != "DRAFTED":
            why.append("it is %s, not a draft" % (status or "in an unknown state"))
        if is_test_name(camp.get("name") or name):
            why.append("it has TEST in its name, and a test campaign is never started")

        mailboxes = [(a.get("from_email") or "").lower() for a in attached(key, cid)]
        if not mailboxes:
            why.append("no mailbox is attached")
        for email in mailboxes:
            box = by_email.get(email)
            verdict = boxes.judge(box, today, args.min_reputation, args.min_days) if box else None
            if not verdict or verdict["ready"] != "yes":
                why.append("mailbox %s is not ready (%s)" % (email, verdict["why_not"] if verdict else "not found"))

        if not camp.get("scheduler_cron_value"):
            why.append("it has no schedule")
        leads = int(call("GET", "/campaigns/%s/leads" % cid, key, None,
                         {"offset": 0, "limit": 1}).get("total_leads") or 0)
        if not leads:
            why.append("it has no leads")
        emails = [s for s in call("GET", "/campaigns/%s/sequences" % cid, key) if s.get("seq_number")]
        if not emails:
            why.append("it has no emails")
        tests = (record.get(name) or {}).get("tests") or []
        if not tests:
            why.append("no test email was sent for it from this run folder")

        print("   leads: %d | emails in the sequence: %d" % (leads, len(emails)))
        print("   mailboxes: %s" % (", ".join(mailboxes) if mailboxes else "none attached"))
        print("   schedule: %s" % schedule_text(camp))
        print("   %s min between emails | %s new leads a day"
              % (camp.get("min_time_btwn_emails"), camp.get("max_leads_per_day")))
        print("   test email: %s" % ("sent, the last at %s" % tests[-1].get("at") if tests else "none"))
        if why:
            problems.append((name, why))
            print("   CANNOT START: " + "; ".join(why))
        else:
            to_start.append((name, cid))

    if problems:
        sys.exit("\nNothing was started. Fix these first:\n   "
                 + "\n   ".join("%s: %s" % (name, "; ".join(why)) for name, why in problems))
    if not to_start:
        print("\nNothing to start.")
        return
    if not args.confirmed:
        print("\nCheck only. Nothing was started. Starting sends real email to these leads and cannot "
              "be undone. Add --confirmed only after the rep asked for it in the chat and said yes "
              "to this list.")
        return

    for name, cid in to_start:
        call("POST", "/campaigns/%s/status" % cid, key, {"status": "START"})
        # Read it back: only Smartlead's own status says whether it started.
        status = ""
        for _ in range(3):
            status = (call("GET", "/campaigns/%s" % cid, key).get("status") or "").upper()
            if status == "ACTIVE":
                break
            time.sleep(2)
        if status != "ACTIVE":
            sys.exit("%s (%s): Smartlead took the request, but the campaign reads %s. Check it in "
                     "Smartlead before trying again; do not run start a second time blind."
                     % (name, cid, status or "an unknown state"))
        save_result(args.run_dir, name, cid, started_at=dt.datetime.now().isoformat(timespec="seconds"))
        print("Started: %s (%s)" % (name, cid))

    print("\nStarted %d campaign(s). Sending begins in the next sending window. Pausing or stopping "
          "is done in Smartlead." % len(to_start))


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dir", help="the run folder, e.g. gtm-runs/forex-cyprus")
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("--campaign", help="work on this campaign only (its name or id)")
        return p

    common(sub.add_parser("status", help="show each campaign's mailboxes, schedule and settings (read-only)"))

    p = common(sub.add_parser("attach", help="attach ready mailboxes"))
    p.add_argument("--mailboxes", required=True, help="the mailboxes the rep confirmed, comma separated")
    p.add_argument("--min-reputation", type=float, default=95)
    p.add_argument("--min-days", type=int, default=14)
    p.add_argument("--apply", action="store_true", help="attach them (without this, check only)")

    p = common(sub.add_parser("settings", help="apply the schedule and sending settings"))
    p.add_argument("--timezone", required=True, help="where the leads are, e.g. Europe/Berlin")
    p.add_argument("--days", default="1,2,3,4,5", help="0 Sunday to 6 Saturday (default Monday to Friday)")
    p.add_argument("--start", default="09:00")
    p.add_argument("--end", default="18:00")
    p.add_argument("--gap", type=int, default=10, help="minutes between two emails")
    p.add_argument("--max-new-leads", type=int, default=0, help="new leads contacted per day")
    p.add_argument("--no-open-tracking", action="store_true")
    p.add_argument("--no-click-tracking", action="store_true")
    p.add_argument("--plain-text", action="store_true")
    p.add_argument("--follow-up-percent", type=int, default=100)
    p.add_argument("--apply", action="store_true", help="apply them (without this, check only)")

    p = common(sub.add_parser("test", help="send a test email to the rep"))
    p.add_argument("--to", required=True, help="the rep's own email address")
    p.add_argument("--from", dest="sender", help="which attached mailbox sends it (default: the first)")
    p.add_argument("--email", type=int, help="send only this email of the sequence (default: all)")
    p.add_argument("--send", action="store_true", help="send (without this, check only)")

    p = common(sub.add_parser("start", help="start the campaigns, after the rep's confirmation"))
    p.add_argument("--min-reputation", type=float, default=95)
    p.add_argument("--min-days", type=int, default=14)
    p.add_argument("--confirmed", action="store_true",
                   help="start them: only after the rep asked in the chat and said yes to the list "
                        "(without this, check only)")

    args = parser.parse_args()
    key = boxes.api_key()
    {"status": cmd_status, "attach": cmd_attach, "settings": cmd_settings, "test": cmd_test,
     "start": cmd_start}[args.command](args, key)


if __name__ == "__main__":
    main()
