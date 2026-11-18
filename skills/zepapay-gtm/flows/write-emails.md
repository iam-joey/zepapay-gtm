# Write the emails

Step 6. The emails are written by a separate skill, `highrisk-cold-email`,
which the sales team keeps in its own repo. It holds the brands, the claims
rules, the writing style and a checker. This flow connects it to the run: it
picks the brand, says how many emails and when, and puts the result into
`campaigns.json` so it can be loaded into Smartlead.

If `highrisk-cold-email` is not available in this session, stop and tell the
rep how to add it (`flows/onboarding.md`, "The email skill"). Do not write the emails without it: its
claims rules are what keep a brand out of trouble with its banking partners.

## What wins when the two disagree

| Topic | Who decides |
|---|---|
| Claims rules (no approval promises, no rates, reserves, settlement times or KYC thresholds, one brand per email, no invented facts) | `highrisk-cold-email`. **Fixed.** The rep's rules cannot change these. |
| Which brands may send cold email, and what each may say | `highrisk-cold-email` (`references/brands.md`) |
| How many emails and the timing | `rules/defaults.md` section 6 (3 emails: day 0, +2, +3), unless the rep's `my-rules.md` says otherwise |
| Angles, tone, language, length, subject style, sign-off | `highrisk-cold-email`, unless the rep's `my-rules.md` says otherwise |

If a rule in `my-rules.md` would break a claims rule ("say we settle in 24
hours"), do not follow it. Tell the rep which rule it breaks in one sentence
and write the strongest version that stays inside it.

## 1. Pick the brand

Every campaign is sent from one brand. Use the router in the email skill's
`references/brands.md`.

- A list is usually one kind of company, so it usually gets one brand. Say
  which and why in one line, and let the rep change it.
- If the list holds clearly different kinds of company (brokers and affiliate
  networks), split it by brand first, then by segment.
- One company gets one brand. Never put the same company in campaigns of two
  brands. If `smartlead_history.csv` shows a company in another brand's
  campaign, leave it out and say so.
- If the router says a brand is on hold or not sold by cold email, or a lead
  fails one of the email skill's gates (country, licence, prohibited
  category), stop for that brand or lead and tell the rep. Do not write
  around it.

## 2. Agree the angles with the rep

Each email leads with a different angle. The email skill's
`references/sequences.md` has a suggested rotation per brand.

- **The rep named the angles** (in the chat or in `my-rules.md`): use those,
  in that order, as long as they stay inside the claims rules.
- **The rep named none:** propose the rotation for the brand, one line per
  email, and wait for a yes or a change.

With the default 3 emails, use the first three steps of the rotation. If the
rep's rules ask for 4, the fourth is the short closing email.

## 3. Have the emails written

Ask the `highrisk-cold-email` skill for a sequence for each segment, with:

- the brand, the kind of company and the segment's role (finance, leadership,
  tech),
- the number of emails and the days,
- the angles agreed in step 2,
- Smartlead merge tags: only `{{first_name}}`, `{{company_name}}` and columns
  that exist in the segment file.

Two changes to its output, because the mailboxes are attached later by the
rep and each has its own signature:

- Sign off with `%signature%`, not a name or `{{rep_first_name}}`.
- Keep its opt-out line as the last line, after `%signature%`.

Run its checker on every email (`check_email.py`, as its `SKILL.md`
describes), with the brand and the step number. Fix every FAIL.

The checker reads any percent sign as a rate, so `%signature%` fails it. Check
each draft with `{{rep_first_name}}` in that place, then put `%signature%`
back for `campaigns.json`:

```bash
sed 's/%signature%/{{rep_first_name}}/' draft.txt | python3 <email skill>/scripts/check_email.py - "<Brand>" <step>
```

## 4. Put them into campaigns.json

Write `gtm-runs/<list>/campaigns.json`:

```json
{
  "list_name": "Europe Accepts Crypto",
  "brand": "Offrampr",
  "emails_per_campaign": 3,
  "campaigns": [
    {
      "segment": "finance",
      "name": "Europe Accepts Crypto | TEST | Offrampr | Finance",
      "leads_csv": "segments/finance.csv",
      "emails": [
        {"strategy": "recipients want bank money", "delay_days": 0, "subject": "affiliate payouts", "body": "Hi {{first_name}},\n\n…\n\n%signature%\n<opt-out line>"},
        {"strategy": "how it works", "delay_days": 2, "subject": "", "body": "…"},
        {"strategy": "payout cost comparison", "delay_days": 3, "subject": "", "body": "…"}
      ]
    }
  ]
}
```

- `delay_days` counts from the previous email.
- An empty `subject` on a later email sends it as a reply in the same thread.
- `strategy` is the angle, so anyone reading the file later can see what each
  email was for.
- `emails_per_campaign` is 3 unless the rep's rules say otherwise.
- Name every campaign `<List name> | TEST | <Brand> | <Segment>`. Drop `TEST`
  only when the rep says the run is for real.

Then check the file:

```bash
python3 SKILL_DIR/scripts/smartlead_push.py gtm-runs/<list>/campaigns.json
```

Without `--push` it only checks, and writes a readable
`campaigns_preview.md`. Fix every error.

## 5. Show the rep and wait

In the chat:

1. A small table: each campaign, its brand, how many leads, who is in it.
2. The angles and the timing.
3. Every email in full, grouped by campaign.
4. Anything the email skill said the rep must confirm first.

Stop here and wait for the rep to approve or ask for changes.

## 6. After the rep approves

Add a `Write emails` row to the team log (`flows/log.md`) naming the brand,
the angles and the timing. The row's Link is the `With Emails` Apollo list.

Stop here. Loading into Smartlead (`flows/load-smartlead.md`) is the next
step, in its own reply, on the rep's word.

Never send an email, and never start a campaign.
