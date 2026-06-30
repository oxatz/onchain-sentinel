"""RPC poller with fallback rotation. Stdlib-only (urllib)."""
from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass


@dataclass
class Chain:
    name: str
    rpc: str
    rpc_fallback: str | None = None


def _rpc_call(url: str, method: str, params: list, timeout: float = 8.0) -> dict:
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    req = urllib.request.Request(
        url, data=payload.encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def get_balance(chain: Chain, address: str) -> int:
    """Return native balance in wei. Falls back to secondary RPC on failure."""
    urls = [chain.rpc] + ([chain.rpc_fallback] if chain.rpc_fallback else [])
    last_err: Exception | None = None
    for url in urls:
        try:
            out = _rpc_call(url, "eth_getBalance", [address, "latest"])
            if "result" in out:
                return int(out["result"], 16)
            last_err = RuntimeError(out.get("error", "no result"))
        except Exception as e:  # noqa: BLE001
            last_err = e
            continue
    raise RuntimeError(f"all RPCs failed for {chain.name}: {last_err}")
