---
tags: [zepapay-gtm]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

run rampmatch's icp. here is the profile from icp-profiles/rampmatch/profile.json (trimmed):

```json
{
  "meta": {
    "profile_id": "rampmatch",
    "version": 3,
    "status": "approved",
    "engine_defaults_version": 14,
    "engine_overrides": [
      {
        "section": "PEOPLE",
        "rule": "defaults.md section 1, category 1",
        "default": "C-suite, finance, payments, partnerships, product heads and managers",
        "profile": "Partnerships, BD, sales, growth, marketing (replaces the categories)",
        "engine_note": "Titles leads.py does not recognise are moved by hand (the zepapay-gtm plugin's find-people.md, section 3)"
      },
      {
        "section": "PEOPLE",
        "rule": "defaults.md section 1, never contacted",
        "default": "marketing, sales, business development, affiliates, HR, legal, compliance, design, support, junior (analyst, assistant, intern)",
        "profile": "HR, legal, compliance, design, support, junior roles (analyst, assistant, intern)"
      },
      {
        "section": "PEOPLE",
        "rule": "defaults.md section 2, order",
        "default": "finance and payments heads first",
        "profile": "Partnerships, BD, sales, growth, marketing, in that order"
      }
    ]
  },
  "brand": {
    "name": "RampMatch",
    "website": "https://rampmatch.com/"
  },
  "apollo": {
    "company_search": {
      "q_organization_keyword_tags": [
        "payment processing",
        "payment facilitator",
        "payment service provider",
        "payment aggregator",
        "merchant services",
        "crypto payment processing"
      ],
      "q_not_organization_keyword_tags": [
        "payment directory",
        "psp comparison",
        "payment provider reviews",
        "comparison website",
        "payments consultancy",
        "payment consultant",
        "merchant account broker",
        "commercial bank",
        "retail bank",
        "banking group",
        "card network",
        "card scheme"
      ],
      "organization_num_employees_ranges": [
        "10,49",
        "50,200",
        "201,500",
        "501,1000"
      ],
      "organization_locations": [],
      "organization_not_locations": [
        "Cuba",
        "Iran",
        "North Korea",
        "Crimea",
        "Donetsk",
        "Luhansk",
        "Russia",
        "Belarus",
        "Canada"
      ]
    },
    "people_search": {
      "person_titles": [
        "Head of Partnerships",
        "VP Partnerships",
        "Director of Partnerships",
        "Partnerships Director",
        "Head of Business Development",
        "VP Business Development",
        "Director of Business Development",
        "Head of Sales",
        "VP Sales",
        "Director of Sales",
        "Sales Director",
        "Chief Revenue Officer",
        "Head of Growth",
        "VP Growth",
        "Director of Growth",
        "Head of Marketing",
        "VP Marketing",
        "Director of Marketing",
        "Marketing Director",
        "Chief Marketing Officer",
        "Partnerships Manager",
        "Business Development Manager",
        "Marketing Manager",
        "Founder",
        "Co-Founder",
        "CEO"
      ],
      "person_not_titles": [
        "HR",
        "Human Resources",
        "Recruiter",
        "Talent Acquisition",
        "Legal",
        "General Counsel",
        "Compliance",
        "Designer",
        "Customer Support",
        "Support",
        "Intern",
        "Assistant",
        "Analyst"
      ],
      "include_similar_titles": false,
      "person_seniorities": [
        "founder",
        "owner",
        "c_suite",
        "vp",
        "head",
        "director",
        "manager"
      ],
      "person_not_locations": [
        "Cuba",
        "Iran",
        "North Korea",
        "Crimea",
        "Donetsk",
        "Luhansk",
        "Russia",
        "Belarus",
        "Syria",
        "Zaporizhzhia",
        "Kherson",
        "Myanmar",
        "Angola",
        "Bolivia",
        "Bosnia and Herzegovina",
        "Cameroon",
        "Haiti",
        "Iraq",
        "Kenya",
        "Kuwait",
        "Laos",
        "Lebanon",
        "Nepal",
        "Papua New Guinea",
        "South Sudan",
        "Venezuela",
        "Vietnam",
        "British Virgin Islands",
        "Yemen",
        "Canada"
      ],
      "contact_email_status": [
        "verified"
      ],
      "not_organization_websites_list": [
        "rampmatch.com"
      ],
      "organization_num_employees_ranges": [
        "10,49",
        "50,200",
        "201,500",
        "501,1000"
      ],
      "organization_ids": "$from_step_1"
    }
  },
  "people": {
    "max_per_company": 3,
    "priority_order": [
      "Head, VP or Director of Partnerships",
      "Head, VP or Director of Business Development",
      "Head, VP or Director of Sales, or CRO",
      "Head, VP or Director of Growth",
      "Head, VP or Director of Marketing, or CMO",
      "Managers in those areas: partnerships, BD, then marketing"
    ],
    "fallback": {
      "when": "no_priority_match",
      "when_company_employees_below": 50,
      "take": [
        "Founder",
        "Co-Founder",
        "CEO"
      ],
      "up_to": 1
    }
  }
}
```
