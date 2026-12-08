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

## Install

### Cowork or Claude chat (no terminal)

1. Download two files:
   - `zepapay-gtm.skill` from the `dist` folder of this repo
   - `highrisk-cold-email.skill` from the `dist` folder of
     [knivef/highrisk-cold-email](https://github.com/knivef/highrisk-cold-email/tree/main/dist)
2. In Claude, open Settings, find Skills, and upload both files.
3. Start a chat and say **"set me up"**. It shows you how to connect Apollo
   and Smartlead, and tests both.

### Claude Code

```bash
claude plugin install zepapay-gtm --marketplace https://github.com/iam-joey/zepapay-gtm.git
```

This also installs `highrisk-cold-email`, the skill that writes the emails.

Then open Claude in a folder for your outbound work and say **"set me up"**.

### After a change to the skill

Build the upload file again, from the repo's top folder:

```bash
(cd skills && zip -q -r -X ../dist/zepapay-gtm.skill zepapay-gtm -x 'zepapay-gtm/evals/*' -x '*.pyc' -x '*__pycache__*' -x '*.DS_Store')
```

## Steps

Planning campaigns in the team's Notion calendar? Ask **"what is next?"**
and pick one. Its row is updated as the run goes.

Not sure who to target? Give it a brand's website first. It researches the
brand and proposes 3 to 5 buyer types for you to pick from.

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
