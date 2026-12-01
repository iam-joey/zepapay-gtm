# Check the mailboxes

Use this after the campaigns are loaded into Smartlead, or whenever the rep
asks which mailboxes are warmed up. It only reads from Smartlead.

Sending from a mailbox that is not warmed up lands in spam and damages the
domain, so this comes before any mailbox is attached to a campaign.

## Run the check

```bash
python3 SKILL_DIR/scripts/smartlead_mailboxes.py --out gtm-runs/<list>
```

It reads every mailbox and marks each one ready or not ready, using the rule
in `rules/defaults.md` section 9: warmup on, reputation 95% or higher, 14 days
or more of warmup, and a working connection. If `my-rules.md` sets other
numbers, pass `--min-reputation N` and `--min-days N`. It writes
`mailboxes.csv` into the run folder.

**If the script cannot reach Smartlead** (in Claude chat), use the Smartlead
connector's tool that lists email accounts and apply the same rule yourself.
Each account carries its warmup status, warmup reputation, the date warmup
started, the daily limit, and whether sending and receiving connect.

This is its own step. Do not run it in the same reply as the load into
Smartlead, and do not attach mailboxes in the same reply as this.

## Tell the rep

Show the mailboxes, do not only count them.

1. How many mailboxes are ready, out of how many.
2. A table of every mailbox, grouped by domain: mailbox, domain, ready or
   not, reputation, days of warmup, daily limit.
3. Each mailbox that is not ready, with the reason ("warmup not set up",
   "warming for 6 days, needs 14").
4. **A suggestion per campaign.** For each campaign just loaded, name the
   mailboxes you would attach. Pick ready mailboxes on the domain of the
   campaign's brand (a Sepa Mint campaign sends from a Sepa Mint mailbox).
   Never suggest another brand's mailbox: one company should hear from one
   brand, and a mismatch between the brand in the email and the sender's
   domain looks like phishing. If the brand has no ready mailbox, say so and
   say what is needed (warm one up, at least 14 days).
5. **The daily load and how safe it is.** For each day of the campaign,
   count the emails going out (first emails, then each follow-up on its day)
   and divide by the suggested mailboxes. Show it as a small table: day,
   emails, per mailbox. Then rate it with the bands in `rules/defaults.md`
   section 9b: up to 25 per mailbox per day is low risk, up to the mailbox's
   daily limit is medium, above it is high. The bands are a rule of thumb,
   not a measured probability; do not invent a percentage.
6. If the load is medium or high, say what would bring it down: more days,
   fewer leads per day, or more mailboxes on that brand's domain.

Then stop and let the rep confirm or change the suggestion. Attaching the
mailboxes they confirmed is the next step (`flows/set-up-campaigns.md`), in
its own reply.

Do not rely on Smartlead's "total warmup emails sent" number. It reads 0 on
mailboxes that have clearly been warming, so it says nothing either way.

This step only reads. Never attach a mailbox here, and never change a
mailbox's warmup or sending limits in any step.

## Next

Add a `Mailbox check` row to the team log (`flows/log.md`) and stop.

Attaching the mailboxes (step 9, `flows/set-up-campaigns.md`) is the next
step, in its own reply.
