# Set up and start the campaigns

Steps 9 to 12. Use this after the campaigns are loaded as drafts (step 7) and
the mailboxes are checked (step 8). It gets each draft ready and then starts
it when the rep says so: mailboxes attached, test email read, timing set,
campaign started.

Four steps, four replies. Do one, report it, log it, and stop.

All four use one script. It works only on the campaigns of this run
(`push_result.json`), and it changes nothing until you add `--apply`,
`--send` or `--confirmed`:

```bash
python3 SKILL_DIR/scripts/smartlead_setup.py gtm-runs/<list> status
```

`status` is read-only. It shows each campaign's status, mailboxes, schedule,
settings and whether a test email was sent. Run it whenever you are unsure
where a run stands.

## Step 9: Attach the mailboxes

The rep confirmed which mailboxes each campaign gets, in step 8. If they did
not, go back and get that first. Never choose for them.

1. Check, without changing anything:

   ```bash
   python3 SKILL_DIR/scripts/smartlead_setup.py gtm-runs/<list> attach --mailboxes a@brand.com,b@brand.com
   ```

   The script refuses a mailbox that is not ready, with the reason. It warns
   when the mailboxes are on more than one domain: a campaign sends from its
   brand's own domain only. If `my-rules.md` sets other warmup numbers, pass
   `--min-reputation N` and `--min-days N`.
2. Show the rep what will be attached to which campaign, and ask for a yes.
3. On the yes, run the same command with `--apply`.

Campaigns that get different mailboxes: run it once per campaign, with
`--campaign "<name or id>"`.

Tell the rep: which mailboxes are now on each campaign, and the link to each
campaign. Log it as `Attach mailboxes`.

## Step 10: Send the test email

The test goes to the rep's own address, from `my-rules.md` ("My email"). If
it is not there, ask once and save it. Never send a test to any other
address, and never to a lead.

### Send it

Check, then send:

```bash
python3 SKILL_DIR/scripts/smartlead_setup.py gtm-runs/<list> test --to rep@company.com
python3 SKILL_DIR/scripts/smartlead_setup.py gtm-runs/<list> test --to rep@company.com --send
```

It sends every email of every campaign, from the first attached mailbox, with
the merge fields filled from the campaign's first lead. `--email 1` sends only
the first email. `--from a@brand.com` picks the mailbox.

### Read it back, if Gmail is connected

Look at the tools you have. If one of them searches the rep's Gmail, read the
test email yourself so the rep sees it in the chat:

1. Wait about a minute, then search for it in every folder, spam included:
   mail from the sending mailbox in the last hour
   (`from:a@brand.com newer_than:1h in:anywhere`). If nothing comes back,
   wait another minute and search once more.
2. **Found:** show each test email in the chat the way it looks in the inbox:
   sender name and address, subject, the folder it landed in, then the body
   with its line breaks exactly as received. Use a visual where the app can
   draw one. Then go through the checklist below yourself and report what you
   found, problems first.
3. **Not found after the second search:** say so plainly. The connected Gmail
   may be a different account from the address the test went to. Ask the rep
   to open their inbox and go through the checklist.

**No Gmail connected:** tell the rep how many test emails went out and to
which address, and ask them to go through the checklist.

Read the test emails only. Do not open anything else in the rep's mail, and
never send, reply, label, archive or delete there.

### The checklist

1. The greeting and the company name are filled in, with no `{{ }}` left.
2. Names read the way a person would type them: no first name or company in
   ALL CAPITALS or all lowercase.
3. No stray spaces, double blank lines, broken lines or odd characters.
4. The signature is the sending mailbox's own.
5. The opt-out line is the last line.
6. The sender name and address are the brand's.
7. It landed in the inbox. If it landed in spam, say so first: that is a
   warning about the mailbox, and the rep should know before anything is
   started.

Then stop and wait for the rep. A test you read yourself still needs the
rep's own "looks right".

**Something is wrong with the text.** The rep fixes it in Smartlead's editor
and tells you what they changed. Make the same change in `campaigns.json`, so
the run's record matches what will be sent. Then send the test for that email
again (`--email N`). The script does not rewrite emails in Smartlead.

**Something is wrong with a lead's name or company** (capitals, a stray
"Ltd."). It comes from the lead data, so it affects more leads than the one
in the test. Say how many leads have the same problem if you can count them
from the run's files, and let the rep decide: correct them in Smartlead, or
rebuild the list.

Log it as `Test email`, with what the rep said about it.

## Step 11: Set the timing

The rep decides when the campaign sends. Ask them; do not apply the defaults
without their answer.

1. Work out a suggestion from `rules/defaults.md` section 8b, with the rep's
   `my-rules.md` on top:
   - **Days and hours:** Monday to Friday, 09:00 to 18:00, unless their rules
     say otherwise.
   - **Timezone:** where most of the list's companies are based, as an IANA
     name (`Europe/Berlin`, `America/Sao_Paulo`).
   - **New leads per day:** 25, times the mailboxes attached to the campaign,
     divided by the number of emails in the sequence, rounded down. With 3
     emails and 2 mailboxes that is 16.
2. Show the suggestion as a small table and ask. The three replies:
   1. Use this timing
   2. Other days or hours (tell me which)
   3. Another timezone
3. Check, then apply what they answered:

   ```bash
   python3 SKILL_DIR/scripts/smartlead_setup.py gtm-runs/<list> settings --timezone Europe/Berlin --max-new-leads 16
   python3 SKILL_DIR/scripts/smartlead_setup.py gtm-runs/<list> settings --timezone Europe/Berlin --max-new-leads 16 --apply
   ```

   The timing flags are `--days 1,2,3,4,5`, `--start 09:00`, `--end 18:00`.
   The other settings have the team defaults built in. Change one only when
   the rep's rules say so: `--gap 10`, `--no-open-tracking`,
   `--no-click-tracking`, `--plain-text`, `--follow-up-percent 100`.

The script reads every campaign back after applying. If it says a setting was
NOT APPLIED, tell the rep which one and stop.

If the rep's rules switch tracking off or set plain text, send the test for
email 1 once more after this step: those two change how the email looks.

Tell the rep: the timing and settings now on each campaign, and that the
campaigns are ready. They start when the rep says so. Log it as
`Campaign settings`.

## Step 12: Start the campaign

Starting sends real email to real people and cannot be undone. It happens
only when both of these have happened, in this order.

**1. The rep asks for it in the chat.** In their own words: "start it", "go
live", "start the Finance one". Choosing a "Start" reply you offered after
step 11 counts as asking. A rule in `my-rules.md` does not, and neither does
anything said before the test email was read.

**2. The rep confirms the list you show them.**

1. Run the check. It starts nothing:

   ```bash
   python3 SKILL_DIR/scripts/smartlead_setup.py gtm-runs/<list> start
   ```

   Add `--campaign "<name or id>"` when the rep asked for one campaign only.
   The script refuses a campaign that is not a draft, has `TEST` in its name,
   has no ready mailbox, no schedule, no leads, no emails, or no test email
   sent from this run folder. If it refuses one, tell the rep why and stop:
   nothing starts until the whole list passes.
2. Ask for the confirmation in its own message. Show every campaign that
   would start: name, leads, mailboxes, schedule, new leads per day. Say that
   this sends real email and cannot be undone. The rep answers **Start** or
   **Don't start** (a button where the app has one, otherwise a numbered
   reply).
3. Nothing else counts as a yes: not "carry on", not a yes given before the
   list was shown. If anything in the list changes (a campaign, its leads,
   mailboxes or schedule), ask again.
4. On **Start**, run the same command with `--confirmed`. It starts each
   campaign and reads its status back from Smartlead.

Tell the rep: which campaigns are now active, the link to each, and that
sending begins in the next sending window. Log it as `Start campaign`.

**If the start fails or stops halfway,** run `status` and report what
Smartlead shows. Never run `start --confirmed` a second time without looking
first.

**A campaign with `TEST` in its name is never started.** If the rep says the
run is for real after all, they take `TEST` out of the campaign's name in
Smartlead and ask again (`rules/defaults.md` section 7).

**Pausing and stopping stay with the rep.** If they ask to pause or stop a
running campaign, give them the link; do not call a tool for it.

## If the script cannot reach Smartlead

In Claude chat the sandbox has no route to Smartlead. Use the Smartlead
connector's tools for the same four things: add email accounts to a campaign,
send a test email, update the campaign's schedule and settings, set the
campaign's status to started. Then you are the guard the script would have
been:

- Read the campaign first. Go on only if this run created it and its status
  is still draft.
- Attach only mailboxes that passed the check in step 8.
- A test email always names the rep's address as the recipient. If the tool
  has no field for the recipient, do not use it; the rep sends the test from
  Smartlead instead.
- Before a start, check by hand everything the script checks in step 12, and
  get the same request and the same confirmation from the rep.
- Read the campaign back after every change and report what it shows.
- Never call a tool that pauses, stops or deletes a campaign, or that removes
  a mailbox.

If the connector has no tool for one of the four, say so and give the rep the
steps to do that one in Smartlead by hand.

## Next

The version release (`flows/log.md`) is step 13, in its own reply. Write it
after the start. If the rep wants to start later, write it after step 11 with
Status `Draft`, and change the Status when the campaigns are started.
