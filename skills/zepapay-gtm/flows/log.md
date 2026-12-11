# The log

Every step of every run is written to a log, without being asked. A step
that is not in the log did not happen as far as anyone else can tell.

## Where it lives

The log has two homes. Notion is optional: a rep who has no Notion, or whose
Notion is a different workspace from the team's, still runs every step.

| Home | When it is used |
|---|---|
| The team's Notion log | The rep's Notion account opens the two tables below |
| The rep's own Notion log | Notion is connected but the team's tables do not open: an empty copy of the two tables, made in the rep's own Notion |
| A log file | No Notion connector, or the copy could not be made |

Work out which one at the start of a run (`SKILL.md`, "Before step 1") and
say it in one line: "Log: the team's Notion", "Log: your Notion" or "Log: a
file in your folder". Never stop a run because of Notion. Onboarding asks
the rep once to connect it; if they skip it, the log is a file.

### Notion

The page `Zepapay GTM Log`, written through the Notion connector. It has two
tables:

| Table | What it holds | Data source |
|---|---|---|
| `GTM Activity Log` | One row per step, every run | `collection://41bf5607-bd24-8130-9c59-000b4796fcaf` |
| `GTM Version Releases` | One row per finished run that reached Smartlead | `collection://41bf5607-bd24-812a-a6f7-000b9e15c96f` |

1. If the rep's `my-rules.md` has addresses under "Where my log goes", use
   those. Otherwise use the data sources above.
2. If the team's tables do not open, the rep is in another Notion
   workspace. Make them their own copy, without asking and without asking
   for a name or a place:
   - First search their Notion for a page named `Zepapay GTM Log` that
     already has both tables. If it is there, use it.
   - If not, create a page named `Zepapay GTM Log` and, on it, the two
     tables `GTM Activity Log` and `GTM Version Releases`, with exactly the
     columns, types and select options listed below. Leave them empty.
   - Save both table addresses in their `my-rules.md` under "Where my log
     goes", and tell the rep in one line, with the link: "I made a log in
     your Notion."
   - Copy the structure only. Never copy rows from the team's log into
     someone else's workspace.
3. If the copy cannot be made (no permission, a connector error), do not
   retry and do not ask the rep to fix it. Use the log file and say so in
   one line.
4. If Notion stops working in the middle of a run, write the row to the log
   file, tell the rep in one line ("Notion did not take the row. I saved it
   in the log file."), and carry on. When Notion works again, copy the saved
   rows across, oldest first, before writing the next one.

### The log file

Two files in the rep's work folder, made on the first run:

| File | What it holds |
|---|---|
| `gtm-runs/activity_log.md` | One row per step, every run |
| `gtm-runs/releases.md` | One entry per finished run that reached Smartlead |

- Each is a markdown table with the same columns as the Notion table, newest
  row at the bottom. Fill `Logged at` yourself, with the date and time.
- What would go in a Notion row's page (skipped leads, campaign links,
  mailboxes) goes under the table, in a section headed with the row's
  `Entry`.
- Wherever this file says "the row's page" or "the page body", read "the
  section under the table" when the log is a file.
- In Claude chat there is no folder. Keep the log as one file in the chat,
  show the new row in each reply, and hand the rep the file at the end of
  the run to add to their Claude Project. Read it from the Project's files
  at the start of the next run.
- The log file holds no email addresses, the same as the Notion page.

## Activity Log: one row per step

Add the row as soon as the step is finished, before moving to the next one.

| Column | Type | What goes in |
|---|---|---|
| Entry | Title | `<List name>: <Step>`, e.g. `Europe Accepts Crypto: Find companies` |
| Date | Date | Today |
| Logged at | Created time | The exact time the row was added. Notion fills it in by itself; do not set it. In the log file, write it. |
| Who | Text | The rep's name, from `my-rules.md`. If it is not there, ask once. |
| List | Text | The list name |
| Step | Select | Research, Find companies, Find people, Sort and trim, Review and refine, Get emails, Clean the list, Write emails, Load to Smartlead, Mailbox check, Attach mailboxes, Test email, Campaign settings, Start campaign |
| Tags | Multi-select | From the tag rule below |
| Result | Text | One or two sentences with the numbers |
| Kept | Number | Companies or people kept by this step |
| Skipped | Number | Companies or people left out by this step |
| Credits used | Number | Apollo credits spent in this step, 0 if none |
| Link | URL | Required on every row. Which link is in the table below. If the step has not made its link yet, make it first, then write the row. |

### Which link goes on which row

| Step | Link |
|---|---|
| Research | The Apollo list if one was made, otherwise the main source page. For brand research, the brand's website. |
| Find companies | The Apollo company list |
| Find people | The `People Found` Apollo list |
| Sort and trim | The `Decision Makers` Apollo list |
| Review and refine | The new `Decision Makers v2` (v3, ...) Apollo list |
| Get emails | The `With Emails` Apollo list |
| Clean the list | The `With Emails` Apollo list |
| Write emails | The `With Emails` Apollo list |
| Load to Smartlead | The first campaign in Smartlead. Every campaign's link goes in the row's page. |
| Mailbox check | Smartlead's email accounts page, `https://app.smartlead.ai/app/email-accounts` |
| Attach mailboxes | The first campaign in Smartlead. Every campaign's link goes in the row's page. |
| Test email | The first campaign in Smartlead |
| Campaign settings | The first campaign in Smartlead |
| Start campaign | The first campaign in Smartlead. Every started campaign's link goes in the row's page. |

A Smartlead campaign link is
`https://app.smartlead.ai/app/email-campaign/<campaign id>/analytics`.

The one exception: the rep brought their own file and nothing from it is in
Apollo or Smartlead yet. Then leave Link empty and start the Result with "Own
file, no link yet."

Before you tell the rep a step is done, read the row back and check the Link
cell is filled. Give the same link in the reply.

Write the Result the way you would tell a colleague: "496 companies kept, 15
left out: 9 run their own crypto payments, 6 have no website."

If the rep started in the middle, say so in the first row of the run:
"Started at Write emails. Earlier steps were done by the rep."

## The tag rule

Tags let the team filter the log by tool. The step decides the tag. Do not
choose tags by feel.

| Step | Tag |
|---|---|
| Research | Research |
| Find companies | Apollo |
| Find people | Apollo |
| Sort and trim | Apollo |
| Review and refine | Apollo |
| Get emails | Apollo |
| Clean the list | Smartlead |
| Write emails | Emails |
| Load to Smartlead | Smartlead |
| Mailbox check | Smartlead |
| Attach mailboxes | Smartlead |
| Test email | Smartlead |
| Campaign settings | Smartlead |
| Start campaign | Smartlead |

Two additions:

- **Own list.** When the companies or people came from the rep's own file and
  not from Apollo, use `Own list` in place of `Apollo` on that row.
- **Credits.** Any row where Credits used is above 0 also gets `Credits`.

The only tags are `Apollo`, `Smartlead`, `Emails`, `Research`, `Own list` and
`Credits`. Do not add new ones without the rep asking for it.

## Skipped leads go in the row's page

The team wants to know why each lead was skipped, not only how many. In the
body of the row's Notion page, add:

1. The reasons with counts ("over the limit of 3 per company: 52").
2. A table of every skipped company or person with its reason: name, company,
   title, reason. The scripts write these to `skipped.csv`,
   `people_skipped.csv` or `companies_left_out.csv`; copy from there.

Leave email addresses out of the page. Never put this detail anywhere outside
the team's workspace or the rep's own work folder. Lead data does not go to
GitHub.

The other rows carry their detail the same way: `Load to Smartlead` lists each
campaign with its link and lead count, and `Mailbox check` lists each mailbox
that is not ready and why. `Attach mailboxes` lists the mailboxes now on each
campaign, `Test email` which emails were sent, whether you read them back
from Gmail and what the rep said about them, and `Campaign settings` the
timing and settings applied. `Start campaign` lists each campaign that was
started, and says that the rep asked for it and confirmed the list. Leave the
rep's own email address out of the page.

`Attach mailboxes`, `Campaign settings` and `Test email` were added to the
Step column in rules version 9, and `Start campaign` in version 10. If Notion
refuses one because the option is not in the column yet, tell the rep and add
the option on their yes.

## Version Releases: one row per finished run

A version release is a snapshot of one run that reached Smartlead. Write it
after the start (`flows/set-up-campaigns.md`, step 12), as the last step of
the run. If the rep wants to start later, write it after the settings step.
It goes in the `GTM Version Releases` table, not in the Activity Log. When
the log is a file, it goes in `gtm-runs/releases.md`.

The number: find the highest `Version` in the table (or in the file) and add
one. The first is `v1`.

| Column | Type | What goes in |
|---|---|---|
| Version | Title | `v1`, `v2`, ... |
| Date | Date | Today |
| Logged at | Created time | Filled in by Notion |
| Who | Text | The rep's name |
| List | Text | The list name |
| Brand | Select | The brand the campaigns are sent from, e.g. Offrampr |
| Tags | Multi-select | Every tag used on this run's Activity Log rows |
| Campaigns | Number | How many campaigns were loaded |
| Leads | Number | Total leads loaded |
| Strategies | Text | The angle of each email, in order |
| Timing | Text | `Day 0, +2, +3` |
| Status | Select | Draft until the campaigns are started, then Live. Change it when the skill starts them in step 12, or when the rep says they started them in Smartlead. |

This table has no Link column. The links to every campaign go in the page
body, and the reply to the rep gives the link to the release row itself.

Put this in the row's page body:

```
Rules       defaults version 1
            + my rules: at most 2 people per company
ICP         RampMatch v3 (icp-profiles/rampmatch/profile.json), or "none"
Campaigns   Europe Accepts Crypto | TEST | Offrampr | Finance     41 leads  <link>
            Europe Accepts Crypto | TEST | Offrampr | Leadership  83 leads  <link>
Emails      Finance 1: recipients want bank money, "<subject>"
            Finance 2: how it works, same thread
            ...
Skipped     64 in total: 52 over 3 per company, 12 contacted before
Mailboxes   15 of 25 ready
Attached    a@brand.com, b@brand.com on every campaign
Test email  sent, read back from Gmail, the rep approved it
Settings    Mon to Fri, 09:00 to 18:00, Europe/Berlin, 16 new leads a day
Started     both campaigns, on the rep's confirmation
Credits     124 Apollo credits
```

Under `Rules`, list every rule from `my-rules.md` that differed from the
defaults in this run. Under `ICP`, name the profile and version the run used
(`SKILL.md`, "Before anything", item 4), or "none". That line is what lets someone compare two versions and
see why the results differ.

Do not store the leads themselves or the full email text in a release. They
live in Apollo and Smartlead, and the release links to them.

## Reading the log

When the rep or anyone else asks "what was done today" or "show me the last
release", read the log where it lives (Notion or the log file) and answer
from it: the Activity Log filtered by Date for a daily view, or the newest
row in Version Releases.
