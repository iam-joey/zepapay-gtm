#!/usr/bin/env python3
"""Look up what Smartlead already knows about the leads in a run. Read-only.

  smartlead_history.py <run_dir>

Reads <run_dir>/leads_tagged.csv, checks every existing Smartlead campaign for
those email addresses, and writes <run_dir>/smartlead_history.csv with one row
per lead that has been in a campaign before: which campaigns, and whether the
address bounced, replied or unsubscribed.

'leads.py build' picks this file up and leaves out bounced, unsubscribed and
replied leads. This script only reads from Smartlead; it changes nothing there.

The API key comes from SMARTLEAD_API_KEY or a .env file in the project folder.
"""
import csv
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict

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
                return json.loads(resp.read().decode("utf-8") or "{}")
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


def pages(path, key, total_field):
    offset = 0
    while True:
        page = get(path, key, offset=offset, limit=100)
        rows = page.get("data", [])
        for row in rows:
            yield row
        offset += 100
        if not rows or offset >= int(page.get(total_field) or 0):
            return


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    run_dir = sys.argv[1]
    tagged = os.path.join(run_dir, "leads_tagged.csv")
    if not os.path.exists(tagged):
        sys.exit("Run 'leads.py prep' first: %s not found." % tagged)
    with open(tagged, newline="", encoding="utf-8") as fh:
        mine = {row["email"].lower() for row in csv.DictReader(fh) if row["email"]}

    key = api_key()
    history = defaultdict(lambda: {"campaigns": [], "times_sent": 0, "opened": False,
                                   "replied": False, "bounced": False, "unsubscribed": False})
    campaigns = get("/campaigns", key)
    for camp in campaigns:
        cid, name = camp["id"], camp.get("name") or str(camp["id"])
        found = set()
        for row in pages("/campaigns/%s/leads" % cid, key, "total_leads"):
            lead = row.get("lead") or {}
            email = (lead.get("email") or "").lower()
            if email not in mine:
                continue
            found.add(email)
            entry = history[email]
            entry["campaigns"].append(name)
            if row.get("status") == "BLOCKED":
                entry["bounced"] = True
            if row.get("lead_category_id"):
                entry["replied"] = True
            if lead.get("is_unsubscribed"):
                entry["unsubscribed"] = True
        if not found:
            continue
        for row in pages("/campaigns/%s/statistics" % cid, key, "total_stats"):
            email = (row.get("lead_email") or "").lower()
            if email not in found:
                continue
            entry = history[email]
            entry["times_sent"] += 1
            if row.get("open_time") or int(row.get("open_count") or 0) > 0:
                entry["opened"] = True
            if row.get("is_bounced"):
                entry["bounced"] = True
            elif row.get("reply_time"):
                # Smartlead stamps reply_time on bounce notices too, so only a
                # reply on a message that did not bounce counts as a real reply.
                entry["replied"] = True
            if row.get("is_unsubscribed"):
                entry["unsubscribed"] = True

    out = os.path.join(run_dir, "smartlead_history.csv")
    fields = ["email", "campaigns", "times_sent", "opened", "replied", "bounced", "unsubscribed"]
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for email in sorted(history):
            entry = history[email]
            writer.writerow({
                "email": email,
                "campaigns": "; ".join(entry["campaigns"]),
                "times_sent": entry["times_sent"],
                **{f: "yes" if entry[f] else "" for f in ("opened", "replied", "bounced", "unsubscribed")},
            })

    print(json.dumps({
        "campaigns_checked": len(campaigns),
        "leads_in_this_list": len(mine),
        "already_in_a_smartlead_campaign": len(history),
        "bounced": sum(1 for e in history.values() if e["bounced"]),
        "replied": sum(1 for e in history.values() if e["replied"]),
        "unsubscribed": sum(1 for e in history.values() if e["unsubscribed"]),
        "opened_but_no_reply": sum(1 for e in history.values()
                                   if e["opened"] and not e["replied"] and not e["bounced"]),
        "file": "smartlead_history.csv",
    }, indent=2))


if __name__ == "__main__":
    main()
