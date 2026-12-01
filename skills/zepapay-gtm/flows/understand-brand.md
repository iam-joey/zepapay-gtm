# Understand the brand

Use this when the rep starts from a brand and not from a target: "run Sepa
Mint", "here is our site, who should we go after", or just a website. It
comes before step 1. It turns the website into a short brand profile and 3 to
5 buyer types, and the rep picks one. The pick becomes the search for step 1.

Everything here is free: web research plus Apollo's free counts. Spend no
Apollo credits in this flow.

When the rep already says who to target ("forex brokers in Cyprus"), skip
this and go to step 1 (`flows/find-companies.md`).

The first line of the reply is "Before step 1: Understand the brand."

## 1. Work out which brand it is

The rep gives a website or a brand name. If they gave only a name, ask for
the website: the brand cards do not hold it, and a guessed address may be
someone else's site. Then look the brand up in the email skill's brand list
(`highrisk-cold-email`, `references/brands.md`).

| The brand is... | What to do |
|---|---|
| One of the team's brands with a card | Use its card as the base: what it sells, best fit, who to email, what it may say. Where the card and the website disagree, the card wins, and you tell the rep about the difference. |
| Listed under "Brands not sold by cold email" | Stop. Say what its status is and that the sales lead decides. Do not research a campaign for it. |
| Not in the list at all | Research it. Tell the rep now, before the work, that step 6 cannot write emails for a brand that has no card in the email skill. The skill's owner adds the card. |

If a profile for this brand already exists (`gtm-runs/_brands/<brand>.md`)
and is less than 30 days old, use it and say so. Offer to research again.

## 2. Research, free

Read these, in this order, and write down the source of every fact as you go:

1. **The brand's own site.** Home, product pages, pricing, industries or "who
   it is for", customers and case studies, about, FAQ, docs.
2. **Competitors.** Three to five companies that sell the same thing to the
   same customers. Use their own sites, not comparison blogs, which are
   mostly written by other vendors.
3. **Reviews.** Trustpilot, G2, Capterra, Reddit and similar, for the brand
   and its closest competitors. What customers praise and what they complain
   about. This is where the buyer's real problems show up.
4. **Pricing.** How the brand and its competitors charge, as published.

Three rules for the research:

- A fact with no source is not written down. Put it under "Not found".
- Do not fill a gap from general knowledge of how payment companies work.
- If the site cannot be read (blocked, empty, behind a login), say so and ask
  the rep for a one-pager or to paste the main pages. Do not guess from the
  domain name.

If this session has no tool to search the web or open a page, stop and tell
the rep. The profile cannot be built from memory.

## 3. Write the brand profile

Save it to `gtm-runs/_brands/<brand>.md`. In Claude chat, give the rep the
file to add to their Claude Project, the same way as `my-rules.md`.

```
# <Brand>: brand profile
Researched <date> | Site <url> | Card in the email skill: yes / no

What it sells        One or two sentences.
Who it serves today  Kinds of company and regions. Named customers only if public.
Problems it solves   3 to 5, each with its source.
Proof                Licences, partners, numbers the site itself states.
Pricing              How it charges, as published. Never used in an email.
Competitors          Name, what they sell, where they are based.
What customers say   Praise and complaints, from reviews.
Limits               Regions or kinds of company it cannot serve.
Not found            What you looked for and did not find.
Sources              Every page used, as a link.
```

Show the rep the profile in five or six bullets and ask what is wrong or
missing. The rep knows the brand better than its website does. Correct the
file with what they say, and mark those lines "from the rep".

The profile is background for choosing who to target. It does not change what
an email may say: that stays with the brand's card and the claims rules
(`rules/defaults.md` section 6b). Pricing, rates and timings found on a site
never go into an email.

## 4. Propose 3 to 5 buyer types

A buyer type is one kind of company, in one region, with the people to email
there. For each one, work out:

| Field | Where it comes from |
|---|---|
| Kind of company | The profile, in the words that industry uses for itself. These become the Apollo keywords. |
| Region | The profile's "Who it serves today" and "Limits". |
| Who to email | The card's "Email" line when the brand has one, kept inside Category 1 of `rules/defaults.md` section 1. |
| Why they would buy | One problem from the profile, in one sentence. |
| Evidence | The source that shows this kind of company has the problem: a named customer, a review, a competitor's customer list. No evidence, no buyer type. |
| How many there are | A free Apollo count: `apollo_mixed_people_api_search` with `per_page: 1`, the kind of company as `q_organization_keyword_tags`, the region as `organization_locations`, the titles as `person_titles`, and read `total_entries`. |
| Worked before | Whether the team log has a run on this kind of company and region for this brand (`flows/log.md`, "Reading the log"). |

Stay inside the brand's limits. For one of the team's brands, check each
buyer type against the router in `references/brands.md`: if the router gives
that kind of company to another brand, do not propose it for this one. One
company hears from one brand.

**Rank them by how close they are to the companies the brand already serves.**

1. Same kind of company and region as today's customers, or the card's "Best
   fit".
2. The same problem in a neighbouring kind of company or region.
3. A stretch: the problem is likely but not shown.

Inside one level, the bigger count comes first, and a buyer type the team
has not worked comes before one it has. Do not rank by size alone: a large
market that barely has the problem is a worse list than a small one that has
it badly.

Show them as a table, a visual where the app can draw one: rank, kind of
company, region, who to email, why they would buy, how many, worked before.
Under the table, one line per buyer type on why it is ranked where it is.

## 5. The rep picks one

Stop and let the rep choose. The three replies:

1. Go with the first one
2. Go with another (say which number)
3. Change one (region, size or titles)

The rep can also describe a buyer type of their own. Never pick for them.

One buyer type per run. A second one is a second run, with its own list name
and its own rows in the log.

## 6. Hand over to step 1

1. Suggest a list name from the pick, for example `Sepa Mint EU iGaming`, and
   use the rep's own if they give one.
2. Save the pick to `gtm-runs/<list>/buyer_type.md`: the brand, the buyer
   type's fields from section 4, and the Apollo filters they translate to
   (keywords, locations, size, titles).

Add a `Research` row to the team log (`flows/log.md`): the brand, the buyer
types proposed and the one the rep picked, in one or two sentences. The row's
Link is the brand's website.

Then stop. Finding the companies (`flows/find-companies.md`) is step 1, in
its own reply. It starts from `buyer_type.md` and still shows the rep the
filters before it searches.
