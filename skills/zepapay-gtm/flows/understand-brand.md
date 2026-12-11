# Understand the brand

Use this when the rep starts from a brand and not from a target: "run Sepa
Mint", "here is our site, who should we go after", or just a website. It
comes before step 1. It turns the website into a short brand profile and 3 to
5 buyer types, and the rep picks one. The pick becomes the search for step 1.

Everything here is free: web research plus Apollo's free counts. Spend no
Apollo credits in this flow.

When the rep already says who to target ("forex brokers in Cyprus"), skip
this and go to step 1 (`flows/find-companies.md`). Skip it too when the
folder has an ICP profile for the brand (`icp-profiles/<brand>/profile.json`,
`SKILL.md` "Before anything", item 4): the profile is the target. Say which
profile and version, and go to step 1.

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
   mostly written by other vendors. On each site read the home page, the
   "who it is for", solutions or customers pages, the features and the
   pricing, and write down three things:
   - **Who they target:** the kinds of company, the sizes and the named
     customers the site shows.
   - **How they sell:** how they charge, and how a customer starts (free
     trial, self-serve, demo call, managed service).
   - **What they offer that the brand's own site does not show.** This
     means "not shown on our site", not "we do not have it". The rep
     corrects it.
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
Competitors          Per competitor: what they sell, who they target, how they
                     sell, what they offer that our site does not show.
What customers say   Praise and complaints, from reviews.
Limits               Regions or kinds of company it cannot serve.
Not found            What you looked for and did not find.
Sources              Every page used, as a link.
```

The profile is a file, not a reply. In the chat the rep gets one line on
what the brand sells. Do not show reviews, the brand's pricing, proof,
sources or "Not found" unless the rep asks for them; then show them in the
chat. The rep came to learn who to target and what the competitors
are doing, and sees both as the two tables in section 4.

The rep knows the brand better than its website does. When they correct
something, change the file and mark those lines "from the rep".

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
| Size | Company size in people, from the profile's "Who it serves today", in Apollo's ranges ("1,10", "11,50", "51,200"). Leave it open only when the profile shows nothing. |
| Who to email | The card's "Email" line when the brand has one, kept inside Category 1 of `rules/defaults.md` section 1. |
| Their pain | One problem from the profile, in a few words, as the buyer would say it. Not a feature of the brand. |
| Evidence | The source that shows this kind of company has the problem: a named customer, a review, a competitor's customer list. No evidence, no buyer type. |
| How many there are | A free Apollo count: `apollo_mixed_people_api_search` with `per_page: 1`, the kind of company as `q_organization_keyword_tags`, the region as `organization_locations`, the size as `organization_num_employees_ranges`, the titles as `person_titles`, and read `total_entries`. |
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

**Use the competitors' targets.** A kind of company that a competitor's own
site shows it sells to, and that the brand can serve, is a buyer type too.
Its evidence is that competitor's page. Rank it at level 2 unless the brand
already serves it, and mark it "from a competitor" in the table.

Add every buyer type to the end of the profile file under "Buyer types
proposed", with its evidence and one line on why it is ranked where it is.
That detail lives in the file, not in the chat.

### What the rep sees

The reply answers two questions: who to target, and what the competitors
are doing. Keep it to this shape and add nothing else.

```
Before step 1: Understand the brand.

**<Brand> ICP options: pick one**

Sells: <one sentence>.

| # | Target | Size | Region | Email these people | Their pain | People |
|---|---|---|---|---|---|---|
| 1 | B2B SaaS startups | 1 to 50 | UK | Founder, CEO | Founder sells alone, no sales team | 24,564 |
| 2 | Marketing agencies | 1 to 50 | UK | Owner, MD | Need a steady flow of client leads | 2,092 |
| 3 | B2B consultancies | 1 to 50 | UK | Founder, MD | Their outreach got no replies | 73,444 |

- **Weaker options:** <kind of company> (<region>, <count>), <the next one>.
- **Don't target:** <from the profile's "Limits">.

**<Brand>: competitors**

| Competitor | Who they target | How they sell | They offer, our site doesn't show |
|---|---|---|---|
| Instantly | Freelancers, startups, agencies | Monthly plans from $47; own mailboxes | Own-domain sending, built-in CRM |
| B2B Rocket | Startups, mid-market, agencies | Monthly plans from $59, demo calls | LinkedIn and other channels |
| AiSDR | B2B teams contacting 1,000+ a month | $1.50 per person, or fully managed | Done-for-you campaigns |

- **Targets they chase that we don't:** <kinds of company>.
- **Features to consider:** <the last column, in one line>.

**What happens next**
1. You pick one ICP: reply 1, 2 or 3.
2. I find the companies.
3. I find the people.

Say "show research" to see the full research here.
```

- The heading says "ICP options: pick one". Reps call a buyer type an ICP,
  and the heading must tell them these rows are the ICPs and that they run
  one at a time. One row is one ICP.
- The table holds the three strongest buyer types, best first. A fourth and
  a fifth go in "Weaker options", in one line, never in the table.
- Every cell is a few words. Draw both tables as visuals where the app can,
  otherwise as markdown tables.
- "People" is the free Apollo count.
- The competitor table has three to five rows, one per competitor, a few
  words per cell, each from that competitor's own site. Leave a cell as
  "not stated" when the site does not say; never fill it from memory.
- "They offer, our site doesn't show" is what was not found on the brand's
  site. Say so in one line the first time, so the rep corrects what the
  brand does have: "Tell me if we already have any of these."
- No reviews, proof, sources or the brand's own pricing. No line on why
  each target is ranked where it is. All of that is in the file. When the
  rep asks "why" or "show research", read the file and show it in the chat.
  Never send the rep to the file.
- Add one extra line only when it changes what the rep can do:
  - the brand has no card in the email skill: "Emails cannot be written for
    <Brand> until it has a card in the email skill."
  - the team has run a target before: "Target 2 was run on <date>."
  - a count is loose because its keyword is broad.

## 5. The rep picks one

Stop and let the rep choose. The three replies are the three targets in the
table: the rep answers "1", "2" or "3". Do not add a second list of replies
under "What happens next".

The rep can also ask to change one (region, size or titles), take a weaker
option, or describe a buyer type of their own. Never pick for them.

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

If the `icp-builder` skill is installed, add one line to the reply: "Running
<Brand> again? Say 'build an ICP for <Brand>' to save this as a reusable
profile." It reuses this brand profile and the pick, so nothing is
researched twice. If it is not installed, leave the line out.

Then stop. Finding the companies (`flows/find-companies.md`) is step 1, in
its own reply. It starts from `buyer_type.md` and still shows the rep the
filters before it searches.
