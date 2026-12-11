# zepapay-gtm

Zepapay's outbound sales workflow as a Claude skill. It finds companies and
decision makers in Apollo, gets their emails, writes the campaigns, loads
them into Smartlead as drafts and gets them ready: mailboxes attached, a
test email sent to you, the timing you choose. Every step is logged. It
starts a campaign only when you ask for it in the chat and then confirm.

## You need

- Claude: Cowork, Claude chat or Claude Code
- An Apollo account
- A Smartlead API key

Optional:

- Notion, for the team's shared log. Without it, the log is a file in your
  folder.
- Gmail, to see the test email in the chat. Without it, you open the test
  email yourself.

Recommended:

- The ICP builder ([knivef/zepapay-emails-gtm](https://github.com/knivef/zepapay-emails-gtm)).
  It turns a brand into a saved, reusable target profile through a few
  multiple-choice questions: buyer group, leave-outs, countries, role order,
  credit cap, segments and sending plan. Then "run <Brand>'s ICP" starts this
  workflow at step 1 with those filters, and nobody types the targeting again.

## Install

### Cowork or Claude chat (no terminal)

1. Download two files:
   - `zepapay-gtm.skill` from the `dist` folder of this repo
   - `highrisk-cold-email.skill` from the `dist` folder of
     [knivef/highrisk-cold-email](https://github.com/knivef/highrisk-cold-email/tree/main/dist)
   - Recommended: `icp-builder.skill` from the `dist` folder of
     [knivef/zepapay-emails-gtm](https://github.com/knivef/zepapay-emails-gtm/tree/main/dist)
2. In Claude, open Settings, find Skills, and upload the files.
3. Start a chat and say **"set me up"**. It shows you how to connect Apollo
   and Smartlead, and tests both.

## Connect Apollo and Smartlead (Cowork or Claude chat)

You do this once. Saying "set me up" walks you through the same steps and
tests both connections.

### Apollo

1. In Claude, open **Settings > Connectors**.
2. Find **Apollo** and click **Connect**.
3. Sign in with your own Apollo account and approve.

Credits are spent from your own Apollo balance, and only after you say yes
to the exact number.

### Smartlead

Smartlead has no sign-in button, so you add it as a custom connector with
your API key.

1. In Smartlead, open **Settings > API Keys** and copy your key. If you
   cannot see that page, ask your Smartlead admin for the key.
2. In Claude, open **Settings > Connectors** and click **Add custom
   connector**.
3. Name: `Smartlead`
4. Address, with your key in place of `YOUR_KEY`:

   ```
   https://mcp.smartlead.ai/sse?user_api_key=YOUR_KEY
   ```

5. Click **Add**. Smartlead now shows in your list of connectors.

Keep the key out of the chat. It goes only into the connector's address. If
a key ever lands in a chat, make a new one in Smartlead and delete the old
one.

On a Team or Enterprise plan, custom connectors may be switched off for
members. Then the workspace owner adds Smartlead once, and each person
connects it.

### Permissions

Open each connector in **Settings > Connectors** to set what Claude may do
without asking.

| Connector | Reading (search, list, get) | Writing (create, add, update, send, start) |
|---|---|---|
| Apollo | Always allow | Always allow |
| Smartlead | Always allow | Always allow |

With everything on "Always allow", a run does not stop for a click at every
tool. The skill's own rules still apply: it asks you before it spends Apollo
credits, and it starts a campaign only when you ask for it in the chat and
then confirm.

If you want a second check, set the Smartlead tools that start, pause, stop
or delete a campaign to "Ask every time". Then nothing goes out without a
button press.

### In each chat

Before you start, check that Apollo and Smartlead are switched on for the
chat: open the tools menu next to the message box and turn both on.

### Optional

- **Notion:** Settings > Connectors > Notion > Connect. Your log is kept
  there. Skip it and the log is a file.
- **Gmail:** Settings > Connectors > Gmail > Connect, with the account your
  test emails go to. The skill then shows the test email in the chat. It
  reads the test emails only.

## Install in Claude Code

```bash
claude plugin install zepapay-gtm --marketplace https://github.com/iam-joey/zepapay-gtm.git
```

This also installs `highrisk-cold-email`, the skill that writes the emails.

Recommended: the ICP builder, from the same marketplace.

```bash
claude plugin install zepapay-icp-builder@zepapay-gtm
```

Then open Claude in a folder for your outbound work and say **"set me up"**.
It gives you the two commands that connect Apollo and Smartlead.

## After a change to the skill

Build the upload file again, from the repo's top folder:

```bash
(cd skills && zip -q -r -X ../dist/zepapay-gtm.skill zepapay-gtm -x 'zepapay-gtm/evals/*' -x '*.pyc' -x '*__pycache__*' -x '*.DS_Store')
```

## Steps

Planning campaigns in the team's Notion calendar? Ask **"what is next?"**
and pick one. Its row is updated as the run goes.

Not sure who to target? Give it a brand's website first. It researches the
brand and proposes 3 to 5 buyer types for you to pick from.

Running the same brand again and again? Save its target as an ICP profile
with the ICP builder ("build an ICP for RampMatch"), then say "run
RampMatch's ICP". The run starts at step 1 with the profile's filters and
records the profile's version in the release.

1. Find companies
2. Find the people in them
3. Pick the decision makers (at most 3 per company)
4. Get emails (uses Apollo credits, only after you allow it)
5. Clean the list and split it into campaigns
6. Write the emails
7. Load the campaigns into Smartlead as drafts
8. Check the mailboxes
9. Attach the mailboxes you confirm
10. Send you a test email (shown in the chat when Gmail is connected)
11. Ask you for the timing and apply the sending settings
12. Start the campaign, when you ask for it and confirm
13. Log the release
