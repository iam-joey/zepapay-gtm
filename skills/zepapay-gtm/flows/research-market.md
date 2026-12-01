# Research a market

Use this when the rep is still deciding where to aim: which region, who the
competitors are, and which companies already buy this kind of service. It
comes before finding companies. Everything here is free: web search plus
Apollo's free searches. Spend no Apollo credits in this flow.

If the rep starts from a brand and does not yet know what kind of company
buys from it, run `flows/understand-brand.md` first. This flow is for
choosing the region and finding competitors' customers once the kind of
company is known.

## 1. Compare regions with numbers

When the rep asks "should we do Switzerland or somewhere else", do not answer
from general knowledge. Count.

Run `apollo_mixed_people_api_search` once per country with `per_page: 1` and
read `total_entries` from the reply. Keep every filter the same and change only
`organization_locations`:

- `q_organization_keyword_tags`: the kind of company (for crypto businesses:
  cryptocurrency, blockchain, web3, crypto, digital assets, defi)
- `person_titles`: the buyer titles from `flows/find-people.md`
- `include_similar_titles`: false
- `organization_num_employees_ranges`: 11 and up

Include the rep's region and five to ten alternatives. Show a table sorted by
size. The count is senior people at matching companies, so it is a fair
measure of how many prospects each region holds.

Size is not the whole answer. Add one line per leading region on how much the
pain applies there, for example how hostile local banks are to crypto money.
Then recommend one region and say why.

## 2. Find the competitors

Search the web for companies selling the same thing to businesses, for each
product the rep named. For every competitor record: what it sells, where it is
based, and the source. Prefer the competitor's own site and news coverage over
comparison blogs, which are mostly written by other vendors.

Include local competitors in the rep's region, not only the global names.

## 3. Find who the competitors work with

A company that already buys from a competitor has the need and the budget. For
each competitor, search for its named customers and partners: its partner page,
press releases ("X card, powered by Y"), and news.

List each pairing with its source, and mark it confirmed (the competitor or the
customer said so) or unconfirmed (a third party said so). Do not pad the list
from memory; a wrong pairing embarrasses the rep in the first email.

Watch for a competitor that shut down or dropped a region. Its customers need
a replacement now, which is the strongest reason to write to them.

## 4. Save and hand over

Save to `gtm-runs/<list>/market_research.md`: the region table, the
competitors, and the customer pairings with sources.

Tell the rep the recommendation in a few lines, then offer the two ways
forward:

- **The customers of competitors** as a named target list. Look each one up
  with `apollo_organizations_lookup` (by name or domain) to get its Apollo id.
- **All companies of that kind in the chosen region**, through
  `flows/find-companies.md`.

Either list then goes to `flows/find-people.md`.

Log it (`flows/log.md`, step `Research`): the region chosen and why, in one or
two sentences.
