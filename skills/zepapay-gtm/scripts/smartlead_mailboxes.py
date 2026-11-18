#!/usr/bin/env python3
"""List the Smartlead mailboxes and say which are warmed up. Read-only.

  smartlead_mailboxes.py [--out <run_dir>] [--min-reputation 95] [--min-days 14]

A mailbox counts as ready when warmup is on, its warmup reputation is at least
--min-reputation, warmup has run for at least --min-days, and it connects for
both sending and receiving. With --out, the table is also saved as
<run_dir>/mailboxes.csv.

This script only reads from Smartlead; it changes nothing there.

The API key comes from SMARTLEAD_API_KEY or a .env file in the project folder.
"""
import argparse
import csv
import datetime as dt
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://server.smartlead.ai/api/v1"


def api_key():
    key = os.environ.get("SMARTLEAD_API_KEY", "").strip()
    folder = os.getcwd()
    while not key:
        path = os.path.join(folder, ".env")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    name, _, value = line.strip().partition("=")
                    if name.strip() == "SMARTLEAD_API_KEY":
                        key = value.strip().strip("'\"")
        parent = os.path.dirname(folder)
        if parent == folder:
            break
        folder = parent
    if not key:
        sys.exit("SMARTLEAD_API_KEY is not set. Put it in a .env file in the project folder.")
    return key


def get(path, key, **query):
    query["api_key"] = key
    url = "%s%s?%s" % (BASE, path, urllib.parse.urlencode(query))
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                time.sleep(0.25)  # stay under Smartlead's rate limit
                return json.loads(resp.read().decode("utf-8") or "[]")
        except urllib.error.HTTPError as err:
            if err.code == 429 and attempt < 4:
                time.sleep(2 + attempt * 2)
                continue
            # Never echo the URL: it carries the API key.
            sys.exit("Smartlead returned %s on GET %s" % (err.code, path))
        except (urllib.error.URLError, socket.timeout, TimeoutError) as err:
            if attempt < 4:
                time.sleep(3)
                continue
            sys.exit("Could not reach Smartlead (GET %s): %s" % (path, getattr(err, "reason", err)))


def all_mailboxes(key):
    out, offset = [], 0
    while True:
        page = get("/email-accounts", key, offset=offset, limit=100)
        if not isinstance(page, list) or not page:
            return out
        out.extend(page)
        if len(page) < 100:
            return out
        offset += 100


def percent(value):
    try:
        return float(str(value).strip().rstrip("%"))
    except ValueError:
        return None


def judge(box, today, min_reputation, min_days):
    warm = box.get("warmup_details") or {}
    reputation = percent(warm.get("warmup_reputation"))
    days = None
    started = (warm.get("warmup_created_at") or "")[:10]
    if started:
        try:
            days = (today - dt.date.fromisoformat(started)).days
        except ValueError:
            pass

    reasons = []
    if not box.get("is_smtp_success"):
        reasons.append("cannot send (connection failed)")
    if not box.get("is_imap_success"):
        reasons.append("cannot receive (connection failed)")
    if not warm:
        reasons.append("warmup not set up")
    elif (warm.get("status") or "").upper() != "ACTIVE":
        reasons.append("warmup is %s" % (warm.get("status") or "off").lower())
    else:
        if warm.get("blocked_reason"):
            # Smartlead stores the whole bounce email here; keep the first line.
            first = str(warm["blocked_reason"]).strip().splitlines()[0]
            reasons.append("warmup blocked: %s" % first[:140].rstrip(" -"))
        if reputation is None:
            reasons.append("no reputation score yet")
        elif reputation < min_reputation:
            reasons.append("reputation %g%%, needs %g%%" % (reputation, min_reputation))
        if days is None:
            reasons.append("warmup start date unknown")
        elif days < min_days:
            reasons.append("warming for %d days, needs %d" % (days, min_days))

    email = box.get("from_email") or ""
    return {
        "mailbox": email,
        "domain": email.split("@")[-1],
        "ready": "no" if reasons else "yes",
        "why_not": "; ".join(reasons),
        "warmup": (warm.get("status") or "not set up").lower(),
        "reputation": "" if reputation is None else "%g%%" % reputation,
        "warmup_days": "" if days is None else days,
        "daily_limit": box.get("message_per_day") or 0,
        "campaigns": box.get("campaign_count") or 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", help="run folder to save mailboxes.csv in")
    parser.add_argument("--min-reputation", type=float, default=95)
    parser.add_argument("--min-days", type=int, default=14)
    args = parser.parse_args()

    today = dt.date.today()
    rows = [judge(box, today, args.min_reputation, args.min_days) for box in all_mailboxes(api_key())]
    rows.sort(key=lambda r: (r["ready"] == "yes", r["domain"], r["mailbox"]))

    if args.out:
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, "mailboxes.csv"), "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["mailbox"])
            writer.writeheader()
            writer.writerows(rows)

    ready = [r for r in rows if r["ready"] == "yes"]
    print(json.dumps({
        "mailboxes": len(rows),
        "domains": len({r["domain"] for r in rows}),
        "ready": len(ready),
        "not_ready": [{"mailbox": r["mailbox"], "why": r["why_not"]} for r in rows if r["ready"] == "no"],
        "daily_limit_of_ready_mailboxes": sum(int(r["daily_limit"]) for r in ready),
        "rule": "warmup on, reputation >= %g%%, warming >= %d days, sending and receiving connect"
                % (args.min_reputation, args.min_days),
        "file": "mailboxes.csv" if args.out else None,
    }, indent=2, ensure_ascii=False))
    for r in rows:
        print("%-3s  %-38s  %-10s  %5s  %3s days  %3s/day  %s" % (
            r["ready"], r["mailbox"], r["warmup"], r["reputation"], r["warmup_days"],
            r["daily_limit"], r["why_not"]))


if __name__ == "__main__":
    main()
