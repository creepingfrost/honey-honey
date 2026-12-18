#!/usr/bin/env python3
"""Defensive vulnerability intelligence ingestion (CISA KEV + FIRST EPSS).

Only retrieves structured metadata from fixed official HTTPS endpoints.
Never downloads or executes exploit code, PoCs, attachments, or arbitrary URLs.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
STORE = ROOT / "data" / "intel" / "vulnerabilities.json"
KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
EPSS_URL = "https://api.first.org/data/v1/epss"
MAX_RESPONSE = 12 * 1024 * 1024
MAX_CVES = 5000
BATCH_SIZE = 100
CVE_RE = re.compile(r"^CVE-\d{4}-\d{4,}$", re.I)


class FeedError(RuntimeError):
    """Raised when an upstream feed is invalid or unavailable."""


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def fetch_json(url: str, *, timeout: int = 20) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "HoneyHoney-Defensive-Intel/1.0", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            if response.status != 200:
                raise FeedError(f"Feed returned HTTP {response.status}")
            raw = response.read(MAX_RESPONSE + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise FeedError(f"Nelze načíst důvěryhodný feed: {exc}") from exc
    if len(raw) > MAX_RESPONSE:
        raise FeedError("Feed překročil maximální povolenou velikost.")
    try:
        payload = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FeedError("Feed neobsahuje validní JSON.") from exc
    if not isinstance(payload, dict):
        raise FeedError("Neočekávaný formát feedu.")
    return payload


def fetch_epss(cves: list[str]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for start in range(0, len(cves), BATCH_SIZE):
        batch = cves[start:start + BATCH_SIZE]
        if not batch:
            continue
        url = EPSS_URL + "?" + urllib.parse.urlencode({"cve": ",".join(batch)})
        payload = fetch_json(url)
        rows = payload.get("data", [])
        if not isinstance(rows, list):
            raise FeedError("EPSS odpověď nemá očekávané pole data.")
        for row in rows:
            if not isinstance(row, dict):
                continue
            cve = str(row.get("cve", "")).upper()
            if cve not in batch or not CVE_RE.fullmatch(cve):
                continue
            try:
                score = float(row["epss"])
                percentile = float(row["percentile"])
            except (KeyError, TypeError, ValueError):
                continue
            if 0 <= score <= 1 and 0 <= percentile <= 1:
                result[cve] = {
                    "score": score,
                    "percentile": percentile,
                    "date": str(row.get("date", "")),
                }
    return result


def load_existing() -> dict[str, Any]:
    if not STORE.exists():
        return {"schema_version": 1, "records": []}
    try:
        payload = json.loads(STORE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise FeedError(f"Lokální databáze je nečitelná: {exc}") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
        raise FeedError("Lokální databáze má neplatné schéma; původní soubor zůstává zachován.")
    return payload


def atomic_write(payload: dict[str, Any]) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".intel-", suffix=".tmp", dir=STORE.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, STORE)
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


def sync() -> dict[str, Any]:
    kev = fetch_json(KEV_URL)
    vulnerabilities = kev.get("vulnerabilities")
    if not isinstance(vulnerabilities, list):
        raise FeedError("CISA KEV neobsahuje seznam vulnerabilities.")
    normalized: dict[str, dict[str, Any]] = {}
    for item in vulnerabilities[:MAX_CVES]:
        if not isinstance(item, dict):
            continue
        cve = str(item.get("cveID", "")).upper()
        if not CVE_RE.fullmatch(cve):
            continue
        normalized[cve] = {
            "id": cve,
            "title": str(item.get("vulnerabilityName", ""))[:300],
            "summary": str(item.get("shortDescription", ""))[:3000],
            "vendor": str(item.get("vendorProject", ""))[:200],
            "product": str(item.get("product", ""))[:300],
            "date_added": str(item.get("dateAdded", "")),
            "due_date": str(item.get("dueDate", "")),
            "known_ransomware_campaign_use": str(item.get("knownRansomwareCampaignUse", "Unknown")),
            "required_action": str(item.get("requiredAction", ""))[:1200],
            "notes": str(item.get("notes", ""))[:1200],
            "kev": True,
            "source": "CISA KEV",
        }
    epss = fetch_epss(list(normalized))
    for cve, record in normalized.items():
        record["epss"] = epss.get(cve)
        record["translation_cs"] = {
            "title": "",
            "summary": "",
            "review_status": "nepřeloženo",
        }
        record["analysis"] = {
            "confidence": "vysoká pro KEV zařazení; lokální expozice neznámá",
            "exploit_code_downloaded": False,
            "exploit_executed": False,
        }
    previous = load_existing()
    previous_records = {
        str(row.get("id", "")).upper(): row
        for row in previous["records"]
        if isinstance(row, dict) and CVE_RE.fullmatch(str(row.get("id", "")).upper())
    }
    # Preserve reviewed Czech translations and analyst annotations across feed refreshes.
    for cve, record in normalized.items():
        old = previous_records.get(cve, {})
        translation = old.get("translation_cs")
        if isinstance(translation, dict) and translation.get("review_status") == "reviewed":
            record["translation_cs"] = translation
        if isinstance(old.get("analyst_notes"), list):
            record["analyst_notes"] = old["analyst_notes"][:50]
    output = {
        "schema_version": 1,
        "generated_at": utc_now(),
        "sources": [
            {"name": "CISA Known Exploited Vulnerabilities", "url": KEV_URL, "retrieved_at": utc_now()},
            {"name": "FIRST EPSS", "url": EPSS_URL, "retrieved_at": utc_now()},
        ],
        "record_count": len(normalized),
        "records": sorted(normalized.values(), key=lambda row: row["date_added"], reverse=True),
    }
    atomic_write(output)
    return output


def search(query: str, limit: int = 30) -> list[dict[str, Any]]:
    payload = load_existing()
    terms = [term for term in query.casefold().split() if term]
    found = []
    for row in payload["records"]:
        haystack = " ".join(str(row.get(k, "")) for k in ("id", "title", "summary", "vendor", "product")).casefold()
        if all(term in haystack for term in terms):
            found.append(row)
        if len(found) >= max(1, min(limit, 200)):
            break
    return found


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Honey Honey — obranná CVE intelligence")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("sync", help="Synchronizuje CISA KEV a FIRST EPSS")
    find = sub.add_parser("search", help="Vyhledá lokálně synchronizované záznamy")
    find.add_argument("query", nargs="?", default="")
    find.add_argument("--limit", type=int, default=30)
    sub.add_parser("status", help="Zobrazí stav lokální intelligence databáze")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "sync":
            payload = sync()
            print(json.dumps({"records": payload["record_count"], "generated_at": payload["generated_at"], "output": str(STORE)}, ensure_ascii=False, indent=2))
        elif args.command == "search":
            print(json.dumps(search(args.query, args.limit), ensure_ascii=False, indent=2))
        else:
            payload = load_existing()
            print(json.dumps({"exists": STORE.exists(), "records": len(payload["records"]), "generated_at": payload.get("generated_at")}, ensure_ascii=False, indent=2))
        return 0
    except (FeedError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
