# zepapay-gtm

Zepapay's outbound workflow as two Claude skills.

- **zepapay-gtm** finds companies and decision makers in Apollo, cleans and
  segments the list, loads campaigns into Smartlead as drafts, checks which
  mailboxes are warmed up, and writes every step to the team log.
- **highrisk-cold-email** writes the emails. It is the sales team's own skill
  and lives in its own repo (`knivef/highrisk-cold-email`). It holds the
  brands, the claims rules and the writing style.

Nothing is ever sent by the skills. Campaigns arrive in Smartlead as drafts;
you attach the mailboxes, set the schedule and press start.

## Services

| Service | Used for | Cost |
|---|---|---|
| Apollo | Finding companies and people; getting emails | Searching is free. Emails cost credits, and only after you say yes. |
| Smartlead | Draft campaigns, earlier contact history, mailbox warmup | Your Smartlead plan |
| Notion | The team log: `GTM Activity Log` and `GTM Version Releases` | Your Notion plan |
| Claude | Runs the skills | Your Claude plan |

## Set up (once)

1. Install [Claude Code](https://claude.com/claude-code) and clone this repo.
2. Open a terminal in the repo folder and run `claude`.
3. **Apollo:** in a terminal in this folder, run `claude mcp login apollo`. A
   browser opens; sign in with your Apollo account and approve.
4. **Smartlead:** get your API key from Smartlead > Settings > API Keys, then run
   this once in the terminal, with your key in place of `YOUR_KEY`:

   ```bash
   claude mcp add --transport sse --scope local smartlead "https://mcp.smartlead.ai/sse?user_api_key=YOUR_KEY"
   echo 'SMARTLEAD_API_KEY=YOUR_KEY' > .env
   ```

   The key stays on your machine. `.env` is ignored by git.
5. **The email skill:** in Claude Code it installs itself the first time you
   open this folder (say yes when asked). The repo is private, so your GitHub
   account needs access to `knivef/highrisk-cold-email`. In Claude chat,
   upload `dist/highrisk-cold-email.skill` from that repo as a skill.
6. **Notion:** connect the Notion connector in your Claude settings, so the
   skill can write to the team log.

The easy way: open Claude and say **"set me up"**. The skill walks you
through connecting Apollo, Smartlead and Notion, tests each one, asks your
name, explains the rules and asks if you want to change any. It saves your
answers as `my-rules.md`. This also happens by itself on your first run.

Keep API keys out of the chat. The Smartlead key goes into the connector
settings or the terminal command above, nowhere else.

**In Claude chat, work inside a Claude Project** and add your `my-rules.md` to
the Project's files. A new chat does not remember the last one, so without
that file the skill asks your name again and runs on the defaults.

## Use

Open Claude in this folder and say what you want. You can start at any step:

> Find companies in Europe that accept crypto payments.

> Here is a list of companies. Find the decision makers.

> Here is the iGaming LATAM list (path to the CSV). Clean it and set up the campaigns.

> Write the emails for this list.

> Change my rules: 2 people per company and 4 emails.

> Which mailboxes are warmed up?

> What was done today?

## The rules

`.claude/skills/zepapay-gtm/rules/defaults.md` holds the team's default rules:
who to contact, at most 3 people per company, verified emails only, 3 emails
per campaign and their timing, and when a mailbox counts as ready. Your
`my-rules.md` wins over them.

Four rules cannot be changed: Apollo credits always need your yes, campaigns
are always drafts, every step is logged, and no email makes a claim the brand
cannot stand behind (no approval promises, no rates, fees or settlement
times).

## What is in here

| Path | What it is |
|---|---|
| `.claude/skills/zepapay-gtm/SKILL.md` | The workflow, step by step |
| `.claude/skills/zepapay-gtm/rules/` | The default rules and the template for your own |
| `.claude/skills/zepapay-gtm/flows/` | One file per step, including the team log |
| `.claude/skills/zepapay-gtm/scripts/` | The list cleaner, the Smartlead loader and the mailbox check |
| `.claude/settings.json` | Installs the `highrisk-cold-email` plugin for this project |
| `.mcp.json` | The Apollo connection |
| `gtm-runs/` | One folder per list. Not in git, because it holds lead data |
