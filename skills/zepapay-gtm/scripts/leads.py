#!/usr/bin/env python3
"""Clean a lead list and split it into role-based segments for Smartlead.

Three commands:

  leads.py pick  <people.csv> --out <run_dir> [--max-per-company N]
      For people found in Apollo who have no email yet. Keeps the people whose
      title is in a target group, at most N per company (default 3), so that
      credits are only spent on them. Writes people_picked.csv and
      people_skipped.csv (with a reason on every row) into <run_dir>.

  leads.py prep  <input.csv> --out <run_dir>
      Reads an Apollo-style export. Tags every row with a role group and a
      send status. Writes leads_tagged.csv and companies.csv into <run_dir>.

  leads.py build <run_dir> [--exclude-companies FILE] [--overrides FILE]
                           [--include-catch-all] [--min-segment N]
                           [--max-per-company N]
      Applies the exclusions and overrides, keeps at most N people per company
      (default 3, most senior first), then writes one Smartlead-ready
      CSV per segment into <run_dir>/segments/, plus skipped.csv and
      held_catch_all.csv with a reason on every row.

Standard library only, so it runs on any machine with Python 3.8+.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

SEGMENTS = ("finance", "leadership", "tech")
STALE_DAYS = 180

# Header aliases, compared after lowercasing and stripping non-alphanumerics.
ALIASES = {
    "first_name": ["firstname"],
    "last_name": ["lastname", "lastnamemasked"],
    "title": ["title", "jobtitle"],
    "company": ["companynameforemails", "company", "companyname", "organizationname", "organization"],
    "apollo_id": ["apollopersonid", "apolloid", "personid", "id"],
    "has_email": ["hasemail"],
    "email": ["email", "primaryemail", "workemail"],
    "email_status": ["emailstatus"],
    "catch_all": ["primaryemailcatchallstatus", "catchallstatus"],
    "verified_at": ["primaryemaillastverifiedat", "lastverifiedat"],
    "seniority": ["seniority"],
    "industry": ["industry"],
    "keywords": ["keywords"],
    "employees": ["employees", "numberofemployees"],
    "website": ["website", "companywebsite"],
    "linkedin": ["personlinkedinurl", "linkedinurl", "linkedin"],
    "country": ["country"],
    "company_country": ["companycountry"],
    "email_sent": ["emailsent"],
    "replied": ["replied"],
    "bounced": ["emailbounced"],
    "last_contacted": ["lastcontacted"],
}

FINANCE = re.compile(
    r"\b(cfo|chief financial|financ\w*|finanz\w*|treasur\w*|tesorer\w*|contab\w*|"
    r"contador\w*|contralor\w*|controller|accounting|payments?|pagos|pagamentos|"
    r"billing|cobranza\w*|administra\w*|cao)\b")
FOUNDER = re.compile(
    r"\b(ceo|c e o|chief executive|founder|cofounder|co founder|fundador\w*|"
    r"cofundador\w*|owner|dueno|duena|propietari\w*|chairman|socio|socia|partner)\b"
    r"|(?<!vice )\bpresident\w*\b")
NONTARGET = re.compile(
    r"\b(marketing|mercadeo|mercadotecnia|cmo|growth|brand\w*|marca|comunicac\w*|"
    r"communicat\w*|crm|seo|content\w*|contenido\w*|affiliat\w*|afiliad\w*|social|"
    r"sales|ventas|vendas|comercial|commercial|cco|business development|"
    r"human|rrhh|rr hh|recursos|people|talent\w*|hr|legal|"
    r"juridic\w*|compliance|cumplimiento|riesgo\w*|risk|design\w*|diseno|creativ\w*|"
    r"criativ\w*|art|arte|animacion|customer|cliente\w*|atencion|support|soporte|"
    r"reclamac\w*|translator|traductor\w*|quality|calidad|security|seguridad|supply|"
    r"logistic\w*|trading|recruit\w*|reclutamiento|assistant|asistente|analyst|"
    r"analista|intern|pasante|professor|docente)\b")
TECH = re.compile(
    r"\b(cto|cio|ciso|cpo|cdo|chief technology|chief information|chief product|"
    r"chief digital|technolog\w*|tecnolog\w*|tech|engineer\w*|ingenier\w*|engenh\w*|"
    r"it|ti|software|product|producto|produto|data|datos|dados|develop\w*|"
    r"desarroll\w*|desenvolv\w*|sistemas|systems|architect\w*|arquitect\w*|"
    r"digital transformation|transformacion digital|innovation|innovacion|inovacao|"
    r"platform|plataforma)\b")
MGMT = re.compile(
    r"\b(coo|cooo|chief operating|chief operations|chief business|cbo|"
    r"managing director|general manager|gerente general|director general|"
    r"diretor geral|general director|country manager|executive director|"
    r"director ejecutivo|diretor executivo|operation\w*|operac\w*|operat\w*|"
    r"director empresarial)\b")
PARTNER = re.compile(r"\b(partnership\w*|alianzas|aliancas|parcerias|alliances?)\b")
# Seniority, used to choose who stays when a company has too many people.
TOP = re.compile(
    r"\b(chief|ceo|c e o|cfo|coo|cto|cio|cpo|cbo|cao|founder|cofounder|co founder|"
    r"fundador\w*|cofundador\w*|owner|dueno|duena|propietari\w*|chairman|"
    r"managing director|director general|gerente general|diretor geral|"
    r"general manager|country manager|socio|socia|partner)\b"
    r"|(?<!vice )\bpresident\w*\b")
HEAD = re.compile(
    r"\b(head|director\w*|diretor\w*|vp|vice president|svp|evp|jefe|jefa|gerente|"
    r"controller|contralor\w*|treasurer|tesorer\w*)\b")
PLAIN_DIRECTOR = {
    "director", "directora", "diretor", "diretora", "subdirector", "sub director",
    "director jr", "md", "gm",
}


def norm(text):
    """Lowercase, strip accents, turn punctuation into spaces."""
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", text)).strip()


def classify(title):
    """Return (role_group, reason). role_group is a segment name or 'other'."""
    t = norm(title)
    if not t:
        return "other", "no title"
    if FINANCE.search(t):
        return "finance", "finance or admin title"
    if FOUNDER.search(t):
        return "leadership", "founder, owner or CEO"
    if PARTNER.search(t) and not NONTARGET.search(t):
        return "leadership", "partnerships"
    if NONTARGET.search(t) or PARTNER.search(t):
        return "other", "function does not buy this (marketing, sales, HR, legal, design, support)"
    if TECH.search(t):
        return "tech", "technology or product title"
    if MGMT.search(t) or t in PLAIN_DIRECTOR:
        return "leadership", "general management or operations"
    return "other", "title not recognised as a buyer role"


def priority(title, role, role_reason):
    """Rank a person inside their company. Lower stays first.

    The order is the default in rules/defaults.md: finance and payments heads,
    then C-suite and founders, then heads of partnerships, heads of product
    and tech, other directors, and managers last.
    """
    t = norm(title)
    top, head = bool(TOP.search(t)), bool(HEAD.search(t))
    if role == "finance" and (top or head):
        return 0, "finance or payments head"
    if top:
        return 1, "C-suite or founder"
    if role_reason == "partnerships" and head:
        return 2, "head of partnerships"
    if role == "tech" and head:
        return 3, "head of product or tech"
    if head:
        return 4, "director"
    return 5, "manager"


def cap_per_company(people, limit):
    """Split (company, rank, item) tuples into kept and dropped, `limit` per company."""
    if limit <= 0:
        return [p[2] for p in people], []
    by_company = defaultdict(list)
    kept, dropped = [], []
    for company, rank, item in people:
        key = norm(company)
        if not key:
            kept.append(item)
        else:
            by_company[key].append((rank, item))
    for group in by_company.values():
        group.sort(key=lambda pair: pair[0])  # stable: file order breaks ties
        kept.extend(item for _, item in group[:limit])
        dropped.extend(item for _, item in group[limit:])
    return kept, dropped


def truthy(value):
    return (value or "").strip().lower() not in ("", "false", "0", "no", "none")


def clean_name(name):
    name = (name or "").strip()
    if name and (name.isupper() or name.islower()):
        name = " ".join(part.capitalize() for part in name.split())
    return name


def read_rows(path, required=("email", "title", "first_name", "company")):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        headers = reader.fieldnames or []
        rows = list(reader)
    key = {re.sub(r"[^a-z0-9]", "", h.lower()): h for h in headers}
    colmap = {}
    for field, names in ALIASES.items():
        for name in names:
            if name in key:
                colmap[field] = key[name]
                break
    missing = [f for f in required if f not in colmap]
    if missing:
        sys.exit("Cannot find these columns in the CSV: %s. Headers seen: %s"
                 % (", ".join(missing), ", ".join(headers[:25])))
    return rows, colmap


def get(row, colmap, field):
    col = colmap.get(field)
    return (row.get(col) or "").strip() if col else ""


def cmd_pick(args):
    rows, colmap = read_rows(args.input, required=("title", "first_name", "company"))
    os.makedirs(args.out, exist_ok=True)
    candidates, skipped = [], []
    seen_ids, seen_names = set(), set()
    for row in rows:
        title = get(row, colmap, "title")
        role, role_reason = classify(title)
        rank, level = priority(title, role, role_reason)
        person = {
            "apollo_id": get(row, colmap, "apollo_id"),
            "first_name": clean_name(get(row, colmap, "first_name")),
            "last_name": get(row, colmap, "last_name"),
            "title": title,
            "company": get(row, colmap, "company"),
            "segment": role,
            "level": level,
        }
        # Apollo sometimes lists one person under two ids, with slightly
        # different titles. Each id would cost a credit, so keep only one.
        same_id = person["apollo_id"] and person["apollo_id"] in seen_ids
        name_key = (norm(person["company"]), norm(person["first_name"]), norm(person["last_name"]))
        same_name = bool(name_key[2]) and name_key in seen_names
        if role == "other":
            skipped.append(dict(person, reason=role_reason))
        elif same_id or same_name:
            skipped.append(dict(person, reason="same person listed twice in Apollo"))
        elif "has_email" in colmap and not truthy(get(row, colmap, "has_email")):
            skipped.append(dict(person, reason="Apollo has no email for this person"))
        else:
            candidates.append((person["company"], rank, person))
            seen_names.add(name_key)
            if person["apollo_id"]:
                seen_ids.add(person["apollo_id"])
    kept, dropped = cap_per_company(candidates, args.max_per_company)
    for person in dropped:
        skipped.append(dict(person, reason="over the limit of %d people per company" % args.max_per_company))

    write_csv(os.path.join(args.out, "people_picked.csv"), kept)
    write_csv(os.path.join(args.out, "people_skipped.csv"), skipped)
    print(json.dumps({
        "people_in_file": len(rows),
        "picked": len(kept),
        "picked_companies": len({norm(p["company"]) for p in kept}),
        "picked_by_segment": dict(Counter(p["segment"] for p in kept)),
        "picked_by_level": dict(Counter(p["level"] for p in kept)),
        "skipped": len(skipped),
        "skip_reasons": dict(Counter(p["reason"] for p in skipped)),
        "credits_needed_to_get_emails": len(kept),
        "files": ["people_picked.csv", "people_skipped.csv"],
    }, indent=2, ensure_ascii=False))


def cmd_prep(args):
    rows, colmap = read_rows(args.input)
    os.makedirs(args.out, exist_ok=True)
    today = dt.date.today()
    seen = set()
    tagged = []
    companies = defaultdict(lambda: {"people": 0})
    stale = 0

    for row in rows:
        email = get(row, colmap, "email").lower()
        company = get(row, colmap, "company")
        role, role_reason = classify(get(row, colmap, "title"))

        status, reason = "ok", ""
        email_status = get(row, colmap, "email_status")
        if not email or "@" not in email:
            status, reason = "skip", "no email"
        elif email in seen:
            status, reason = "skip", "duplicate email"
        elif "email_status" in colmap and email_status.lower() != "verified":
            status, reason = "skip", "email not verified (%s)" % (email_status or "blank")
        elif truthy(get(row, colmap, "bounced")):
            status, reason = "skip", "bounced before"
        elif (truthy(get(row, colmap, "email_sent")) or truthy(get(row, colmap, "replied"))
              or get(row, colmap, "last_contacted")):
            status, reason = "skip", "already contacted"
        elif get(row, colmap, "catch_all").lower() == "catch-all":
            status, reason = "hold", "catch-all domain, address cannot be confirmed"
        if email:
            seen.add(email)

        verified_at = get(row, colmap, "verified_at")[:10]
        is_stale = False
        if verified_at:
            try:
                age = (today - dt.date.fromisoformat(verified_at)).days
                is_stale = age > STALE_DAYS
            except ValueError:
                pass
        if is_stale and status != "skip":
            stale += 1

        tagged.append({
            "email": email,
            "first_name": clean_name(get(row, colmap, "first_name")),
            "last_name": clean_name(get(row, colmap, "last_name")),
            "title": get(row, colmap, "title"),
            "company": company,
            "website": get(row, colmap, "website"),
            "linkedin": get(row, colmap, "linkedin"),
            "country": get(row, colmap, "country") or get(row, colmap, "company_country"),
            "industry": get(row, colmap, "industry"),
            "seniority": get(row, colmap, "seniority"),
            "email_status": email_status,
            "verified_at": verified_at,
            "role_group": role,
            "role_reason": role_reason,
            "send_status": status,
            "send_reason": reason,
        })

        c = companies[company]
        c["people"] += 1
        c.setdefault("industry", get(row, colmap, "industry"))
        c.setdefault("employees", get(row, colmap, "employees"))
        c.setdefault("country", get(row, colmap, "company_country"))
        c.setdefault("website", get(row, colmap, "website"))
        c.setdefault("keywords", get(row, colmap, "keywords")[:220])

    write_csv(os.path.join(args.out, "leads_tagged.csv"), tagged)
    write_csv(os.path.join(args.out, "companies.csv"), [
        {"company": name, "people": c["people"], "industry": c.get("industry", ""),
         "employees": c.get("employees", ""), "country": c.get("country", ""),
         "website": c.get("website", ""), "keywords": c.get("keywords", "")}
        for name, c in sorted(companies.items(), key=lambda kv: (kv[1].get("industry", ""), kv[0]))
    ])

    summary = {
        "rows": len(tagged),
        "companies": len(companies),
        "send_status": dict(Counter(r["send_status"] for r in tagged)),
        "skip_reasons": dict(Counter(r["send_reason"] for r in tagged if r["send_status"] == "skip")),
        "role_groups": dict(Counter(r["role_group"] for r in tagged)),
        "verification_older_than_%d_days" % STALE_DAYS: stale,
        "companies_with_4_or_more_people": {
            name: c["people"] for name, c in companies.items() if c["people"] >= 4},
        "files": ["leads_tagged.csv", "companies.csv"],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def load_excludes(path):
    if not path:
        return set()
    with open(path, encoding="utf-8") as fh:
        return {norm(line) for line in fh if line.strip() and not line.startswith("#")}


def load_overrides(path):
    if not path:
        return {}
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            seg = (row.get("segment") or "").strip().lower()
            if seg not in SEGMENTS + ("skip",):
                sys.exit("Override for %s has segment %r. Use one of: %s, skip."
                         % (row.get("email"), seg, ", ".join(SEGMENTS)))
            out[(row.get("email") or "").strip().lower()] = seg
    return out


def load_history(path):
    """smartlead_history.csv, written by smartlead_history.py. Optional."""
    if not os.path.exists(path):
        return {}
    with open(path, newline="", encoding="utf-8") as fh:
        return {row["email"].lower(): {k: v for k, v in row.items() if v} for row in csv.DictReader(fh)}


def cmd_build(args):
    path = os.path.join(args.run_dir, "leads_tagged.csv")
    if not os.path.exists(path):
        sys.exit("Run 'prep' first: %s not found." % path)
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    excludes = load_excludes(args.exclude_companies)
    overrides = load_overrides(args.overrides)

    history = load_history(os.path.join(args.run_dir, "smartlead_history.csv"))

    segments = defaultdict(list)
    skipped, held = [], []
    for r in rows:
        seg = overrides.get(r["email"], r["role_group"])
        past = history.get(r["email"])
        if r["send_status"] == "skip":
            skipped.append(dict(r, reason=r["send_reason"]))
        elif past and past.get("bounced"):
            skipped.append(dict(r, reason="bounced in an earlier Smartlead campaign"))
        elif past and past.get("unsubscribed"):
            skipped.append(dict(r, reason="unsubscribed in Smartlead"))
        elif past and past.get("replied"):
            skipped.append(dict(r, reason="already replied to an earlier campaign (%s)" % past.get("campaigns", "")))
        elif norm(r["company"]) in excludes:
            skipped.append(dict(r, reason="company is outside the target for this list"))
        elif seg in ("other", "skip"):
            why = "skipped by reviewer" if r["email"] in overrides else r["role_reason"]
            skipped.append(dict(r, reason=why))
        elif r["send_status"] == "hold" and not args.include_catch_all:
            held.append(dict(r, segment=seg, reason=r["send_reason"]))
        else:
            segments[seg].append(r)

    # At most N people per company, most senior first.
    ranked = [(r["company"], priority(r["title"], seg, r["role_reason"])[0], (seg, r))
              for seg in SEGMENTS for r in segments.get(seg, [])]
    kept, dropped = cap_per_company(ranked, args.max_per_company)
    segments = defaultdict(list)
    for seg, r in kept:
        segments[seg].append(r)
    for seg, r in dropped:
        skipped.append(dict(r, reason="over the limit of %d people per company" % args.max_per_company))
    contacted_before = sum(1 for m in segments.values() for r in m if r["email"] in history)

    seg_dir = os.path.join(args.run_dir, "segments")
    os.makedirs(seg_dir, exist_ok=True)
    for name in SEGMENTS:
        target = os.path.join(seg_dir, name + ".csv")
        if os.path.exists(target):
            os.remove(target)
    for name, members in segments.items():
        write_csv(os.path.join(seg_dir, name + ".csv"), [{
            "email": r["email"],
            "first_name": r["first_name"],
            "last_name": r["last_name"],
            "company_name": r["company"],
            "website": r["website"],
            "linkedin_profile": r["linkedin"],
            "location": r["country"],
            "job_title": r["title"],
            "segment": name,
            "email_status": r["email_status"],
        } for r in members])
    write_csv(os.path.join(args.run_dir, "skipped.csv"), skipped)
    write_csv(os.path.join(args.run_dir, "held_catch_all.csv"), held)

    small = [n for n, m in segments.items() if len(m) < args.min_segment]
    summary = {
        "segments": {n: len(segments[n]) for n in SEGMENTS if segments.get(n)},
        "ready_to_send": sum(len(m) for m in segments.values()),
        "smartlead_history_used": bool(history),
        "ready_leads_emailed_before_in_smartlead": contacted_before,
        "held_catch_all": len(held),
        "skipped": len(skipped),
        "skip_reasons": dict(Counter(r["reason"] for r in skipped)),
        "segments_below_minimum": small,
        "files": ["segments/<segment>.csv", "skipped.csv", "held_catch_all.csv"],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if small:
        print("\nNote: %s has fewer than %d leads. Merge it into another segment with an "
              "overrides file rather than running a tiny campaign." % (", ".join(small), args.min_segment))


def write_csv(path, rows):
    fields = list(rows[0].keys()) if rows else ["email"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    k = sub.add_parser("pick")
    k.add_argument("input")
    k.add_argument("--out", required=True)
    k.add_argument("--max-per-company", type=int, default=3)
    k.set_defaults(func=cmd_pick)
    p = sub.add_parser("prep")
    p.add_argument("input")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_prep)
    b = sub.add_parser("build")
    b.add_argument("run_dir")
    b.add_argument("--exclude-companies")
    b.add_argument("--overrides")
    b.add_argument("--include-catch-all", action="store_true")
    b.add_argument("--min-segment", type=int, default=20)
    b.add_argument("--max-per-company", type=int, default=3)
    b.set_defaults(func=cmd_build)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
