"""AI triage: turn a RiskReport into a one-line human verdict.

Provider-agnostic. If no LLM key is set, falls back to a deterministic template
so the agent still works offline.
"""
from __future__ import annotations

import os

from .risk import RiskReport, TokenSnapshot


def _template(snap: TokenSnapshot, report: RiskReport) -> str:
    head = {"SAFE": "✅", "WATCH": "⚠️", "RUG": "🚨"}[report.verdict]
    why = "; ".join(report.reasons) or "no red flags"
    return f"{head} {snap.symbol} [{report.verdict} {report.score}] — {why}"


def triage(snap: TokenSnapshot, report: RiskReport) -> str:
    """Summarize. Uses an LLM if OPENAI_API_KEY (or compatible) is present."""
    key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not key:
        return _template(snap, report)

    # Lazy import so offline mode has zero deps.
    try:
        from openai import OpenAI  # type: ignore
    except ImportError:
        return _template(snap, report)

    client = OpenAI(api_key=key, base_url=os.getenv("LLM_BASE_URL") or None)
    prompt = (
        f"Token {snap.symbol} ({snap.address}). Risk {report.score}/100, "
        f"verdict {report.verdict}. Reasons: {report.reasons}. "
        "Write ONE punchy line for a crypto operator. No fluff."
    )
    try:
        resp = client.chat.completions.create(
            model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=60,
        )
        return resp.choices[0].message.content.strip()
    except Exception:  # noqa: BLE001 — never let triage crash the watcher
        return _template(snap, report)
