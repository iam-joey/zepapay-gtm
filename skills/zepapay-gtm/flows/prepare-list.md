# Prepare a lead list

Step 5. Use this when there is a list of people with emails (a CSV, usually an
Apollo export, or `leads.csv` from `flows/find-people.md`) to clean and split
into segments. A rep who built their list by hand starts here, and the same
rules apply to it.

Each list gets its own folder, `gtm-runs/<list-name-in-lowercase-with-dashes>/`.
`SKILL_DIR` is the skill's own folder (the one holding `SKILL.md`).

## 1. Clean and tag the list

```bash
python3 SKILL_DIR/scripts/leads.py prep <the.csv> --out gtm-runs/<list>
```

This tags every lead with a role group (finance, leadership, tech, other) and
marks which ones can be emailed. It leaves out leads with no email, emails that
are not verified, duplicates, and anyone already contacted or bounced. Leads on
catch-all domains are held aside, because a catch-all server accepts any
address and the email may not exist.

Tell the rep the totals. If the summary shows verification older than 180 days,
say so: old addresses bounce, and bounces damage the sending mailboxes.

## 2. Remove companies that do not belong

Read `gtm-runs/<list>/companies.csv`. Apollo keyword searches pull in junk: a
dental clinic or a university can match "casino" because its website was hacked
and stuffed with gambling spam. Judge each company by its industry, size and
keywords together, and ask whether it is plausibly a business that would buy
the product on this list.

Write the ones that do not belong to `gtm-runs/<list>/exclude_companies.txt`,
one exact company name per line. When unsure, keep the company and mention it
to the rep instead of deciding silently.

## 3. Review the role groups

The script sorts by job title, in English, Spanish and Portuguese. It is right
most of the time, so only look for two kinds of mistake:

- A real buyer left in `other` (an odd title, a typo).
- A junior person in a segment (analyst, assistant, specialist).

You do not need to thin out crowded companies by hand. Step 4 keeps at most 3
people per company, most senior first (`rules/defaults.md` section 2).

Record corrections in `gtm-runs/<list>/overrides.csv` with the columns
`email,segment,note`. `segment` is `finance`, `leadership`, `tech` or `skip`.

## 3b. Check Smartlead history

When Smartlead is reachable, run this before building:

```bash
python3 SKILL_DIR/scripts/smartlead_history.py gtm-runs/<list>
```

This only reads. It writes `smartlead_history.csv`, and Step 4 then leaves out
anyone who bounced, unsubscribed or already replied in an earlier campaign.
Tell the rep if most of the list was emailed before, and with what pitch
(read the old campaign's emails), so the new copy takes a different angle.

## 4. Build the segments

```bash
python3 SKILL_DIR/scripts/leads.py build gtm-runs/<list> \
  --exclude-companies gtm-runs/<list>/exclude_companies.txt \
  --overrides gtm-runs/<list>/overrides.csv
```

If the rep's rules set a different limit per company, add
`--max-per-company N`.

This writes one file per segment in `segments/`, plus `skipped.csv` and
`held_catch_all.csv` with a reason on every row.

Aim for two or three campaigns. If a segment has fewer than 20 leads, merge it
into the closest one with overrides rather than running a tiny campaign. Role
is the default split because the same product hurts a CFO and a CTO in
different places. If a list is nearly all one role, or holds two clearly
different kinds of company, propose a different split and say why.

Log it (`flows/log.md`, step `Clean the list`): how many are ready per
segment, how many were skipped and held, and the skipped people with their
reasons in the row's page (copy from `skipped.csv`). The row's Link is the
`With Emails` Apollo list.

Stop here. Writing the emails (`flows/write-emails.md`) is the next step, in
its own reply.
