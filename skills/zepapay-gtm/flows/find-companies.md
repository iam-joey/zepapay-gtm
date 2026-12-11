# Find companies

Step 1. Use this when the rep wants a list of target companies, not people yet. They
will describe what they want in their own words: "forex brokers in Cyprus",
"online casinos in Brazil that take crypto", "companies like the ones in our
iGaming list". Needs the Apollo connector.

## 1. Turn the request into filters

Write down the filters before searching, and show them to the rep in a small
table so they can correct them. A wrong filter wastes a whole list.

If the rep picked a buyer type first (`flows/understand-brand.md`),
`gtm-runs/<list>/buyer_type.md` already holds the filters. Start from those,
and still show the table.

| What the rep says | Apollo filter |
|---|---|
| Kind of business ("online casino", "forex broker") | `q_organization_keyword_tags`: 3 to 6 keywords, including the words the industry uses for itself |
| Country or region | `organization_locations` (where the company is based) |
| Company size | `organization_num_employees_ranges`, e.g. `"11,50"`, `"51,200"`, `"201,500"` |
| A named company or website | `q_organization_fuzzy_name` (a domain works here too) |
| Tools they use | `currently_using_any_of_technology_uids` |
| "Accepts crypto payments" | `currently_using_any_of_technology_uids`: `bitpay`, `coinbase_commerce`. These are the two crypto checkout providers Apollo detects. Keywords like "accepts crypto" return almost nothing. |
| Things to leave out | `organization_not_locations`, `not_organization_naics_codes` |

If the rep names only a brand or a product and no kind of company, do not
guess the market. Run `flows/understand-brand.md` first: it researches the
brand and proposes buyer types for the rep to pick from.

Apply the company rules from the rep's `my-rules.md` as filters here: size
limits, regions, companies to leave out. Otherwise leave size out unless the
rep gives one. Very small companies (1 to 10 people) are often not real
businesses in Apollo's data, so suggest starting at 11.

The free lookup returns no size, but it filters by size. To record each
company's size, run the same search once per size range ("1,10", "11,50",
"51,100", ...) and note which range each company came back in.

If an ICP profile is in force (`SKILL.md`, "Before anything"), take the
filters from its `apollo.company_search` block instead of building them from
a description, and show them in the same table, with the profile's name and
version above it. Above the profile's `targeting.split_rule` count, split by
its regions (`apollo.region_splits`) and show the count per region before
going on. Apply `apollo.post_filters` when you review the list. The rep can
still change a filter for this run; that does not change the profile.

## 2. Search, free

Use `apollo_organizations_lookup`. It costs no credits. Send
`display_mode: "fuzzy_select_mode"` and `per_page: 100`.

It returns up to 100 companies per call: name, domain, website and Apollo id.
There is no total count in the reply, so keep asking for the next `page` until
a page comes back with fewer than 100. Stop at 5 pages (500 companies) and ask
the rep before going further; a list that big usually means the filters are too
loose.

Do not use `apollo_mixed_companies_search` or any `apollo_agent_*` tool here
on your own. Those spend credits. See step 4.

## 3. Save and report

Save the companies to `gtm-runs/<list>/companies_found.csv` with the columns
`name,domain,website,apollo_id`. Name the list after the request
("forex-cyprus").

Tell the rep:

- how many companies came back, and the filters used
- the companies themselves, shown as `SKILL.md` says ("Show lists as a visual")
- anything that looks off (companies with no website, obvious non-matches)

Then ask what they want changed. Expect one or two rounds of tightening
keywords before the list is good.

Save every company you leave out to `gtm-runs/<list>/companies_left_out.csv`
with a `reason` column.

When the rep is happy with the list, do these two things in this order:

1. Save the list in Apollo (step 5 below). This is not optional: the log row
   needs a link the team can open.
2. Log it (`flows/log.md`, step `Find companies`) with the Apollo list's
   `app_url` in the `Link` column, and the left-out companies and their
   reasons in the row's page.

Never write the `Find companies` row without the link. Give the rep the same
link in the reply.

## 4. Optional: full details, 1 credit per 100 companies

The free lookup gives no industry, size or description, so it cannot tell a
real casino from a blog about casinos. When the rep wants the list checked or
filtered properly, `apollo_mixed_companies_search` returns full details for the
same filters at 1 credit per page of up to 100 companies.

Before calling it, tell the rep the exact cost ("This will use 3 credits for
about 300 companies") and wait for a yes. With the details in hand, drop the
companies that do not belong, the same way as step 2 of
`flows/prepare-list.md`, and save the industry, size and keywords into
`companies_found.csv`.

## 5. Save the list in Apollo, free, every run

Create an account list once the rep is happy with the companies. It costs no
credits. Accounts created in Apollo cannot be removed afterwards, so do it
after the rep's changes, not before: first take out the companies that do not
belong and tell the rep how many you left out and why.

1. Check `apollo_labels_index` that no account list with the same name exists.
2. Create the accounts with `apollo_accounts_bulk_create`: name and domain
   only, at most 100 per call, and `run_dedupe: true` so companies the team
   already has are reused instead of duplicated. Leave out companies with no
   domain, and collapse repeated domains before sending.
3. Collect the account ids of both the new and the already-existing accounts,
   and add them with `apollo_labels_add_entity_ids_to_label_names`
   (`modality: "accounts"`), one call at a time.
4. Read the list back with `apollo_labels_index` and report the real count and
   the list's `app_url`.

Name the list after the request, with `TEST` while the team is testing:
`Switzerland Crypto | TEST`.

## 6. Next

When the rep is happy with the companies and the row is logged, stop.
Finding the people (`flows/find-people.md`) is the next step, in its own
reply.
