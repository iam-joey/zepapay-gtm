# zepapay-gtm

Zepapay's outbound sales workflow as a Claude plugin. It finds companies and
decision makers in Apollo, gets their emails, writes the campaigns, loads
them into Smartlead as drafts and gets them ready: mailboxes attached, a
test email sent to you, the timing you choose. Every step is logged in
Notion. It starts a campaign only when you ask for it in the chat and then
confirm.

## You need

- Claude Code
- GitHub access to this repo and to `knivef/highrisk-cold-email`
- An Apollo account
- A Smartlead API key
- Access to the Notion page `Zepapay GTM Log`

## Install

```bash
claude plugin install zepapay-gtm --marketplace git@github.com:iam-joey/zepapay-gtm.git
```

This also installs `highrisk-cold-email`, the skill that writes the emails.

Then open Claude in a folder for your outbound work and say **"set me up"**.

## Steps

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
