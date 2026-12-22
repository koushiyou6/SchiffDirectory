#!/usr/bin/env python3
"""Refresh data/concerts.json from the ECM Records artist page.

ECM lists András Schiff's forthcoming concerts in a plain table:

    <tr class="concert">
      <td class="year">2026</td>
      <td class="date">December 23</td>
      <td class="artist"><span><span>András Schiff</span></span></td>
      <td class="venue">Pierre Boulez Saal</td>
      <td class="city-country">Berlin, Germany</td>
      <td class="ticket-shop"><a href="https://…" …>Event</a></td>
    </tr>

Standard library only, so it runs anywhere.  If the page cannot be fetched or
no rows are found, the existing data file is left untouched and the script
exits with status 1, so the GitHub Action turns red instead of publishing an
empty list.
"""
import datetime as dt
import html
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SOURCE = "https://ecmrecords.com/artists/andras-schiff/"
OUT = Path(__file__).resolve().parent.parent / "data" / "concerts.json"
MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], 1)}


class ConcertTable(HTMLParser):
    """Collects the text of each <td class="…"> inside <tr class="concert">."""

    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell, self.buf = [], None, None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if tag == "tr" and "concert" in cls and "concert-title" not in cls:
            self.row = {}
        elif tag == "td" and self.row is not None:
            self.cell = cls[0] if cls else None
            self.buf = []
        elif tag == "a" and self.row is not None and self.cell == "ticket-shop":
            self.row["url"] = a.get("href", "")

    def handle_data(self, data):
        if self.cell:
            self.buf.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.row is not None and self.cell:
            self.row[self.cell] = html.unescape(re.sub(r"\s+", " ", "".join(self.buf))).strip()
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.row.get("year") and self.row.get("date"):
                self.rows.append(self.row)
            self.row = None


def iso_date(year: str, date: str):
    m = re.match(r"([A-Za-z]+)\s+(\d{1,2})", date)
    if not m or m.group(1).lower() not in MONTHS:
        return None
    try:
        return dt.date(int(year), MONTHS[m.group(1).lower()], int(m.group(2))).isoformat()
    except ValueError:
        return None


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "schiff-fan-directory/1.0 (+github pages)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def parse(page: str):
    p = ConcertTable()
    p.feed(page)
    out = []
    for r in p.rows:
        d = iso_date(r["year"], r["date"])
        if not d:
            continue
        place = r.get("city-country", "")
        city, _, country = place.rpartition(", ")
        if not city:
            city, country = place, ""
        out.append({
            "date": d,
            "venue": r.get("venue", ""),
            "city": city,
            "country": country,
            "url": r.get("url", ""),
            "artist": r.get("artist", ""),
        })
    return out


def main() -> int:
    try:
        page = fetch(SOURCE)
    except Exception as e:  # network or HTTP error
        print(f"fetch failed: {e}", file=sys.stderr)
        return 1
    concerts = parse(page)
    if not concerts:
        print("no concert rows found; ECM may have changed its markup", file=sys.stderr)
        return 1
    today = dt.date.today().isoformat()
    concerts = [c for c in concerts if c["date"] >= today]
    concerts.sort(key=lambda c: c["date"])
    data = {
        "updated": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "source": SOURCE,
        "concerts": concerts,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(concerts)} concerts to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
