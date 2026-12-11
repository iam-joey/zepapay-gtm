# Onboarding

Use this the first time a rep works with the skill, and whenever they ask to
be set up ("set me up", "how do I start", "check my setup", "connect
Smartlead").

You can tell it is the first time when there is no `my-rules.md`: not in the
project folder, not in the Claude Project's files, and not attached or pasted
in the chat.

The rep is a sales person, not an engineer. Walk them through one thing at a
time, in plain words, and test each connection yourself so they do not have to
guess whether it worked. If they came with a task ("find forex brokers in
Cyprus"), finish the whole setup first and then do the task. No step runs
until Apollo, Smartlead and the email skill are all in place (`SKILL.md`,
"Before step 1"). Notion and Gmail are optional: never hold up the setup for
them.

## 0. Make one home for the work

Everything the rep does should live in one place, so their rules and their
lists are there in every session. Check this first, because the rest of the
setup is saved into it.

- **Claude Code or the desktop app's Code tab:** the home is a folder. Ask
  the rep to make one for outbound work (for example `outbound`) and to open
  Claude in it every time. Their `my-rules.md`, their `.env` and their
  `gtm-runs/` lists are saved in it. The plugin itself is installed once and
  works in any folder.
- **Cowork:** the home is a folder too. Ask the rep to make one (for example
  `outbound`) and to pick it every time they start an outbound task. Their
  `my-rules.md`, their `gtm-runs/` lists and their log file are saved in it.
- **Claude chat:** the home is a Claude Project. Ask them to create one (for
  example "Outbound") and to start every outbound chat inside it. Their
  `my-rules.md` goes into the Project's files.

## 1. Connect the two services

Apollo and Smartlead are all a rep needs. Check which connectors this session
has, then help with the ones that are missing. The steps differ between
Claude Code and the Claude app (chat and Cowork), so first work out which one
the rep is in (Claude Code has a terminal).

### Apollo: finding companies, people and emails

No API key. The rep signs in with their own Apollo account in the browser, the
same way they log in to Apollo normally (password, Google, or a code Apollo
sends to their email), then approves the connection. Credits are spent from
their own balance.

- **Claude chat and Cowork:** Settings > Connectors > add Apollo, then sign
  in.
- **Claude Code:** in a terminal in the project folder, run
  `claude mcp login apollo`. A browser opens; sign in and approve.

### Smartlead: campaigns, contact history, mailboxes, test emails

This one needs an API key. The rep finds it in Smartlead under
Settings > API Keys. If they cannot see that page, the team's Smartlead admin
can give them the key.

- **Claude chat and Cowork:** Settings > Connectors > Add custom connector,
  with this address, their key in place of `YOUR_KEY`:
  `https://mcp.smartlead.ai/sse?user_api_key=YOUR_KEY`
- **Claude Code:** run these two lines once in a terminal in the project
  folder, with their key in place of `YOUR_KEY`:

  ```bash
  claude mcp add --transport sse --scope local smartlead "https://mcp.smartlead.ai/sse?user_api_key=YOUR_KEY"
  echo 'SMARTLEAD_API_KEY=YOUR_KEY' > .env
  ```

In Claude chat and Cowork, also tell the rep how to set the connector's
permissions, so the run does not stop for a click at every tool: every
Apollo and Smartlead tool on "Always allow". Say that the skill's own rules
still apply (a yes before credits are spent; a start only on their request
and confirmation), and that a rep who wants a second check can leave the
Smartlead tools that start, pause, stop or delete a campaign on "Ask every
time". Then they switch both connectors on for the chat,
in the tools menu next to the message box.

The key goes into the connector settings or the terminal, never into the
chat. A key typed into a chat stays in the conversation history, where anyone
with access to that chat can read it. If the rep pastes a key in the chat
anyway, do not repeat it back or save it to a file other than `.env`; tell
them to make a new key in Smartlead and delete the old one.

### Notion: the team log (optional)

Ask the rep once to connect Notion, and say they can skip it: "Connect
Notion and I keep your log there. Or skip it and I keep it in a file." No
API key; they sign in with their Notion account. Do not ask a second time.

- **Claude chat, Cowork and Claude Code:** Settings > Connectors > add
  Notion, then sign in.
- If their account opens the team's page `Zepapay GTM Log`, the log goes
  there.
- If it does not, they are in another Notion workspace. Make an empty copy
  of the two log tables in their own Notion, without asking for a name or a
  place (`flows/log.md`, "Notion"), and log there.
- If Notion is skipped, or the copy cannot be made (no permission, a
  connector error), the log is a file in their folder (`flows/log.md`, "The
  log file"). Say it in one line and move on.

### Gmail: showing the test email in the chat (optional)

With Gmail connected, the skill reads the test email from the rep's inbox,
shows it in the chat and checks it. Without it, the rep opens the test email
themselves. Nothing else changes.

- **Claude chat, Cowork and Claude Code:** Settings > Connectors > add
  Gmail, then sign in with the account that owns the address the test emails
  go to.
- The skill reads the test emails only. It opens nothing else in the rep's
  mail, and it never sends, replies, labels or deletes there.

### The email skill

Step 6 uses the `highrisk-cold-email` skill.

- **Claude Code:** it is installed together with this plugin, as a
  dependency, so there is nothing to do. If it is missing, running the
  install command from the README again brings it in. Its repo is public,
  so no GitHub account is needed.
- **Claude chat and Cowork:** if `highrisk-cold-email` is not in the list of
  skills, download `highrisk-cold-email.skill` from
  `https://github.com/knivef/highrisk-cold-email/tree/main/dist` and upload
  it under Settings > Skills.

### The ICP builder (recommended)

The `icp-builder` skill saves a brand's target as a reusable profile:
buyer group, leave-outs, countries, role order, credit cap, segments and
sending plan, through a few multiple-choice questions. "Run <Brand>'s ICP"
then starts at step 1 with those filters. It is optional: never hold up the
setup for it, and ask once.

- **Claude Code:** `claude plugin install zepapay-icp-builder@zepapay-gtm`
  in a terminal, then restart Claude.
- **Claude chat and Cowork:** download `icp-builder.skill` from
  `https://github.com/knivef/zepapay-emails-gtm/tree/main/dist` and upload
  it under Settings > Skills.

If the rep skips it, the brand step still proposes who to target on every
run.

## 2. Test each connection

Do one small, free, read-only call per service and show the result as a short
list. Nothing here spends credits or changes anything.

| Service | Test | What to report |
|---|---|---|
| Apollo | Read the credit balance, or list the saved lists | "Apollo: connected, 1,918 credits left" |
| Smartlead | List the campaigns | "Smartlead: connected, 14 campaigns" |
| Email skill | See whether `highrisk-cold-email` is in the list of skills | "Email skill: installed" |
| Notion (optional) | Only if a Notion connector is there: open the `GTM Activity Log` table (`flows/log.md` has its address). If it does not open, make the rep's own copy | "Log: the team's Notion", "Log: your Notion" or "Log: a file in your folder" |
| Gmail (optional) | See whether a tool that searches Gmail is available. Do not search anything. | "Gmail: connected" or "Gmail: not connected, you check test emails yourself" |

For anything that fails, say what failed and the one step that fixes it. Do
not carry on to a step that needs a service that is not connected. Notion and
Gmail never count as failed: without them the log is a file and the rep
opens the test email themselves.

## 3. Ask their name

"What name should I use for you in the log?" It fills the `Who` column, so
anyone reading the log can see who ran what.

Then ask which email address test emails should go to. It is saved in
`my-rules.md` as "My email". Step 10 sends the test email there and nowhere
else.

## 4. Show the rules

Tell the rep there are two kinds of rules, in a few lines each.

**The team's default rules** (they apply unless you change them):

- At most 3 people per company, decision makers only.
- Verified emails only.
- 3 emails per campaign: day 0, then 2 days later, then 3 days after that.
- One campaign per group of roles: finance, leadership, tech.

**The four rules nobody can change:**

- Apollo credits are only spent after you say yes to the exact number.
- Campaigns are created in Smartlead as drafts. The skill can attach
  mailboxes, send you a test email and set the timing, each on your yes. It
  starts a campaign only when you ask for it in the chat and then confirm
  the list it shows you.
- Every step is written to the log: the team's Notion when you have it, a
  file in your folder when you do not.
- No email promises approval or quotes rates, fees or settlement times.

## 5. Offer their own rules

"Want to change any of the defaults for your runs? Tell me in plain words and
I will save them as your rules. You can change them any time by saying 'change
my rules'."

Create their `my-rules.md` as a copy of `rules/my-rules-template.md`: their
name and email filled in, plus a value in the **My rule** column for each rule they
asked to change. Keep every row, and leave the others empty: an empty row
means the team default. Create it
even when they change nothing, holding only their name. That file is how the
next chat knows this rep has been set up.

Where the file goes:

- **Claude Code and Cowork:** save it as `my-rules.md` in the work folder.
- **Claude chat:** give them the file and tell them to add it to the files of
  the Claude Project they use for this work. Say why: a new chat does not
  remember the last one, so without the file in the Project the skill will
  ask their name again and run on the defaults. If they are not working in a
  Project, suggest they make one for outbound work.

## 6. Show what they can ask for

End with three or four examples, so they know what to type next:

- "Here is our site. Who should we go after?"
- "Build an ICP for RampMatch." (with the ICP builder), then "Run RampMatch's ICP."
- "Find forex brokers in Cyprus."
- "Here is a list of companies. Find the decision makers."
- "Which mailboxes are warmed up?"
- "What was done today?"

Then go back to what the rep asked for, if they came with a task, and start
at the right step (`SKILL.md`, "Where to start").

## Every run after onboarding

Do not repeat any of this. At the start of a run, say in one line which of the
rep's own rules are in force ("Running with your rules: 2 people per company,
4 emails."), or that it is the team defaults.

If the rep says "change my rules" or "show my rules", or states a new rule,
update `my-rules.md` the same way and hand them the new file in Claude chat.
