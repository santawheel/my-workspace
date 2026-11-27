#!/usr/bin/env python3
"""Compute two INDEPENDENT scores: Expertise Score and Market Opportunity Score.

Usage:
    python3 scripts/score_opportunity.py candidate.json [--json]
    cat candidate.json | python3 scripts/score_opportunity.py --stdin --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

EXPERTISE_WEIGHTS = {
    "evidence_strength": 20,
    "problem_complexity": 15,
    "method_specificity": 20,
    "decision_rules": 15,
    "cross_case_validation": 15,
    "attribution_clarity": 10,
    "reusability": 5,
}
MARKET_WEIGHTS = {
    "pain_intensity": 20,
    "target_user_clarity": 15,
    "willingness_to_pay": 20,
    "differentiation": 15,
    "market_evidence_quality": 15,
    "commercialization_risk": 10,
    "distribution_feasibility": 5,
}
VETO_KEYS = (
    "evidence_only_cd", "contribution_unclear", "no_real_case", "method_inexpressible",
    "unauthorized_access", "unresolved_conflict", "license_blocked",
)
STRONG_SIGNALS = {"paying_request", "paid_product_observed", "procurement_requirement"}
SIGNAL_TYPES = STRONG_SIGNALS | {"repeated_discussion", "trend_report", "ai_inference"}


def read_scores(payload: dict, key: str, weights: dict, warnings: list[str]) -> dict:
    section = payload.get(key)
    if not isinstance(section, dict):
        raise SystemExit(f"缺少 '{key}' 评分对象")
    result = {}
    for dim, weight in weights.items():
        if dim not in section:
            raise SystemExit(f"{key} 缺少维度: {dim}")
        value = section[dim]
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise SystemExit(f"{key}.{dim} 必须是数字")
        if value < 0 or value > weight:
            raise SystemExit(f"{key}.{dim} 超出范围 0..{weight}: {value}")
        result[dim] = int(round(value))
    return result


def compute(payload: dict) -> dict:
    warnings: list[str] = []
    exp = read_scores(payload, "expertise", EXPERTISE_WEIGHTS, warnings)
    mkt = read_scores(payload, "market", MARKET_WEIGHTS, warnings)

    market_evidence = payload.get("market_evidence", [])
    if not isinstance(market_evidence, list):
        raise SystemExit("market_evidence 必须是数组")
    valid_evidence = []
    for i, ev in enumerate(market_evidence):
        if not isinstance(ev, dict):
            warnings.append(f"market_evidence[{i}] 不是对象，已忽略")
            continue
        if ev.get("signal_type") not in SIGNAL_TYPES:
            warnings.append(f"market_evidence[{i}] signal_type 非法，已忽略")
            continue
        if not ev.get("source_location") or not ev.get("observed_at"):
            warnings.append(f"market_evidence[{i}] 缺少来源或日期，已忽略")
            continue
        valid_evidence.append(ev)

    has_strong = any(ev["signal_type"] in STRONG_SIGNALS for ev in valid_evidence)
    unverified = bool(payload.get("market_unverified", False)) or not has_strong
    if payload.get("market_unverified") and has_strong:
        warnings.append("存在强市场证据但 market_unverified=true，请复核")
    if unverified and not payload.get("market_unverified"):
        warnings.append("未提供可核实的强市场证据，自动标记为市场需求未验证")

    if unverified:
        before_pay = mkt["willingness_to_pay"]
        before_qual = mkt["market_evidence_quality"]
        mkt["willingness_to_pay"] = min(before_pay, 5)
        mkt["market_evidence_quality"] = min(before_qual, 5)
        if before_pay > 5 or before_qual > 5:
            warnings.append("市场未验证：付费意愿与市场证据质量已封顶到 5")

    exp_total = sum(exp.values())
    mkt_total = sum(mkt.values())
    if unverified and mkt_total > 60:
        warnings.append(f"市场未验证：总分从 {mkt_total} 封顶到 60")
        mkt_total = 60

    vetoed = [key for key in VETO_KEYS if bool(payload.get(key, False))]

    if vetoed:
        exp_class = "BLOCKED"
    elif exp_total >= 70 and exp["attribution_clarity"] >= 8:
        exp_class = "READY"
    elif exp_total >= 50:
        exp_class = "NEEDS_WORK"
    else:
        exp_class = "HOLD"

    if unverified:
        mkt_class = "UNVERIFIED"
    elif mkt_total >= 65:
        mkt_class = "READY"
    elif mkt_total >= 40:
        mkt_class = "WEAK"
    else:
        mkt_class = "HOLD"

    if exp_class == "BLOCKED":
        decision = "BLOCKED"
    elif exp_class == "READY" and mkt_class == "READY":
        decision = "PUBLISH_READY"
    elif exp_class == "READY":
        decision = "PROTOTYPE_ONLY"
    else:
        decision = "HOLD"

    return {
        "name": payload.get("name", "<unnamed>"),
        "expertise": {"scores": exp, "total": exp_total, "classification": exp_class,
                      "threshold": 70, "veto_reasons": vetoed},
        "market": {"scores": mkt, "total": mkt_total, "classification": mkt_class,
                   "threshold": 65, "market_unverified": unverified,
                   "strong_evidence_count": sum(1 for ev in valid_evidence
                                                if ev["signal_type"] in STRONG_SIGNALS)},
        "gates": {
            "G1": exp_class == "READY",
            "G2": bool(payload.get("candidate_fields_complete", False)),
            "G3": bool(valid_evidence) and not unverified,
            "G4": decision == "PUBLISH_READY",
        },
        "decision": decision,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Score expertise and market opportunity independently")
    parser.add_argument("input", nargs="?")
    parser.add_argument("--stdin", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not args.stdin and not args.input:
        parser.error("provide a JSON file or --stdin")

    raw = sys.stdin.read() if args.stdin else Path(args.input).read_text(encoding="utf-8")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"JSON 解析失败: {exc}") from exc
    if not isinstance(payload, dict):
        raise SystemExit("输入必须是 JSON 对象")

    result = compute(payload)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print(f"候选: {result['name']}")
    exp, mkt = result["expertise"], result["market"]
    print(f"\n[Expertise Score] {exp['total']}/100  {exp['classification']}")
    for key, value in exp["scores"].items():
        print(f"  {key:<24} {value:>2}/{EXPERTISE_WEIGHTS[key]}")
    print(f"\n[Market Opportunity Score] {mkt['total']}/100  {mkt['classification']}")
    for key, value in mkt["scores"].items():
        print(f"  {key:<24} {value:>2}/{MARKET_WEIGHTS[key]}")
    print(f"\nGates: {result['gates']}")
    print(f"Decision: {result['decision']}")
    for warning in result["warnings"]:
        print(f"[WARN] {warning}")
    for reason in exp["veto_reasons"]:
        print(f"[VETO] {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
