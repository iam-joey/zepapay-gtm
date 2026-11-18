# zepapay-gtm

Zepapay's outbound sales workflow as a Claude plugin. You say what you want
in plain words, and Claude finds the companies and the decision makers, gets
their emails, writes the campaigns and puts them into Smartlead as drafts.
Every step is written to the team log in Notion.

Nothing is ever sent by the plugin. Campaigns arrive in Smartlead as drafts.
You attach the mailboxes, set the schedule and press start.

## Install

One command installs two plugins: this one, and `highrisk-cold-email`, the
sales team's skill that writes the emails. You never install the second one
yourself.

```bash
claude plugin install zepapay-gtm --marketplace git@github.com:iam-joey/zepapay-gtm.git
```

Or inside Claude Code:

```
/plugin install zepapay-gtm --marketplace git@github.com:iam-joey/zepapay-gtm.git
```

Both repos are private, so your GitHub account needs access to
`iam-joey/zepapay-gtm` and to `knivef/highrisk-cold-email`.

**In Claude chat** plugins cannot pull each other in. Upload the two skills
under Settings > Skills: `zepapay-gtm` (the `skills/zepapay-gtm` folder of
this repo, zipped) and `highrisk-cold-email.skill` (from the `dist` folder of
its repo).

## Set up (once)

1. **Make a folder for your outbound work** and open Claude in it. Your lists
   and your rules are saved there. In Claude chat, make a Claude Project
   instead.
2. Say **"set me up"**. Claude walks you through the rest, one thing at a
   time, and tests each connection:

| Service | What you do | Needs |
|---|---|---|
| Apollo | Sign in with your Apollo account in the browser (`claude mcp login apollo`) | Your Apollo login. No API key |
| Smartlead | Run two lines in the terminal with your API key (below) | A key from Smartlead > Settings > API Keys |
| Notion | Add the Notion connector in your Claude settings and sign in | Access to the page `Zepapay GTM Log` |

Smartlead, with your key in place of `YOUR_KEY`:

```bash
claude mcp add --transport sse --scope local smartlead "https://mcp.smartlead.ai/sse?user_api_key=YOUR_KEY"
echo 'SMARTLEAD_API_KEY=YOUR_KEY' > .env
```

**Keep API keys out of the chat.** A key typed into a chat stays in its
history. It goes in the terminal or the connector settings, nowhere else.

Setup ends by asking your name (for the team log) and whether you want to
change any of the default rules. Your answers are saved as `my-rules.md`.

## Use

Say what you want. You can start at any step.

> Find companies in Europe that accept crypto payments.

> Here is a list of companies. Find the decision makers.

> Remove this company. Nothing over 100 employees.

> Get emails for these 25.

> Write the emails for this list.

> Which mailboxes are warmed up?

> What was done today?

## The nine steps

| # | Step | Cost |
|---|---|---|
| 1 | Find companies from your description | Free |
| 2 | Find the people in them | Free |
| 3 | Pick the decision makers, at most 3 per company | Free |
| | You review the people in Apollo and ask for changes, as often as you want | Free |
| 4 | Get emails, for everyone or for a shortlist you name | Apollo credits, only after you choose Allow |
| 5 | Clean the list and split it into campaign groups (finance, leadership, tech) | Free |
| 6 | Pick the brand and write the emails | Free, needs your approval |
| 7 | Load the campaigns into Smartlead as drafts | Free |
| 8 | Check the mailboxes and suggest which to use | Free |
| 9 | Write the version release to the team log | Free |

## How Claude answers

- One step at a time. It finishes a step, shows the result and stops.
- The first line says which step you are on: "Step 5 of 9: Clean the list."
- Results are short bullets. Anything you have to do is a numbered list.
- Every reply ends with three numbered choices, so you can answer "1".

## The rules

The team's default rules are in `skills/zepapay-gtm/rules/defaults.md`:

- Who to contact: C-suite, and heads and managers of finance, payments,
  partnerships and product.
- At most 3 people per company.
- Verified emails only.
- 3 emails per campaign: day 0, then 2 days later, then 3 days after that.
- A mailbox is ready after 14 days of warmup at 95% reputation or higher.
- At most 25 cold emails per mailbox per day.

**Your own rules** go in `my-rules.md`. It is a set of tables, one row per
rule, with the team default next to an empty "My rule" column. Fill in a row
to change that rule; leave it empty to keep the default. Or tell Claude:
"change my rules: 2 people per company". Claude reads the file again before
every step.

**Four rules nobody can change:**

1. Apollo credits are spent only after you choose Allow for the exact number.
2. Campaigns are created as drafts. Claude never attaches mailboxes, sets a
   schedule or starts a campaign.
3. Every step is written to the team log.
4. No email promises approval or quotes rates, fees, reserves or settlement
   times. The brands and what each may say come from `highrisk-cold-email`.

## The team log

In Notion, on the page `Zepapay GTM Log`:

- **GTM Activity Log:** one row per step, with who ran it, when, the numbers,
  the credits used and a link to the Apollo list or the Smartlead campaign.
  Open a row to see every skipped lead and why it was skipped.
- **GTM Version Releases:** one row per finished run, with the campaigns, the
  email angles and the rules that were in force.

## What stays on your machine

These are never pushed to GitHub: lead lists (`gtm-runs/`), your API key
(`.env`) and your own rules (`my-rules.md`).

## What is in this repo

| Path | What it is |
|---|---|
| `skills/zepapay-gtm/SKILL.md` | The workflow and how Claude talks to you |
| `skills/zepapay-gtm/flows/` | One file per step, plus onboarding and the team log |
| `skills/zepapay-gtm/rules/` | The default rules and the template for your own |
| `skills/zepapay-gtm/scripts/` | The list cleaner, the Smartlead loader and the mailbox check |
| `skills/zepapay-gtm/evals/` | Test cases for the skill |
| `.claude-plugin/` | Makes this repo installable, and pulls in `highrisk-cold-email` |
| `.mcp.json` | The Apollo connection |
