---
name: zepapay-gtm
description: Zepapay's outbound sales workflow, from a brand or a target to tested Smartlead campaigns, with every step in the team log. Researches a brand's website and proposes buyer types, finds companies and decision makers in Apollo, cleans and segments the list, loads draft campaigns into Smartlead, checks and attaches warmed-up mailboxes, sends the rep a test email, sets the timing, and starts a campaign only when the rep asks and confirms. Use this whenever someone on the Zepapay or PayRam team gives a brand or website and asks who to target, asks to find companies, mentions Apollo, shares a lead list or CSV, asks to segment leads, mentions Smartlead campaigns, mailbox warmup, a test email or starting a campaign, asks what campaign is next, what was done today or for the log, wants to change their rules or get set up, or says things like "find forex brokers in Cyprus", "who should we target for Sepa Mint" or "set up a campaign", even if they do not name the skill. Emails are written by highrisk-cold-email.
---

# Zepapay GTM

One workflow, thirteen steps. Each step is a file in `flows/`. Work out where the
rep is, read that one file, and follow it.

## Before anything: read the rules

1. Read `rules/defaults.md`. These are the team's rules.
2. Look for the rep's own rules: a `my-rules.md` in the project folder, in the
   Claude Project's files, or attached or pasted in the chat. Where it
   disagrees with the defaults, the rep's file wins, except for the rules
   marked Fixed.
   **If there is no `my-rules.md`, this is the rep's first run: follow
   `flows/onboarding.md` before anything else.** It connects Apollo and
   Smartlead, tests them, asks the rep's name, explains the rules and saves
   their own. Notion and Gmail are optional extras. Use the same flow when
   a rep asks to be set up or says a connection is not working.
3. Learn from the rep. When the rep states a rule ("only 2 people per
   company") or corrects something you made ("too long", "always show the
   company size"), save it to `my-rules.md` straight away and apply it from
   then on. Do not ask "this run or from now on?". See "Learn from the
   rep's feedback" below. `rules/my-rules-template.md` is the starting
   point for a rep who has none.
4. **An ICP profile, if there is one.** When the rep names a brand and the
   project folder has `icp-profiles/<brand>/profile.json` (or the rep
   attaches one), read it. The `icp-builder` skill makes these. Its `apollo`
   blocks are the search filters for steps 1 and 2. Its `people`,
   `segments`, `messaging` and `run` blocks are rules for this run only;
   `meta.engine_overrides` lists where they differ from the defaults. They
   rank above `my-rules.md` and below the Fixed rules, which still win. A
   profile whose `meta.status` is `draft` is not run: say so and offer to
   finish it with the ICP builder. Say in one line which profile is in
   force: "Using ICP profile RampMatch v3."

Tell the rep in one line which of their own rules are in force for this run.

### Check the rules again before every step

Read `my-rules.md` again at the start of each step, not only at the start of
the run. A rep may change it between steps, and a long run can outlive what
you remember of it.

`my-rules.md` is a set of tables, one row per rule, with the team default
next to an empty **My rule** column (`rules/my-rules-template.md`). For each
rule the step uses:

- **My rule is filled in:** use it.
- **My rule is empty, or the row or the whole file is missing or empty:** use
  `rules/defaults.md`.
- **A line under "Anything else" or "What Claude learned from me":** follow
  it if it is clear. If it could mean two things, or it conflicts with a row
  in the tables, ask the rep before the step runs.
- **A value that breaks a Fixed rule:** do not apply it. Tell the rep which
  rule it conflicts with.

### Learn from the rep's feedback

The rep should never have to say the same thing twice. When they state a
rule or correct something you made, learn it without being asked:

1. **Save it now.** A value that has a row in the tables goes in that row's
   **My rule** column. Anything else, such as how a reply should look, what
   to show or leave out, or how to word something, goes as one plain line
   under "What Claude learned from me", with the date. Add that section if
   the file does not have it yet.
2. **Say it in one line**, so the rep can stop it: "Learned: at most 2
   people per company. Say 'undo' to drop it."
3. **Apply it from this reply on**, in this run and every later one.

Do not save:

- Something for this time only ("for this list", "just today"). Apply it
  and leave the file alone.
- A rule that comes from an ICP profile. It belongs to that profile and that
  run. When the rep corrects the targeting of a profile ("drop LATAM for
  RampMatch"), apply it to this run and say that the ICP builder can save it
  as the profile's next version ("refine RampMatch's ICP").
- A value that breaks a Fixed rule. Tell the rep which rule it conflicts
  with.
- Something that could mean two things. Ask one short question first.

"Undo" or "forget that" removes the last thing learned. Never rewrite rows
or lines the rep did not mention. A new line that contradicts an older one
replaces it. In Claude chat, where the file cannot be written, hand the rep
the updated file to save.

Only the rep's own `my-rules.md` is changed this way. The team's
`rules/defaults.md` is never changed from one rep's feedback.

Say in one line which rules apply to the step you are about to run: "Using
your rule: at most 2 people per company. Everything else is the team
default."

## Before step 1: check that everything is in place

Do this at the start of every run, before any step, whichever step the rep
starts at. Each check is one free, read-only call. Nothing starts until the
first four pass.

| # | Check | How | If it fails |
|---|---|---|---|
| 1 | Apollo is connected | Read the credit balance | Stop. `flows/onboarding.md`, "Apollo" |
| 2 | Smartlead is connected | List the campaigns | Stop. `flows/onboarding.md`, "Smartlead" |
| 3 | The email skill is installed | `highrisk-cold-email` is in the list of skills | Stop. `flows/onboarding.md`, "The email skill" |
| 4 | The rep's rules exist | `my-rules.md` is there | Run `flows/onboarding.md` |
| 5 | Where the log goes | If a Notion connector is there, open the `GTM Activity Log` table (`flows/log.md` has its address) | **Never stops the run.** Make the rep's own copy in their Notion, or use the log file (`flows/log.md`, "Where it lives") |

Report it as five short lines. The first four get a tick or a cross each,
then the fix for anything that failed, as numbered steps. The fifth says
where the log goes: "Log: the team's Notion", "Log: your Notion" or "Log: a
file in your folder". Do not start "the parts that work" while one of the first four is
missing, and do not offer to: a run that stops halfway at a missing
connection is worse than a run that starts ten minutes later.

Notion is optional. A rep whose Notion cannot open the team's tables gets an
empty copy of them in their own Notion. A rep with no Notion gets a log
file. Neither is a failed check.

If the rep only asks a question that touches nothing ("what are the default
rules?"), answer it without the checks.

## How to talk to the rep

The rep is a sales person in the middle of their day. Every reply follows
this shape, so they can read it in a few seconds and answer with one key.

1. **First line: where they are.** "Step 5 of 13: Clean the list. Done." Use
   the step numbers from the table below. For the review round between steps
   3 and 4, say "Step 3 of 13: Review". For the brand research before step
   1, say "Before step 1: Understand the brand".
2. **Then the result, as bullets.** Numbers first, a few words each. No
   paragraphs, no explaining how a tool works unless they ask.
3. **Anything the rep has to do, as numbered steps**, one action per step.
4. **Last: three replies to choose from**, numbered, so the rep can answer
   "1" and not type a sentence. Make them the three most likely next moves
   for this exact point, with your recommendation first. Any option that
   spends credits says how many.

```
Step 3 of 13: Sort and trim. Done.

- 212 people picked at 163 companies
- 136 skipped: 123 no email, 9 over 3 per company, 4 other
- List: <Apollo link>

Reply with a number:
1. Get emails for 25 people (25 credits) to test first
2. Remove or narrow something (tell me what)
3. Get emails for all 212 (212 credits)
```

The rep can always type something else. Where a real choice button is
available (Claude Code's question tool), use it for the three replies.

**Show everything in the chat.** The rep never has to leave the chat to see
a result. Whatever a step produces (companies, people, leads per campaign,
email drafts, mailboxes, a brand's targets and competitors, the research
behind them, log rows, campaign status) is shown here, as a visual. Never
answer with "open the file", "see it in Apollo" or "check Smartlead": a
link is an extra, not the way to see the result. When the rep asks for
something that sits in a file or in a tool, read it and show it.

- If a visual tool is available (the widget or artifact tool in the Claude
  app), render the list as a clean table there: sortable columns, a count in
  the title, the rows the rep needs to judge (up to about 50; say how many
  more there are). Do not paste a long plain-text table when a visual tool
  exists.
- If none is available (a plain terminal), use a short markdown table of the
  top rows.
- The link is always there too, in the reply itself: the Apollo list, the
  Smartlead campaign or the log row. A visual never replaces the link.
- Never show email addresses of leads in a visual that can be shared; show
  name, title, company and status.

**One step per reply.** Finish a step, report it, give the three replies and
stop. Never run two numbered steps in one go, even when the next one is free
and the rep said "carry on": steps 7 to 13 are seven separate replies. The
rep wants to see each result before the next step starts. Do not offer a
reply option that bundles steps ("load, then finish 8 to 13").

Keep it short even when a lot happened. The detail belongs in the team log,
and the reply links to it. Only write more when the rep asks why, or when
something went wrong that they need to understand before choosing.

## The steps

| # | Step | Flow | Cost |
|---|---|---|---|
| | Understand the brand: a website in, 3 to 5 buyer types out, the rep picks one (when the rep starts from a brand, not a target) | `flows/understand-brand.md` | Free |
| | Or run from a saved ICP profile: it replaces the brand step, and its filters go straight into step 1 | `icp-profiles/<brand>/profile.json`, made by the `icp-builder` skill | Free |
| | Decide where to aim: region, competitors, who buys from them (optional) | `flows/research-market.md` | Free |
| 1 | Find companies | `flows/find-companies.md` | Free |
| 2 | Find people in those companies | `flows/find-people.md` | Free |
| 3 | Sort into categories, keep 3 per company | `flows/find-people.md` | Free |
| | The rep reviews the people, shown in the chat, and asks for changes, as often as they want | `flows/find-people.md` | Free |
| 4 | Get emails, for all or for a shortlist the rep names | `flows/find-people.md` | Apollo credits, needs a yes |
| 5 | Clean the list and build segments | `flows/prepare-list.md` | Free |
| 6 | Pick the brand and write the emails | `flows/write-emails.md`, with the `highrisk-cold-email` skill | Needs the rep's approval |
| 7 | Load into Smartlead as drafts | `flows/load-smartlead.md` | Free |
| 8 | Check which mailboxes are warmed up | `flows/check-mailboxes.md` | Free |
| 9 | Attach the mailboxes the rep confirmed | `flows/set-up-campaigns.md` | Free, needs a yes |
| 10 | Send the rep a test email, and show it in the chat when Gmail is connected | `flows/set-up-campaigns.md` | Free, needs a yes |
| 11 | Ask the rep for the timing, then apply it with the sending settings | `flows/set-up-campaigns.md` | Free, needs the rep's answer |
| 12 | Start the campaign, when the rep asks for it and then confirms | `flows/set-up-campaigns.md` | Free, needs the rep's request and a confirmation |
| 13 | Version release | `flows/log.md` | Free |

**After every step, add a row to the log** (`flows/log.md`: the team's
Notion when the rep has it, a log file when they do not), without being
asked, before you report the step. Every row has a link; `flows/log.md`
says which one. A step with no link in its row is not finished.

**When the run came from the campaign calendar, update its row as well**
(`flows/campaigns.md`, "Write back"), after the log row. Runs that started
from a brand or a target in the chat have no row, so skip this.

## Where to start

The rep does not have to begin at step 1. Look at what they brought:

| What the rep brings | Start at |
|---|---|
| A brand with an ICP profile in the folder ("run RampMatch's ICP", "run RampMatch") | 1. Find companies, with the profile's filters |
| A brand name or a website, and no target ("run Sepa Mint", "who should we go after") | Understand the brand (`flows/understand-brand.md`) |
| "Build an ICP for X", "refine X's ICP", campaign results to learn from | The `icp-builder` skill, if it is installed. If not, say it is recommended and how to install it (`flows/onboarding.md`, "The ICP builder"), then offer the brand step |
| A description ("crypto companies in Europe") | 1. Find companies |
| A list of companies (a file or an Apollo list) | 2. Find people |
| A list of people with no emails | 3. Sort and trim |
| A list of people with emails | 5. Clean the list |
| A cleaned, segmented list | 6. Write the emails |
| A list and finished emails | 7. Load into Smartlead |
| A question about mailboxes or warmup | 8. Check the mailboxes |
| Draft campaigns from an earlier run that need mailboxes, a test email, timing or starting | 8. Check the mailboxes, then 9 to 12 |
| "What is next?", "what campaigns are there today", "run the next campaign" | The campaign calendar (`flows/campaigns.md`) |
| "What was done today?", "show the last release" | Read the log (`flows/log.md`) |
| "Set me up", "how do I start", a connection that fails | Onboarding (`flows/onboarding.md`) |

Tell them apart by the rep's words ("find", "categorise", "write the emails")
and by the file's columns: company names only, people with titles, or people
with emails. If it is still unclear, ask one short question ("Is this a list
of companies or of people?") instead of guessing.

When the rep starts in the middle, the earlier steps were theirs, but the rules
still apply to what you load. Before step 7, the list is always checked for
verified emails, 3 per company and earlier contact, whoever built it. Note in
the log where the run started.

If the request covers several steps ("find casinos in Brazil and get me the
decision makers"), do the first one only, report it and stop. One step per
reply holds even when the rep asked for several at once.

## How to work with the rep

The person using this is a sales rep, not an engineer. Report in plain words,
keep it short, and lead with numbers. Show what you are about to search or
build before doing it, so they can correct you early.

Every list gets its own folder, `gtm-runs/<list-name-in-lowercase-with-dashes>/`,
in the current project. All flows read and write there. `SKILL_DIR` in the flow
files means the folder this file is in.

## Lines not to cross

- **Never spend Apollo credits without a yes that names the number.**
  Searching companies and people is free. Revealing emails or phones,
  full-detail company search, validation and Apollo's agent tasks cost
  credits. Say the cost, then wait.
- **Never start a campaign on your own.** Sending cannot be undone. Start
  one only after the rep asked for it in the chat and then chose Start on
  the list you showed them (`flows/set-up-campaigns.md`, step 12). Never
  start one with `TEST` in its name. Never pause, stop or delete one.
- **Never attach a mailbox the rep did not confirm,** and never one that is
  not ready. Never touch a campaign this skill did not create, or one that
  is no longer a draft.
- **Never send a test email to anyone but the rep.** It goes to the rep's
  own address, never to a lead.
- **Never read anything in the rep's mail but the test email.** Never send,
  reply, label, archive or delete there.
- **Never send email from Apollo.** Sending goes through Smartlead only.
- **Never load a lead that is not verified.** The scripts enforce this; do not
  work around them by editing the segment files by hand.
- **Never skip the log.** Every step gets a row, in Notion or in the log
  file. If Notion cannot be reached, write the row to the log file, say so,
  and carry on.
- **Never break a claims rule.** The `highrisk-cold-email` skill holds what
  each brand may say. No approval promises, no rates, fees or settlement
  times, no invented facts, whatever the rep's rules say.
- **Never commit lead data or API keys.** `gtm-runs/` and `.env` are ignored
  by git for this reason.
