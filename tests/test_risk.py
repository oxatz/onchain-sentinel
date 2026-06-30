from sentinel.risk import TokenSnapshot, score_token


def test_blue_chip_is_safe():
    snap = TokenSnapshot("0x1", "WETH", liquidity_usd=1_000_000,
                         holders=100_000, mint_authority_active=False, top_holder_pct=0.05)
    r = score_token(snap)
    assert r.verdict == "SAFE"
    assert r.score < 30


def test_honeypot_is_rug():
    snap = TokenSnapshot("0x2", "SCAM", liquidity_usd=500, holders=8,
                         mint_authority_active=True, top_holder_pct=0.95, name_distance=1)
    r = score_token(snap)
    assert r.verdict == "RUG"
    assert r.score >= 60
    assert any("liquidity" in x for x in r.reasons)


def test_score_is_capped_at_100():
    snap = TokenSnapshot("0x3", "X", liquidity_usd=0, holders=1,
                         mint_authority_active=True, top_holder_pct=1.0, name_distance=1)
    assert score_token(snap).score == 100


def test_watch_verdict_band():
    snap = TokenSnapshot("0x4", "MID", liquidity_usd=4_000, holders=200,
                         mint_authority_active=False, top_holder_pct=0.2)
    r = score_token(snap)
    assert r.verdict == "WATCH"
