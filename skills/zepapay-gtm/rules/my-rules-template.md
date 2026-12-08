# My rules

How this file works:

- Each row is one rule. The middle column is the team default.
- To change a rule, write your value in the **My rule** column.
- Leave **My rule** empty to keep the default.
- You can also just tell Claude ("change my rules: 2 people per company") and
  it fills in the row for you.

Save this file as `my-rules.md` in your project folder (in Claude chat: in the
files of your Claude Project).

## Me

| Rule | My rule |
|---|---|
| My name (used in the log) | |
| My email (test emails are sent here) | |
| My campaign calendar (empty: the team's Campaigns table in Notion, if I can open it) | |
| Where my log goes (empty: the team's Notion if I can open it, otherwise my own Notion copy or a file in my folder) | |

## Who to contact

| Rule | Team default | My rule |
|---|---|---|
| Titles to contact | C-suite, and heads and managers of finance, payments, partnerships and product | |
| Extra titles to contact | None | |
| Titles never to contact | Marketing, sales, HR, legal, compliance, design, support, junior roles | |
| Category 2 (a second group, run as its own campaign) | Not set | |
| People per company, at most | 3 | |

## Companies

| Rule | Team default | My rule |
|---|---|---|
| Company size, at most | No limit | |
| Countries or regions | Whatever the request says | |
| Kinds of company to leave out | None | |
| Companies never to contact (names or websites) | None | |

## Emails

| Rule | Team default | My rule |
|---|---|---|
| Emails per campaign | 3 | |
| Days between emails | Day 0, then 2 days, then 3 days | |
| Angle of each email | Chosen by the email skill, a different one per email | |
| Language | English | |
| Brand to send from | Chosen by the email skill from the kind of company | |
| Email quality | Verified only, catch-all held back | |

## Mailboxes

| Rule | Team default | My rule |
|---|---|---|
| Warmup days before a mailbox is ready | 14 | |
| Warmup reputation needed | 95% | |

## Sending

| Rule | Team default | My rule |
|---|---|---|
| Sending days | Monday to Friday | |
| Sending hours | 09:00 to 18:00 | |
| Timezone | Where most of the list is based | |
| Minutes between emails | 10 | |
| New leads per day | 25 per mailbox, divided by the emails in the sequence | |
| Open and click tracking | On | |
| Test emails | Every email of every campaign | |

## Anything else

Write other instructions here as plain sentences, one per line. Claude will
read them before every step and ask if one is unclear.

-

## What Claude learned from me

Claude adds a line here when you correct it or ask for something to be done
differently, so you never have to say it twice. Delete a line to make it
forget, or tell Claude "forget that".

-

## What you cannot change here

Four team rules stay as they are: Apollo credits always need your yes, a
Smartlead campaign is started only when you ask for it in the chat and then
confirm, every step is written to the log, and no email makes a claim
the brand cannot stand behind (no approval promises, no rates, fees or
settlement times).
