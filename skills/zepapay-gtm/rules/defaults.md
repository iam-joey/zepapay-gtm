# Default rules

Rules version: 14 (2026-12-08)

These rules apply to every run. The rep can change any of them in their own
`my-rules.md`; where the two files disagree, `my-rules.md` wins. Four rules
are marked **Fixed**. Those protect money, deliverability, the brands and the
team's ability to see what was done, so `my-rules.md` cannot change them.

## 0. The brand and who buys from it

When the rep starts from a brand and has no target yet, the skill researches
the brand and proposes who to go after. See `flows/understand-brand.md`.

- 3 to 5 buyer types are proposed. The rep picks one. The skill never picks.
- They are ranked by how close they are to the companies the brand already
  serves, not by market size alone.
- Every fact in a brand profile has a source. A fact that cannot be sourced
  is left out.
- A brand profile is researched again when it is older than 30 days.
- The profile decides who to target. It never changes what an email may say
  (section 6b).

## 1. Who to contact

People are sorted into categories. Only people in a category are contacted.

### Category 1: decision makers (main)

| Group | Titles |
|---|---|
| C-suite | CEO, founder, co-founder, owner, managing director, general manager, COO, CFO, CTO, CPO |
| Head of Finance | Head of Finance, Finance Director, VP Finance, Treasurer, Controller |
| Head of Payments | Head of Payments, Payments Director |
| Head of Partnerships | Head of Partnerships, Partnerships Director |
| Head of Product | Head of Product, Product Director |
| Managers | Managers in those same areas: finance, payments, partnerships, product |

### Category 2: not set yet

No second category has been defined. Until it is, anyone outside Category 1 is
skipped and logged with the reason.

### Who is never contacted

Marketing, sales, business development, affiliates, HR, legal, compliance,
design, support, and junior roles (analyst, assistant, intern). They do not
buy this product.

## 2. People per company

At most **3 people per company**. More than that and the same email lands on
several desks in one office, which reads as spam.

When a company has more than 3, keep them in this order:

1. Finance and payments heads
2. C-suite and founders
3. Heads of partnerships
4. Heads of product and tech
5. Other directors
6. Managers

The scripts apply this (`leads.py pick` and `leads.py build`). If `my-rules.md`
sets another number, pass it as `--max-per-company N`.

## 3. Emails that are good enough to send to

- Verified emails only.
- Catch-all addresses are held back, not sent. A catch-all server accepts any
  address, so the email may not exist.
- If the verification is older than 180 days, tell the rep before loading.

## 4. People already contacted

Before building a list, check Smartlead. Skip anyone who bounced, replied or
unsubscribed in any earlier campaign.

## 5. Apollo credits (Fixed)

Searching companies and people is free. Getting emails costs credits. Never
spend credits without a yes from the rep that names the number ("yes, use 148
credits").

Ask for it as an explicit allowance, every time, in its own message: how many
credits, for how many people, and how many are left afterwards. The rep
answers by choosing **Allow** or **Don't allow** (a button where the app has
one, otherwise a numbered reply). Nothing else counts as a yes: not "carry
on", not an earlier yes for another number, not a rule in `my-rules.md`. If
the number changes, ask again.

## 6. The emails

- 3 emails per campaign.
- Each email leads with a different angle.
- Timing: email 1 on day 0, email 2 two days later, email 3 three days after
  that.
- One campaign per segment inside the category: Finance (finance and
  payments), Leadership (C-suite and partnerships), Tech (CTO and product). A
  segment under 20 people is merged into the closest one.
- Every campaign is sent from one brand, and one company hears from one brand
  only.

**Always use the `highrisk-cold-email` skill to write the email subjects and
bodies.** It holds the brands, the writing style and the angles. Do not write
the emails yourself, and do not reuse copy from an earlier run without it. If
the skill is not installed, stop and tell the rep how to install it
(`flows/onboarding.md`). Where it suggests another number of
emails or other timing, the numbers above win. The rep can change the number,
the timing, the angles and the style in `my-rules.md`. See
`flows/write-emails.md`.

## 6b. Claims rules (Fixed)

The claims rules of the `highrisk-cold-email` skill apply to every email: no
approval promises; no rates, reserves, settlement times or KYC thresholds; one
brand per email; no invented facts; no cold email from a brand that is on
hold. Banks and acquirers read what the brands send, so `my-rules.md` cannot
switch these off.

## 7. Campaign names

`<List name> | TEST | <Brand> | <Segment>`. Drop `TEST` only when the rep
says the run is for real.

## 8. Smartlead (Fixed)

Campaigns are created as drafts. The skill starts one only when the rep asks
for it in the chat and then confirms.

On a draft campaign that this skill created, the skill may do four things.
Each is its own step, and each runs only after the rep says yes to it:

1. **Attach mailboxes.** Only ready ones (section 9), only on the domain of
   the campaign's brand, and only the ones the rep confirmed.
2. **Send a test email** to the rep's own address. Never to a lead. If the
   rep's Gmail is connected, the skill reads that test email back, shows it
   in the chat and checks it. It reads nothing else in the rep's mail.
3. **Apply the sending settings and the schedule** (section 8b). The skill
   asks the rep for the timing; it does not pick it for them.
4. **Start the campaign.** Starting sends real email and cannot be undone,
   so it needs two things from the rep, in this order:
   - The rep asks for it in the chat, in their own words.
   - The skill shows what would start (each campaign with its leads,
     mailboxes and schedule), and the rep chooses **Start** or **Don't
     start**. Nothing else counts as a yes: not "carry on", not a yes given
     before the list was shown, not a rule in `my-rules.md`. If anything in
     the list changes, ask again.

   A campaign is started only if it has a ready mailbox, a schedule, leads
   and a test email that was sent to the rep. A campaign with `TEST` in its
   name is never started.

What stays forbidden, whatever the rep's rules say:

- Starting a campaign without the rep's request and confirmation above.
- Pausing or stopping a campaign. That is the rep's own action in Smartlead.
- Deleting anything, or detaching a mailbox.
- Changing a campaign the skill did not create, or one that is no longer a
  draft.
- Changing a mailbox's warmup or sending limits.

The script enforces these (`scripts/smartlead_setup.py`). See
`flows/set-up-campaigns.md`.

## 8b. Sending settings

The settings applied to every campaign after the rep has read the test email.
They match how the team's live campaigns are set up. The rep can change any
of them in `my-rules.md`.

The days, hours and timezone are the rep's call on every run: the skill shows
the values below as a suggestion and applies what the rep answers.

| Setting | Default |
|---|---|
| Sending days | Monday to Friday |
| Sending hours | 09:00 to 18:00 |
| Timezone | Where most of the list's companies are based. If the list is spread over several regions, ask the rep. |
| Minutes between emails | 10 |
| New leads per day | 25 per attached mailbox, divided by the number of emails in the sequence, rounded down. With 3 emails that is 8 per mailbox. This keeps first emails plus follow-ups near the 25 a day of section 9b. |
| Open and click tracking | On |
| Plain text | No |
| Follow-ups | 100% of leads |
| Stop for a lead | When the lead replies. Always. |
| Test emails | Every email of every campaign, sent to the rep's own address from `my-rules.md` |

## 9. When a mailbox counts as ready

- Warmup is on.
- Warmup reputation is 95% or higher.
- Warmup has been running for 14 days or more.
- The mailbox connects for both sending and receiving.

## 9b. Which mailboxes to suggest

After the campaigns are loaded, show the rep the mailboxes and suggest which
to attach to each campaign. The rep confirms or changes the suggestion. In
the next step the skill attaches exactly the ones the rep confirmed
(section 8).

- Show every mailbox grouped by domain, with ready or not, reputation, days
  of warmup and daily limit.
- Suggest only ready mailboxes on the domain of the campaign's brand. Never
  another brand's mailbox.
- Work out the load: for each day of the campaign, the emails that go out
  (first emails plus follow-ups), divided across the suggested mailboxes.
- Say how safe that load is, using the team's sending standard of 25 cold
  emails per mailbox per day:

| Emails per mailbox per day | Risk of being flagged as spam | What to say |
|---|---|---|
| Up to 25 | Low | Fine to run |
| 26 up to the mailbox's daily limit in Smartlead | Medium | Spread it over more days or add a mailbox |
| Above the daily limit | High | Do not run it like this |

  These bands are the team's rule of thumb, not a measured probability. Say
  so if the rep asks for a percentage.
- If the brand has too few ready mailboxes for the list, say how many more
  are needed and that a new one takes at least 14 days to warm up.

## 10. Logging (Fixed)

After every step, add a row to the log. After every load into Smartlead, add
a version release. See `flows/log.md`. The rep cannot switch this off: the
log is how anyone else sees what was done.

- **Every step is logged. Where it is logged depends on the rep.** With a
  Notion account that opens the team's tables, the log is in the team's
  Notion. In a different Notion workspace, the skill makes an empty copy of
  the two log tables there and logs to it. With no Notion, or when the copy
  cannot be made, the log is a file in the rep's work folder. Notion is
  optional and its absence never stops a run.
- Before step 1, Apollo, Smartlead, the email skill and the rep's rules must
  be in place. Those four stop a run when one is missing. The log does not.
- Team log: Notion, the page `Zepapay GTM Log`, with two tables:
  `GTM Activity Log` (one row per step) and `GTM Version Releases` (one row
  per finished run).
- Log file: `gtm-runs/activity_log.md` and `gtm-runs/releases.md`, with the
  same columns.
- A run that the rep picked from the campaign calendar in Notion also
  updates that campaign's row after each step: status, counts and links
  (`flows/campaigns.md`). The calendar is optional, the same as Notion. A
  send date in the calendar never starts a campaign.
- Every row gets its tags from the tag rule in `flows/log.md`.
- Every skipped company or person is logged with the reason it was skipped,
  from the first run on. A count alone is not enough: the team wants to see
  why each lead was left out.
- Every row carries a link the team can open: the Apollo list or the
  Smartlead campaign for that step.

## 11. How replies look

Every reply to the rep is short and has the same shape:

- The first line names the step: "Step 5 of 13: Clean the list. Done."
- The result is in bullets, numbers first. No long explanations.
- Anything the rep has to do is a numbered list, one action per step.
- It ends with three numbered replies the rep can choose from, the
  recommended one first. An option that spends credits says how many.

- A list (companies, people, campaigns, drafts, mailboxes) is shown as a
  visual table when the app can draw one, so the rep does not have to open
  Apollo or Smartlead to check it. In a plain terminal, a short table.
- The link to the Apollo list, Smartlead campaign or log row is always in
  the reply as well. This is a must, with or without a visual.

- Everything a step produces is shown in the chat. The rep never has to
  open a file, Apollo, Smartlead or Notion to see a result. A link is an
  extra, not the way to see it.

The detail goes in the team log, not in the reply. When the rep asks for
any of it, it is shown in the chat. `SKILL.md` has an example.

## 12. One step at a time

Run one step, report it, and stop. Never run several steps in one go, even
when the next one is free: the rep sees each result before the next step
starts. Loading into Smartlead, the mailbox check, attaching the mailboxes,
the test email, the settings, the start and the version release are seven
separate replies.

## 13. Learning from the rep

When the rep states a rule or corrects something the skill made, the skill
saves it in the rep's own `my-rules.md` straight away, says in one line what
it learned, and applies it from then on. It does not ask "this run or from
now on?".

- "Undo" or "forget that" removes the last thing learned.
- Something meant for this time only ("for this list") is applied and not
  saved.
- A Fixed rule cannot be changed this way.
- Only the rep's own rules change. These team rules do not.

## Changes to these rules

| Version | Date | What changed |
|---|---|---|
| 1 | 2026-11-16 | First version |
| 2 | 2026-11-17 | Emails are written by the `highrisk-cold-email` skill. Campaigns are named by brand. Claims rules added as a fixed rule. |
| 3 | 2026-11-18 | The email skill is required for every email. Skipped leads are always logged with their reason, and every log row carries a link. |
| 4 | 2026-11-18 | Reply format added: step name first, bullets, numbered actions, three replies to choose from. |
| 5 | 2026-11-18 | One step per reply. Credits need an explicit Allow each time. The mailbox step shows every mailbox, suggests which to use per campaign and rates the daily load. |
| 6 | 2026-11-18 | Before any step, check Notion log access, Apollo, Smartlead, the email skill and the rep's rules. Nothing runs until all are in place. |
| 7 | 2026-11-18 | Lists are shown as a visual table where the app can draw one, and the link is always given as well. |
| 8 | 2026-11-18 | Each step has a named link for its log row, the company list is always saved in Apollo, and a request for several steps still runs one step per reply. |
| 9 | 2026-11-28 | The skill may attach confirmed mailboxes, apply the sending settings and send a test email to the rep, each as its own step. It still never starts a campaign. Sending settings added as section 8b. The run has 12 steps. |
| 10 | 2026-11-28 | The skill starts a campaign when the rep asks for it in the chat and then confirms the list. The test email comes before the settings, and with Gmail connected the skill reads it back and shows it in the chat. The rep is asked for the timing on every run. The run has 13 steps. |
| 11 | 2026-11-28 | A run can start from a brand: the skill researches the brand's website, proposes 3 to 5 buyer types and the rep picks one. Added as section 0. |
| 12 | 2026-12-08 | Notion is optional. Every step is still logged: in the team's Notion when the rep can open it, otherwise in a log file in their work folder. Only Apollo, Smartlead, the email skill and the rep's rules are needed before step 1. |
| 13 | 2026-12-08 | The rep can ask "what is next?" and pick a campaign from the Notion campaign calendar. A run that started there writes its status, counts and links back to the campaign's row. Optional, for reps who use the calendar. A rep in another Notion workspace gets an empty copy of the two log tables in their own Notion, made without questions. |
| 14 | 2026-12-08 | Everything a step produces is shown in the chat; the rep never has to open a file or a tool to see a result. The brand step shows who to target and what the competitors are doing. The skill learns from the rep: a rule or a correction is saved to their own rules straight away, with one line saying so. Added as section 13. |

When you change a rule in this file, raise the version number at the top and
add a line here. Every version release in the log records which rules version
it ran under.
