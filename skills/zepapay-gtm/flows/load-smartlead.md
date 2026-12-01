# Load into Smartlead

Step 7. Use this only after the rep has read the emails and said yes.

## Check first

```bash
python3 SKILL_DIR/scripts/smartlead_push.py gtm-runs/<list>/campaigns.json
```

Without `--push` this only checks: variables that would send blank, unfilled
placeholders, a missing first subject, emails that run long, two emails with the same
angle, the wrong number of emails, and any lead not marked verified. Fix every error before loading.
This matters most when the rep built the list or wrote the emails themselves,
because nothing has checked them yet.

## Create the draft campaigns

```bash
python3 SKILL_DIR/scripts/smartlead_push.py gtm-runs/<list>/campaigns.json --push
```

This needs `SMARTLEAD_API_KEY`, either in the environment or in a `.env` file
in the project folder. It creates each campaign,
saves the emails and adds the leads. The campaigns are drafts. Tell the
rep what comes next: the mailbox check, then attaching mailboxes, a test
email and the timing, each on their yes. Nothing reaches a lead until they
ask for the campaign to be started and confirm it.

The script records what it created in `push_result.json` and will not create
the same campaign twice.

Add `--allow-contacted` only when the rep wants to email people who are
already in another Smartlead campaign, for example re-working an old list with
a new angle. Without it Smartlead leaves those leads out.

**If the script cannot reach Smartlead** (in Claude chat, the sandbox has no
route to it), do the same three things with the Smartlead connector's tools:
`create_campaign`, then `save_campaign_sequences`, then
`add_leads_to_campaign`. Two things the script handles that you must then do
yourself:

- In the lead settings, `true` means "leave these leads out". Send
  `ignore_global_block_list`, `ignore_unsubscribe_list` and
  `ignore_community_bounce_list` as `true`. Send
  `ignore_duplicate_leads_in_other_campaign` as `true`, or `false` when the
  rep wants to re-contact people from an older campaign.
- Smartlead's reply reports how many leads were uploaded, not how many were
  kept. Read the campaign's leads back and tell the rep the real number.

In this step, never call the connector's tools that attach mailboxes or
change settings: those are steps 9 and 11 (`flows/set-up-campaigns.md`).
In no step call a tool that deletes anything. A campaign's status changes
only in step 12, on the rep's request and confirmation.

## Next

Log it (`flows/log.md`, step `Load to Smartlead`): each campaign's name, its
lead count as read back from Smartlead, and its link. Give the rep every
campaign's link in the reply.

Stop here. The mailbox check (`flows/check-mailboxes.md`) is the next step, in
its own reply.
