#!/usr/bin/env python3
"""Validate an evidence ledger JSON file.

Usage:
    python3 scripts/check_evidence.py expertise-evidence.json
    cat expertise-evidence.json | python3 scripts/check_evidence.py --stdin
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

EV_ID = re.compile(r"^EV-\d{3,}$")
CAP_ID = re.compile(r"^CAP-\d{3,}$")
H_ID = re.compile(r"^H-\d{3,}$")
SECRET_PATTERNS = [
    (r"sk-[A-Za-z0-9]{16,}", "OpenAI-style API key"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"ghp_[A-Za-z0-9]{20,}", "GitHub token"),
    (r"AIza[0-9A-Za-z_-]{30,}", "Google API key"),
    (r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.", "JWT"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
    (r"(postgres|mysql|mongodb\+srv)://[^\s:@]+:[^\s@]+@", "credentialed connection string"),
]
INTERNAL_PATTERNS = [
    (r"\b10\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "internal IP"),
    (r"\b192\.168\.\d{1,3}\.\d{1,3}\b", "internal IP"),
    (r"\.internal\b|\.corp\b", "internal domain"),
]
EV_FIELDS = {
    "id", "statement", "statement_type", "level", "source_type", "source_location",
    "excerpt", "attribution", "authorization", "confirmed_by_user",
    "supports_capability", "confidence",
}
CAP_FIELDS = {
    "id", "name", "domain", "description", "evidence_ids", "method", "decision_rules",
    "cases", "attribution", "confidence", "cross_case_result", "unverified_items",
}


def load(args: argparse.Namespace) -> dict:
    raw = sys.stdin.read() if args.stdin else Path(args.ledger).read_text(encoding="utf-8")
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"JSON 解析失败: {exc}") from exc


def check(data: dict) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    for key in ("version", "subject", "generated_at", "evidence", "capabilities",
                "hypotheses", "downgrade_events"):
        if key not in data:
            errors.append(f"账本缺少顶层字段: {key}")

    evidence = data.get("evidence", [])
    caps = data.get("capabilities", [])
    hypotheses = data.get("hypotheses", [])
    events = data.get("downgrade_events", [])
    if not isinstance(evidence, list) or not isinstance(caps, list):
        errors.append("evidence / capabilities 必须是数组")
        return errors, warnings

    by_id: dict[str, dict] = {}
    for i, ev in enumerate(evidence):
        if not isinstance(ev, dict):
            errors.append(f"evidence[{i}] 不是对象")
            continue
        missing = EV_FIELDS - set(ev)
        if missing:
            errors.append(f"evidence[{i}] 缺少字段: {sorted(missing)}")
            continue
        eid = ev["id"]
        if not EV_ID.match(str(eid)):
            errors.append(f"非法 EV ID: {eid}")
        if eid in by_id:
            errors.append(f"重复 EV ID: {eid}")
        by_id[eid] = ev

        st = ev["statement_type"]
        level = ev["level"]
        if st not in {"observation", "inference", "self_report", "user_confirmed", "unverified"}:
            errors.append(f"{eid}: 非法 statement_type {st}")
        if level not in {"A", "B", "C", "D"}:
            errors.append(f"{eid}: 非法 level {level}")
        if ev["attribution"] not in {"self", "team", "third_party", "unknown"}:
            errors.append(f"{eid}: 非法 attribution")
        if ev["confidence"] not in {"high", "medium", "low"}:
            errors.append(f"{eid}: 非法 confidence")

        if st == "inference" and (level != "D" or ev["confidence"] != "low"):
            errors.append(f"{eid}: inference 必须 level=D 且 confidence=low")
        if st == "self_report" and level != "C":
            errors.append(f"{eid}: self_report 必须 level=C")
        if st == "user_confirmed" and (level not in {"A", "B"} or not ev["confirmed_by_user"]):
            errors.append(f"{eid}: user_confirmed 必须 level A/B 且 confirmed_by_user=true")
        if st == "observation" and level not in {"A", "B"}:
            errors.append(f"{eid}: observation 不应为 C/D 级")
        if ev["confirmed_by_user"] and st != "user_confirmed":
            errors.append(f"{eid}: 仅 user_confirmed 可设 confirmed_by_user=true")

        if not str(ev["source_location"]).strip():
            errors.append(f"{eid}: source_location 为空")
        if ev["source_type"] not in {
            "github_commit", "github_pr", "github_issue", "code_file", "document",
            "interview", "user_provided_data",
        }:
            errors.append(f"{eid}: 非法 source_type")

        blob = f"{ev['statement']} {ev['source_location']} {ev['excerpt']}"
        for pattern, label in SECRET_PATTERNS:
            if re.search(pattern, blob):
                errors.append(f"{eid}: 检测到敏感信息 ({label})，必须脱敏")
        for pattern, label in INTERNAL_PATTERNS:
            if re.search(pattern, blob):
                warnings.append(f"{eid}: 可能含内部信息 ({label})，发布前脱敏")

        loc_lower = str(ev["source_location"]).lower()
        if any(word in loc_lower for word in ("private", "internal", ".corp")):
            auth = ev.get("authorization")
            if not isinstance(auth, dict) or not all(k in auth for k in ("source", "scope", "date")):
                errors.append(f"{eid}: 私有材料缺少完整 authorization")

    for i, cap in enumerate(caps):
        if not isinstance(cap, dict):
            errors.append(f"capabilities[{i}] 不是对象")
            continue
        missing = CAP_FIELDS - set(cap)
        if missing:
            errors.append(f"capabilities[{i}] 缺少字段: {sorted(missing)}")
            continue
        cid = cap["id"]
        if not CAP_ID.match(str(cid)):
            errors.append(f"非法 CAP ID: {cid}")
        refs = cap.get("evidence_ids", [])
        if not refs:
            errors.append(f"{cid}: evidence_ids 为空")
        for ref in refs:
            ev = by_id.get(ref)
            if ev is None:
                errors.append(f"{cid}: 引用了不存在的 EV {ref}")
            elif ev["level"] not in {"A", "B"}:
                errors.append(f"{cid}: 引用了 C/D 级证据 {ref}")
            elif ev["attribution"] not in {"self", "user_confirmed"}:
                warnings.append(f"{cid}: 证据 {ref} 归属为 {ev['attribution']}，需确认")
        if not isinstance(cap.get("cases"), list) or len(cap["cases"]) < 2:
            warnings.append(f"{cid}: cases 少于 2 个，跨案例验证未达标")
        if cap.get("cross_case_result") == "passed" and len(cap.get("cases", [])) < 2:
            errors.append(f"{cid}: cross_case_result=passed 但案例不足 2 个")
        if cap.get("confidence") == "high" and any(
            by_id.get(r, {}).get("confidence") == "low" for r in refs
        ):
            errors.append(f"{cid}: 含低置信证据，CAP 不得为 high")

    for i, h in enumerate(hypotheses):
        if not isinstance(h, dict) or not H_ID.match(str(h.get("id", ""))):
            errors.append(f"hypotheses[{i}] 结构或 ID 非法")
            continue
        if h.get("origin_level") not in {"C", "D"}:
            errors.append(f"{h['id']}: origin_level 必须为 C/D")

    for i, event in enumerate(events):
        if not isinstance(event, dict):
            errors.append(f"downgrade_events[{i}] 不是对象")
            continue
        affected = event.get("affected", [])
        if not affected:
            errors.append(f"downgrade_events[{i}]: affected 为空")
        for ref in affected:
            if ref not in by_id and not CAP_ID.match(str(ref)):
                errors.append(f"downgrade_events[{i}]: 引用未知 ID {ref}")
        if event.get("resolution") == "pending":
            for ref in affected:
                if ref in by_id and by_id[ref]["confidence"] != "low":
                    errors.append(f"{ref}: 未解决冲突的 EV 必须降级为 low")
                cap = next((c for c in caps if c.get("id") == ref), None)
                if cap and cap.get("confidence") != "low":
                    errors.append(f"{ref}: 未解决冲突的 CAP 必须降级为 low")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an evidence ledger")
    parser.add_argument("ledger", nargs="?")
    parser.add_argument("--stdin", action="store_true")
    args = parser.parse_args()
    if not args.stdin and not args.ledger:
        parser.error("provide a ledger file or --stdin")

    errors, warnings = check(load(args))
    for warning in warnings:
        print(f"[WARN] {warning}")
    for error in errors:
        print(f"[FAIL] {error}")
    print(f"RESULT: {'PASS' if not errors else 'FAIL'} — {len(errors)} error(s), {len(warnings)} warning(s)")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
