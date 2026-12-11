# Find people

Steps 2, 3 and 4. Use this when the rep wants the people to contact, either
inside a company list from `flows/find-companies.md` or straight from a
description ("CFOs at online casinos in Brazil"). Needs the Apollo connector.

## 1. Decide who to look for

The categories in `rules/defaults.md` (section 1), with any changes from the
rep's `my-rules.md`, say who counts. Search for these titles unless the rules
say otherwise:

| Group | Titles to search |
|---|---|
| Finance and payments | CFO, Chief Financial Officer, Finance Director, Head of Finance, VP Finance, Treasurer, Head of Payments, Payments Director, Finance Manager, Payments Manager |
| C-suite | CEO, Founder, Co-Founder, Managing Director, General Manager, COO, Country Manager |
| Partnerships | Head of Partnerships, Partnerships Director, Partnerships Manager |
| Product and tech | CTO, Chief Technology Officer, Chief Product Officer, Head of Product, Product Manager |

Show the rep the titles and the companies or filters you will search, then go.

If an ICP profile is in force, search with its `apollo.people_search` block
and keep people in the order of its `people.priority_order`, at most
`people.max_per_company` per company, with its `people.fallback`. Its roles
replace the categories above for this run only (`meta.engine_overrides` says
which). Titles `leads.py` does not recognise are moved by hand, as section 3
says. If the profile's `people.max_per_company` differs from the email
skill's limit, show that conflict and keep the profile's number unless the
rep says otherwise.

## 2. Search, free

Use `apollo_mixed_people_api_search` with `per_page: 100`.

- Searching inside a company list: pass the companies' Apollo ids as
  `organization_ids`, in batches, with `person_titles`.
- Searching from a description: use `person_titles`, `person_locations` and
  `q_organization_keyword_tags`.

A search costs nothing. It gives back, per person: first name, a masked last
name ("Marcus Du***a"), title, company, the Apollo person id, and a flag saying
whether Apollo has an email. It does not give the email, the full name or the
LinkedIn URL.

Save the results to `gtm-runs/<list>/people_found.csv` with the columns
`apollo_id,first_name,last_name_masked,title,company,has_email`.

Then save everyone found as an Apollo list, `<List name> People Found | TEST`
(how: section 3b). It is free, and the log row needs its link.

Log it (`flows/log.md`, step `Find people`) with that link, give the rep the
link, and stop. Sorting is the next step, in its own reply.

## 3. Sort and trim: 3 per company

Do this before any credits are spent, so they only go to people who will be
contacted.

```bash
python3 SKILL_DIR/scripts/leads.py pick gtm-runs/<list>/people_found.csv --out gtm-runs/<list>
```

It keeps people whose title is in a category and for whom Apollo has an email,
at most 3 per company, most senior first (the order is in `rules/defaults.md`
section 2). If the rep's rules set another limit, add `--max-per-company N`.

It writes `people_picked.csv` and `people_skipped.csv`. Every skipped person
has a reason: title not in a category, no email in Apollo, over the limit for
their company, or the same person listed twice in Apollo (same first name,
masked last name and company), which would otherwise cost two credits.

The script knows the default categories. If the rep's rules add a title it
does not recognise (it shows up under "title not recognised"), move those
people into `people_picked.csv` by hand and say that you did.

Report it as numbers the rep can decide on: "221 people picked at 104
companies: 35 finance, 160 leadership, 26 tech. 169 skipped: 66 have no email
in Apollo, 52 were over 3 per company, 51 are not decision makers."

Then save the picked people as an Apollo list, `<List name> Decision Makers |
TEST` (section 3b), reusing the contacts made in step 2.

Log it (step `Sort and trim`) with that link, and the skipped people and their
reasons in the row's page.

## 3b. Save the people in Apollo lists, free

Do this on every run. The team log needs a link for each step, and a search
on its own leaves nothing in Apollo to link to. It costs no credits.

There are two contact lists: everyone found (`<List name> People Found |
TEST`), made at the end of step 2, and the picked people (`<List name>
Decision Makers | TEST`), made at the end of step 3. The first link goes on
the `Find people` log row and the second on the `Sort and trim` row. Save the
contact ids to `contact_ids.csv` when the contacts are created; step 3 and
step 4 reuse them.

Tell the rep two things: the contacts carry no email and only a short last
name until emails are fetched, and contacts cannot be removed from Apollo
through the connector afterwards.

1. Create them with `apollo_contacts_bulk_create`, 50 per call, with
   `first_name`, `last_name`, `title` and `organization_name`. Pass only
   `contacts`: this tool rejects `run_dedupe` with "Invalid params". Keep to
   50, because the reply for a larger batch is too long to read back, and you
   need the contact ids from it. Apollo rejects
   a last name that contains asterisks ("Ba***r") with "Invalid params", so
   send the visible letters and a full stop: "Ba.".
   Also pass each person's `account_id` when the company is already saved as
   an account (step 5 of `flows/find-companies.md`). Without it the contact
   shows only a company name in Apollo, with no company details or location.
   Get the account ids by calling `apollo_accounts_bulk_create` again with
   the same companies and `run_dedupe: true`: it creates nothing and returns
   them under `existing_accounts`.
2. `label_names` on the contact does not attach the list. Collect the ids of
   the created and existing contacts, then add them with
   `apollo_labels_add_entity_ids_to_label_names` (`modality: "contacts"`), in
   chunks of 100, one call at a time.
3. Read the list back with `apollo_labels_index` and give the rep the count
   and the `app_url`.


## 3c. Let the rep review and refine

The links exist so the rep can open the list in Apollo and look at the real
people before any credit is spent. Give them the links and the numbers, then
stop. What happens next is their call, and it can go several ways:

- **They ask for changes.** "Remove Pillar", "drop this person", "nothing over
  100 employees", "founders only", "only the online casinos". Apply it to
  `people_picked.csv`, and move everyone removed to `people_skipped.csv` with
  the rep's reason in their own words ("removed by Krishna: over 100
  employees"). If the instruction needs a fact the files do not hold (company
  size, what the company does), look it up with a free search first, and say
  what you could not check.
- **They narrow to the best targets.** "Only the ones most likely to buy."
  Ask what makes a company a strong target if they have not said, propose the
  shortlist with one line of reasoning each, and let them correct it.
- **They are happy as is.** Carry on to step 4.

After each round of changes:

1. Make a new Apollo list from the people who remain, reusing the contact ids
   in `contact_ids.csv` (no new contacts are created). Name it with the round:
   `<List name> Decision Makers v2 | TEST`. The connector can add contacts to
   a list but cannot take them out, so a fresh list is the reliable way to
   show the rep exactly who is left.
2. Add a `Review and refine` row to the team log with what the rep asked for,
   how many remain and how many were removed, the new link, and the removed
   people with reasons in the row's page.
3. Give the rep the new link and the new count, and stop again.

Repeat as many times as the rep wants. Never move on to emails just because a
round of changes is finished.

## 4. Get emails, only when the rep says so

Emails come from enrichment (`apollo_people_bulk_match`, by person id), and
each person enriched spends a credit. So:

1. Check the balance with `apollo_usage_stats_credit_usage_stats`.
2. Tell the rep the cost and what is left: "Getting emails for the 221 picked
   people will use about 221 of your 1,918 lead credits."
3. Ask for the allowance in its own message, and give the rep a choice to
   click or pick: **Allow N credits**, **Don't allow**, or another number.
   In Claude Code use the question tool so it is a button; in Claude chat
   make it the numbered replies. "Find me CFOs" is a request to search. It
   is not an allowance to enrich, and neither is "carry on".

Enrich only the people in `people_picked.csv`, or the part of it the rep
names. A rep may want emails for a shortlist only ("just the 30 casinos"):
then the cost is that number, the yes must name that number, and the rest
stay in the list without emails for a later round.

After enriching, save the full records (name, email, email status, title,
company, website, LinkedIn URL, country) to `gtm-runs/<list>/leads.csv`.

Then put the emails where the rep can see them. Enriching does not update the
contacts saved in step 3b, so the Apollo list would still show no emails.
Both steps are free:

1. Update each enriched person's saved contact with `apollo_contacts_update`
   (their id is in `contact_ids.csv`): full `last_name`, `email`, `title` and
   `linkedin_url`.
2. Add those contacts to a new list, `<List name> With Emails | TEST`, and
   give the rep its link.

Log it (step `Get emails`), with the credits used and the link to the
`With Emails` list.

Stop here. Cleaning the list (`flows/prepare-list.md`) is the next step, in
its own reply.

## What not to use

The Apollo connector can also send emails, create sequences, buy sending
domains and mailboxes, and run Apollo's own agent tasks. Leave all of those
alone. Sending goes through Smartlead, where the rep controls the mailboxes,
and the agent tasks spend credits without a clear price.
