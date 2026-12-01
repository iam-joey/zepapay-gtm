#!/usr/bin/env python3
"""Check a campaigns.json file and load it into Smartlead as draft campaigns.

  smartlead_push.py <run_dir>/campaigns.json           check only, sends nothing
  smartlead_push.py <run_dir>/campaigns.json --push    create the campaigns

With --push, each campaign is created in Smartlead, its emails are saved as
the sequence, and its leads are added. Campaigns stay in DRAFTED status: this
script never starts a campaign, attaches mailboxes or sets a schedule.
smartlead_setup.py does those, each on the rep's yes; a start also needs the
rep's own confirmation.

The API key is read from the SMARTLEAD_API_KEY environment variable.
Standard library only.
"""
import argparse
import csv
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://server.smartlead.ai/api/v1"
BATCH = 400  # Smartlead's documented limit of leads per request
MAX_WORDS = 110
STANDARD_VARS = {"first_name", "last_name", "email", "company_name", "website",
                 "location", "linkedin_profile", "phone_number", "company_url"}
LEAD_FIELDS = ("email", "first_name", "last_name", "company_name", "website",
               "location", "linkedin_profile")


def load_leads(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def body_to_html(body):
    """Blank line = new paragraph. Single newline = line break."""
    paragraphs = [p for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]
    return "".join("<p>%s</p>" % html.escape(p.strip(), quote=False).replace("\n", "<br>")
                   for p in paragraphs)


def check(plan, base_dir):
    """Return (errors, warnings, loaded) for the whole plan."""
    errors, warnings, loaded = [], [], []
    names = set()
    for camp in plan.get("campaigns", []):
        name = camp.get("name", "").strip()
        tag = name or "(unnamed campaign)"
        if not name:
            errors.append("A campaign has no name.")
        if name in names:
            errors.append("%s: campaign name is used twice." % tag)
        names.add(name)

        csv_path = os.path.join(base_dir, camp.get("leads_csv", ""))
        leads = []
        if not os.path.isfile(csv_path):
            errors.append("%s: leads file not found: %s" % (tag, csv_path))
        else:
            leads = load_leads(csv_path)
            if not leads:
                errors.append("%s: leads file is empty." % tag)
            bad = [l["email"] for l in leads
                   if (l.get("email_status") or "").strip().lower() != "verified"]
            if bad:
                errors.append("%s: %d leads are not marked Verified, e.g. %s. Only verified "
                              "addresses may be loaded." % (tag, len(bad), bad[0]))
        columns = set(leads[0].keys()) if leads else set()

        emails = camp.get("emails", [])
        strategies = [m.get("strategy", "").strip().lower() for m in emails]
        if any(strategies) and len(set(strategies)) < len(strategies):
            warnings.append("%s: two emails share a strategy. Each email should lead with a different problem." % tag)
        expected = plan.get("emails_per_campaign", 3)
        if len(emails) != expected:
            warnings.append("%s: has %d emails, expected %d. The default is 3; set "
                            "emails_per_campaign when the rep's rules say otherwise."
                            % (tag, len(emails), expected))
        for i, mail in enumerate(emails, 1):
            subject, body = mail.get("subject", ""), mail.get("body", "")
            where = "%s, email %d" % (tag, i)
            if i == 1 and not subject.strip():
                errors.append("%s: the first email needs a subject." % where)
            if not body.strip():
                errors.append("%s: body is empty." % where)
            if not isinstance(mail.get("delay_days"), int) or mail["delay_days"] < 0:
                errors.append("%s: delay_days must be a whole number of days." % where)
            for var in re.findall(r"\{\{\s*([^}]+?)\s*\}\}", subject + " " + body):
                if var not in STANDARD_VARS and var not in columns:
                    errors.append("%s: {{%s}} is not a Smartlead field or a column in the leads "
                                  "file, so it would send as blank." % (where, var))
                elif leads and var in columns:
                    empty = sum(1 for l in leads if not (l.get(var) or "").strip())
                    if empty:
                        warnings.append("%s: {{%s}} is blank for %d of %d leads."
                                        % (where, var, empty, len(leads)))
            if re.search(r"\[[^\]]*\]|\bTODO\b|XXX", body + subject):
                errors.append("%s: contains a placeholder that was never filled in." % where)
            words = len(re.sub(r"%signature%", "", body).split())
            if words > MAX_WORDS:
                warnings.append("%s: %d words. Keep it under %d." % (where, words, MAX_WORDS))
            if "%signature%" not in body:
                warnings.append("%s: no %%signature%% line." % where)
        loaded.append((camp, leads))
    if not plan.get("campaigns"):
        errors.append("campaigns.json has no campaigns.")
    return errors, warnings, loaded


def call(method, path, key, payload=None, query=None):
    url = "%s%s?%s" % (BASE, path, urllib.parse.urlencode(dict(query or {}, api_key=key)))
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json",
                                          "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", "replace")[:500]
        # Never echo the URL: it carries the API key.
        sys.exit("Smartlead returned %s on %s %s: %s" % (err.code, method, path, detail))
    except urllib.error.URLError as err:
        sys.exit("Could not reach Smartlead (%s %s): %s" % (method, path, err.reason))


def push(loaded, key, result_path, force, allow_contacted):
    done = {}
    if os.path.exists(result_path):
        with open(result_path, encoding="utf-8") as fh:
            done = json.load(fh)

    for camp, leads in loaded:
        name = camp["name"]
        if name in done and done[name].get("complete") and not force:
            print("Already pushed, skipping: %s (campaign id %s)" % (name, done[name]["campaign_id"]))
            continue

        entry = done.get(name, {})
        if not entry.get("campaign_id"):
            created = call("POST", "/campaigns/create", key, {"name": name})
            entry = {"campaign_id": created.get("id"), "added": 0, "skipped": 0, "complete": False}
            if not entry["campaign_id"]:
                sys.exit("Smartlead did not return a campaign id for %s: %s" % (name, created))
            done[name] = entry
            save(result_path, done)

        cid = entry["campaign_id"]
        if not entry.get("sequences_saved"):
            # Saving with id=None creates emails, so only ever do it once per campaign.
            call("POST", "/campaigns/%s/sequences" % cid, key, {"sequences": [{
                "id": None,
                "seq_number": i,
                "subject": mail.get("subject", ""),
                "email_body": body_to_html(mail["body"]),
                "seq_delay_details": {"delay_in_days": mail["delay_days"]},
            } for i, mail in enumerate(camp["emails"], 1)]})
            entry["sequences_saved"] = True
            save(result_path, done)

        turned_away = {}
        for start in range(0, len(leads), BATCH):
            chunk = leads[start:start + BATCH]
            res = call("POST", "/campaigns/%s/leads" % cid, key, {
                "lead_list": [dict(
                    {f: l.get(f, "") for f in LEAD_FIELDS if l.get(f)},
                    custom_fields={k: l[k] for k in ("job_title", "segment") if l.get(k)},
                ) for l in chunk],
                # In Smartlead's API, true means "leave these leads out".
                "settings": {
                    "ignore_global_block_list": True,
                    "ignore_unsubscribe_list": True,
                    "ignore_community_bounce_list": True,
                    "ignore_duplicate_leads_in_other_campaign": not allow_contacted,
                },
            })
            for field, label in (("skipped_in_other_campaign_count", "already in another campaign"),
                                 ("block_count", "on the block list"),
                                 ("bounce_count", "known to bounce"),
                                 ("duplicate_count", "duplicates"),
                                 ("invalid_email_count", "invalid addresses")):
                if int(res.get(field) or 0):
                    turned_away[label] = turned_away.get(label, 0) + int(res[field])
            if res.get("unsubscribed_leads"):
                turned_away["unsubscribed"] = turned_away.get("unsubscribed", 0) + len(res["unsubscribed_leads"])

        # Smartlead's reply counts what was uploaded, not what was kept, so read
        # the campaign back and report the number of leads really in it.
        in_campaign = int(call("GET", "/campaigns/%s/leads" % cid, key, None,
                               {"offset": 0, "limit": 1}).get("total_leads") or 0)
        entry.update(added=in_campaign, sent_for_loading=len(leads), turned_away=turned_away,
                     complete=in_campaign > 0)
        save(result_path, done)
        print("Draft campaign %s: %s\n   %d of %d leads are in the campaign%s"
              % (cid, name, in_campaign, len(leads),
                 "" if not turned_away else ". Smartlead left out: " +
                 ", ".join("%d %s" % (n, why) for why, n in turned_away.items())))
        if in_campaign == 0:
            print("   No leads went in. If they are already in another campaign and the rep wants "
                  "to email them again, run again with --allow-contacted.")

    print("\nAll campaigns are drafts. Next: check the mailboxes, then smartlead_setup.py "
          "attaches them, sends a test email and applies the settings. Nothing reaches a "
          "lead until a campaign is started, and that needs the rep's own confirmation.")


def write_preview(plan, loaded, path):
    """Write every email to a Markdown file a person can read in one pass."""
    lines = ["# %s: %s campaigns" % (plan.get("list_name", "Lead list"), plan.get("brand") or plan.get("product", "")), ""]
    day = 0
    for camp, leads in loaded:
        lines += ["## %s" % camp.get("name"), "", "%d leads" % len(leads), ""]
        day = 0
        for i, mail in enumerate(camp.get("emails", []), 1):
            day += mail.get("delay_days") or 0
            lines += ["### Email %d, day %d%s" % (i, day, ", strategy: " + mail["strategy"] if mail.get("strategy") else ""), "",
                      "**Subject:** %s" % (mail.get("subject") or "(same thread)"), "",
                      "```", mail.get("body", "").strip(), "```", ""]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def key_from_dotenv():
    """Look for SMARTLEAD_API_KEY in a .env file in this folder or any parent."""
    folder = os.getcwd()
    while True:
        path = os.path.join(folder, ".env")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    name, _, value = line.strip().partition("=")
                    if name.strip() == "SMARTLEAD_API_KEY":
                        return value.strip().strip("'\"")
        parent = os.path.dirname(folder)
        if parent == folder:
            return ""
        folder = parent


def save(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("campaigns_json")
    parser.add_argument("--push", action="store_true", help="create the draft campaigns in Smartlead")
    parser.add_argument("--allow-contacted", action="store_true",
                        help="also add leads that are already in another Smartlead campaign "
                             "(needed when re-working a list with a new angle)")
    parser.add_argument("--force", action="store_true", help="push again even if push_result.json says it is done")
    args = parser.parse_args()

    with open(args.campaigns_json, encoding="utf-8") as fh:
        plan = json.load(fh)
    base_dir = os.path.dirname(os.path.abspath(args.campaigns_json))
    errors, warnings, loaded = check(plan, base_dir)

    for camp, leads in loaded:
        print("%s: %d leads, %d emails" % (camp.get("name"), len(leads), len(camp.get("emails", []))))
        for i, mail in enumerate(camp.get("emails", []), 1):
            print("   %d. day +%s  %-18s %s" % (i, mail.get("delay_days"), "[%s]" % mail.get("strategy", "no strategy"),
                                              mail.get("subject") or "(same thread)"))
    for w in warnings:
        print("WARNING: " + w)
    for e in errors:
        print("ERROR: " + e)
    if errors:
        sys.exit("\n%d problem(s) to fix before this can be pushed." % len(errors))
    preview = os.path.join(base_dir, "campaigns_preview.md")
    write_preview(plan, loaded, preview)
    if not args.push:
        print("\nCheck passed. Nothing was sent to Smartlead.")
        print("Readable copy of every email: %s" % preview)
        return

    key = os.environ.get("SMARTLEAD_API_KEY", "").strip() or key_from_dotenv()
    if not key:
        sys.exit("SMARTLEAD_API_KEY is not set. Get the key from Smartlead > Settings > API Keys "
                 "and put it in a .env file in the project folder: SMARTLEAD_API_KEY=your-key")
    push(loaded, key, os.path.join(base_dir, "push_result.json"), args.force, args.allow_contacted)


if __name__ == "__main__":
    main()
