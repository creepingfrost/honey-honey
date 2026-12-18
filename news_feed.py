#!/usr/bin/env python3
"""Read-only cyber news collector for allowlisted public RSS sources."""
from __future__ import annotations

import argparse
import datetime as dt
import email.utils
import html
import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
STORE = ROOT / "data" / "intel" / "cyber-news.json"
MAX_BYTES = 4 * 1024 * 1024
MAX_ITEMS = 100
SOURCES = {
    "CISA Advisories": "https://www.cisa.gov/cybersecurity-advisories/all.xml",
}


class NewsError(RuntimeError):
    pass


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        cleaned = " ".join(data.split())
        if cleaned:
            self.parts.append(cleaned)


def plain_text(value: str, limit: int = 5000) -> str:
    parser = TextExtractor()
    try:
        parser.feed(html.unescape(value))
        parser.close()
    except Exception:
        return re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", value))[:limit]
    return " ".join(parser.parts)[:limit]


def parse_date(value: str) -> str | None:
    if not value:
        return None
    try:
        parsed = email.utils.parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc).isoformat()
    except (TypeError, ValueError, OverflowError):
        return None


def safe_source_link(value: str) -> str | None:
    parsed = urlparse(value.strip())
    if parsed.scheme != "https" or parsed.hostname not in {"www.cisa.gov", "cisa.gov"}:
        return None
    if parsed.username or parsed.password:
        return None
    return value.strip()


def fetch_feed(name: str, url: str) -> list[dict[str, Any]]:
    request = urllib.request.Request(
        url, headers={"User-Agent": "HoneyHoney-CyberNews/1.0", "Accept": "application/rss+xml, application/xml"}
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read(MAX_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise NewsError(f"Nelze načíst zdroj {name}: {exc}") from exc
    if len(raw) > MAX_BYTES:
        raise NewsError(f"RSS zdroj {name} překročil limit velikosti.")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise NewsError(f"RSS zdroj {name} obsahuje neplatné XML.") from exc
    items: list[dict[str, Any]] = []
    for item in root.findall(".//item")[:MAX_ITEMS]:
        title = plain_text(item.findtext("title", "") or "", 400)
        link = safe_source_link(item.findtext("link", "") or "")
        if not title or not link:
            continue
        description = plain_text(item.findtext("description", "") or "")
        guid = plain_text(item.findtext("guid", "") or link, 500)
        items.append({
            "id": guid,
            "title": title,
            "summary": description,
            "url": link,
            "published_at": parse_date(item.findtext("pubDate", "") or ""),
            "source": name,
            "source_url": url,
            "verification": "source_published",
            "verification_note": "Publikováno oficiálním zdrojem; nejde automaticky o potvrzení incidentu.",
            "incident_type": "unknown",
            "severity": "unknown",
            "location": None,
            "coordinates": None,
            "cves": sorted(set(re.findall(r"CVE-\\d{4}-\\d{4,}", title + " " + description, re.I))),
            "collected_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        })
    return items


def load_existing() -> dict[str, Any]:
    if not STORE.exists():
        return {"schema_version": 1, "items": []}
    try:
        payload = json.loads(STORE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise NewsError(f"Lokální news databáze je nečitelná: {exc}") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
        raise NewsError("Lokální news databáze má neplatné schéma.")
    return payload


def save_atomic(payload: dict[str, Any]) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".news-", suffix=".tmp", dir=STORE.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, STORE)
    except Exception:
        try:
            os.unlink(temp)
        except OSError:
            pass
        raise


def sync() -> dict[str, Any]:
    collected: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for name, url in SOURCES.items():
        try:
            for item in fetch_feed(name, url):
                collected[item["id"]] = item
        except NewsError as exc:
            errors.append(str(exc))
    if not collected and errors:
        raise NewsError("; ".join(errors))
    old = load_existing()
    previous = {str(item.get("id")): item for item in old["items"] if isinstance(item, dict)}
    # Preserve human-reviewed classification and editorial notes on refresh.
    for key, item in collected.items():
        prior = previous.get(key, {})
        for field in ("verification", "verification_note", "incident_type", "severity", "location", "editorial_notes"):
            if field in prior and prior[field] not in (None, "", "unknown"):
                item[field] = prior[field]
    output = {
        "schema_version": 1,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "sources": [{"name": n, "url": u} for n, u in SOURCES.items()],
        "errors": errors,
        "item_count": len(collected),
        "items": sorted(collected.values(), key=lambda row: row.get("published_at") or "", reverse=True),
    }
    save_atomic(output)
    return output


def search(query: str, limit: int = 50) -> list[dict[str, Any]]:
    terms = [term for term in query.casefold().split() if term]
    items = load_existing()["items"]
    matches = []
    for item in items:
        text = " ".join(str(item.get(k, "")) for k in ("title", "summary", "source", "id")).casefold()
        if all(term in text for term in terms):
            matches.append(item)
        if len(matches) >= max(1, min(limit, 200)):
            break
    return matches


def main() -> int:
    parser = argparse.ArgumentParser(description="Honey Honey — Cyber News RSS")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("sync", help="Načte allowlist oficiálních RSS zdrojů")
    find = sub.add_parser("search", help="Vyhledá lokální zprávy")
    find.add_argument("query", nargs="?", default="")
    find.add_argument("--limit", type=int, default=50)
    sub.add_parser("status", help="Stav lokální databáze zpráv")
    args = parser.parse_args()
    try:
        if args.command == "sync":
            data = sync()
            print(json.dumps({"items": data["item_count"], "generated_at": data["generated_at"], "errors": data["errors"]}, ensure_ascii=False, indent=2))
        elif args.command == "search":
            print(json.dumps(search(args.query, args.limit), ensure_ascii=False, indent=2))
        else:
            data = load_existing()
            print(json.dumps({"exists": STORE.exists(), "items": len(data["items"]), "generated_at": data.get("generated_at")}, ensure_ascii=False, indent=2))
        return 0
    except (NewsError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
