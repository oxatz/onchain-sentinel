"""Risk scoring engine for on-chain tokens.

Pure-Python heuristics, no external deps. Scores are 0-100 (higher = riskier).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Verdict = Literal["SAFE", "WATCH", "RUG"]


@dataclass
class TokenSnapshot:
    address: str
    symbol: str
    liquidity_usd: float
    holders: int
    mint_authority_active: bool
    top_holder_pct: float  # 0..1
    name_distance: int = 99  # Levenshtein distance to nearest known ticker


@dataclass
class RiskReport:
    score: int
    verdict: Verdict
    reasons: list[str] = field(default_factory=list)


def score_token(snap: TokenSnapshot, *, min_liquidity_usd: float = 5_000) -> RiskReport:
    """Score a token snapshot. Deterministic, explainable."""
    score = 0
    reasons: list[str] = []

    if snap.liquidity_usd < min_liquidity_usd:
        score += 35
        reasons.append(f"low liquidity ${snap.liquidity_usd:,.0f} < ${min_liquidity_usd:,.0f}")

    if snap.mint_authority_active:
        score += 30
        reasons.append("mint authority still active (supply can inflate)")

    if snap.top_holder_pct > 0.5:
        score += 20
        reasons.append(f"top holder owns {snap.top_holder_pct:.0%} of supply")

    if snap.holders < 50:
        score += 10
        reasons.append(f"only {snap.holders} holders")

    if 0 < snap.name_distance <= 2:
        score += 25
        reasons.append(f"name looks like a typosquat (edit distance {snap.name_distance})")

    score = min(score, 100)
    verdict: Verdict = "SAFE" if score < 30 else "WATCH" if score < 60 else "RUG"
    return RiskReport(score=score, verdict=verdict, reasons=reasons)
