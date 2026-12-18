"""Deterministic defensive detections for Cowrie honeypot telemetry.

Signals describe observed interactions with the emulated honeypot only.
They do not prove compromise of the host or identify a real-world actor.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

MAX_COMMAND_LENGTH = 2048

COMMAND_RULES = [
    (re.compile(r"\b(?:uname|hostname|whoami|id|pwd)\b", re.I), "system_discovery", "low", "T1082", "Zjišťování informací o systému"),
    (re.compile(r"\b(?:ls|find|locate|stat|du|df)\b", re.I), "file_discovery", "low", "T1083", "Zjišťování souborů a adresářů"),
    (re.compile(r"\b(?:ps|top|pgrep|netstat|ss|ip)\b", re.I), "process_or_network_discovery", "medium", "T1057", "Zjišťování procesů nebo síťového prostředí"),
    (re.compile(r"\b(?:wget|curl|tftp|ftp)\b", re.I), "transfer_utility", "medium", "T1105", "Pokus o přenos nástroje nebo souboru"),
    (re.compile(r"\b(?:chmod|chown|sudo|su)\b", re.I), "privilege_or_permission_change", "medium", "T1548", "Pokus o změnu oprávnění nebo zvýšení oprávnění"),
    (re.compile(r"\b(?:nc|netcat|ncat|socat)\b", re.I), "network_utility", "medium", "T1095", "Použití síťového nástroje"),
    (re.compile(r"\b(?:sh|bash|dash|zsh|python(?:3)?|perl|php)\b", re.I), "interpreter_invocation", "low", "T1059", "Spuštění interpretu příkazů nebo skriptů"),
]

EVENT_RULES = {
    "cowrie.login.failed": ("authentication_guessing", "medium", "T1110", "Neúspěšný pokus o přihlášení"),
    "cowrie.login.success": ("honeypot_accepted_login", "high", "T1078", "Honeypot přijal přihlašovací údaje v emulované relaci"),
    "cowrie.command.input": ("interactive_command", "low", "T1059.004", "Příkaz zadán do emulovaného Unix shellu"),
}


def analyze_events(events: list[dict[str, Any]]) -> dict[str, Any]:
    counts: Counter[str] = Counter()
    signals: list[dict[str, Any]] = []
    for event in events[:5000]:
        event_id = str(event.get("eventid", "unknown"))[:120]
        counts[event_id] += 1
        rule = EVENT_RULES.get(event_id)
        if rule:
            name, severity, technique, title = rule
            signals.append({
                "rule_id": name,
                "severity": severity,
                "technique_id": technique,
                "title_cs": title,
                "eventid": event_id,
                "session": str(event.get("session", ""))[:120],
                "source_ip": str(event.get("src_ip", ""))[:64],
                "evidence": "Cowrie emulovaná interakce; nikoli důkaz kompromitace hostitele.",
            })
        if event_id == "cowrie.command.input":
            command = str(event.get("input", ""))[:MAX_COMMAND_LENGTH]
            for pattern, name, severity, technique, title in COMMAND_RULES:
                if pattern.search(command):
                    signals.append({
                        "rule_id": name,
                        "severity": severity,
                        "technique_id": technique,
                        "title_cs": title,
                        "eventid": event_id,
                        "session": str(event.get("session", ""))[:120],
                        "source_ip": str(event.get("src_ip", ""))[:64],
                        "evidence": "Shoda s jednoduchým příkazovým vzorem; ověřit kontext a celý řetězec událostí.",
                    })
                    break
    severity_counts = Counter(signal["severity"] for signal in signals)
    return {
        "events_analyzed": min(len(events), 5000),
        "event_types": dict(counts),
        "signal_count": len(signals),
        "severity_counts": dict(severity_counts),
        "signals": signals[-1000:],
        "limitations": [
            "Cowrie emuluje shell a služby; přijaté přihlášení neznamená přístup do hostitelského OS.",
            "Pravidla jsou heuristická a mohou vytvářet falešně pozitivní nálezy.",
            "MITRE ATT&CK ID vyjadřuje orientační mapování chování, nikoli potvrzenou atribuci.",
        ],
    }
