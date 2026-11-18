# zepapay-gtm

Zepapay's outbound sales workflow as a Claude plugin. It finds companies and
decision makers in Apollo, gets their emails, writes the campaigns and loads
them into Smartlead as drafts. Every step is logged in Notion. It never sends
an email.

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

1. Find companies
2. Find the people in them
3. Pick the decision makers (at most 3 per company)
4. Get emails (uses Apollo credits, only after you allow it)
5. Clean the list and split it into campaigns
6. Write the emails
7. Load the campaigns into Smartlead as drafts
8. Check the mailboxes
9. Log the release
