"""Keyword (BM25) retrieval over every file in knowledge/, plus the tool functions."""

import csv
import json
import math
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

from pypdf import PdfReader

KNOWLEDGE = Path(__file__).resolve().parent.parent / "knowledge"
STOP = set("a an and are as at be by can do does for from how i in is it me my of on or "
           "tell that the their there this to was what when where which who with about "
           "allow allowed country countries legal law laws".split())


def words(text):
    out = []
    for w in re.findall(r"\w+", text.lower()):
        if w in STOP:
            continue
        for end in ("ing", "ed", "es", "s"):
            if w.endswith(end) and len(w) - len(end) >= 4:
                w = w[:-len(end)]
                break
        out.append(w)
    return out

def split(text, size=800):
    part = ""
    for line in text.splitlines():
        if part and len(part) + len(line) > size:
            yield part
            part = part[-150:]  # overlap keeps sentences connected
        part += " " + line.strip()
    if part.strip():
        yield part


@lru_cache(maxsize=1)
def passages():
    """Read once per run. Restart the server after adding sources."""
    found = []
    for path in sorted(KNOWLEDGE.iterdir()):
        kind = path.suffix.lower()
        if kind == ".pdf":
            for number, page in enumerate(PdfReader(path).pages, 1):
                for text in split(page.extract_text() or ""):
                    found.append((f"{path.name} p.{number}", text))
        elif kind == ".jsonl":
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    text = " ".join(m["content"] for m in row["messages"])
                    found.append((f"{path.name} {row['id']} (as of {row['as_of']})", text[:900]))
        elif kind in (".txt", ".md"):
            found += [(path.name, t) for t in split(path.read_text(encoding="utf-8"))]
    return [(source, text.strip(), Counter(words(text))) for source, text in found]


def search(query, limit=4):
    docs, terms = passages(), set(words(query))
    if not docs or not terms:
        return []
    average = sum(sum(c.values()) for _, _, c in docs) / len(docs)
    weight = {t: math.log(1 + (len(docs) - n + .5) / (n + .5))
              for t in terms for n in [sum(t in c for _, _, c in docs)]}
    ranked = []
    for source, text, count in docs:
        matched = [t for t in terms if t in count]
        if len(matched) * 2 < len(terms):  # too weak a match counts as no evidence
            continue
        length = sum(count.values())
        score = sum(weight[t] * count[t] * 2.2 / (count[t] + 1.2 * (.25 + .75 * length / average))
                    for t in matched)
        ranked.append((score, source, text))
    ranked.sort(reverse=True)
    return [{"source": s, "text": t[:850]} for _, s, t in ranked[:limit]]


def marriage_table():
    """Rows from any CSV in knowledge/ that has a 'country' column."""
    rows = []
    for path in sorted(KNOWLEDGE.glob("*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                row = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
                if row.get("country"):
                    rows.append(row)
    return rows


def answer(found, **extra):
    status = "ok" if found or extra.get("record") else "no_match"
    return {"status": status, **extra, "passages": found}


def search_knowledge(query):
    return answer(search(query))


def define_term(term):
    heading = re.compile(rf"(?<![A-Z-]){re.escape(term.upper())}(?![A-Z-])")
    found = []
    for source, text, _ in passages():  # glossary headings are written in capitals
        match = heading.search(text)
        if match:
            found.append({"source": source, "text": text[match.start():match.start() + 600]})
    if search(term, 1):
        found = found[:2] + search(f"{term} gender identity term meaning", 2)
    return answer(found[:4])


ALIASES = {"dubai": "united arab emirates", "abu dhabi": "united arab emirates",
           "uae": "united arab emirates", "usa": "united states", "us": "united states",
           "america": "united states", "uk": "united kingdom", "britain": "united kingdom",
           "england": "united kingdom", "czechia": "czech republic", "turkiye": "turkey",
           "burma": "myanmar", "drc": "democratic republic of the congo"}
AREAS = {"middle east": "western asia", "southeast asia": "south-eastern asia",
         "south east asia": "south-eastern asia", "latin america": "americas"}


def lookup_country(country, topic):
    country = ALIASES.get(country.strip().lower(), country.strip())
    name = country.lower()
    record = next((r for r in marriage_table() if r["country"].lower() == name), None)
    if record:
        record = {k: v for k, v in record.items() if k != "source_url" and v}
    needed, wanted = words(country), set(words(topic))
    clues = ("crimin", "death penalty", "illegal", "marriage", "law", "rights", "recogni")
    hits = []
    for source, text, count in passages():  # the country name decides relevance, not the topic words
        if needed and "glossary" not in source and all(w in count for w in needed):
            low = text.lower()
            score = 2 * len(wanted & set(count)) + sum(c in low for c in clues)
            start = max(0, low.find(name) - 300) if name in low else 0
            hits.append((score, source, text[start:start + 800]))
    hits.sort(reverse=True)
    found = [{"source": s, "text": t} for _, s, t in hits[:2 if record else 3]]
    return answer(found, **({"record": record} if record else {}))


def list_marriage_countries(region):
    rows = marriage_table()
    want = region.strip().lower()
    want = AREAS.get(want, want)
    if rows and "same_sex_marriage" in rows[0]:
        if want not in ("", "all", "world"):
            rows = [r for r in rows if want in (r.get("continent", "").lower(), r.get("region", "").lower())]
        if rows:
            yes = [r["country"] for r in rows if r["same_sex_marriage"].lower().startswith("yes")]
            part = [r["country"] for r in rows if r["same_sex_marriage"].lower().startswith("limited")]
            return {"status": "ok", "countries_checked": len(rows), "legal_in": yes,
                    "partial_or_unclear": part}
    return answer(search(f"same-sex marriage {region} marriage equality", 4),
                  note="No country table is loaded. These passages may not name every country.")