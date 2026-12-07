#!/usr/bin/env python3
"""Batch-mint the English lobster collection into the GRC721 realm on Onyx.

Usage:
  python scripts/mint_all_721.py [start_index] [count]

Each transaction is confirmed by polling TotalSupply() before the next one is
sent, which avoids account sequence conflicts.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITEMS = json.loads((ROOT / "scripts" / "mint_list.json").read_text(encoding="utf-8"))
PKG = "gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721v2"
RPC = "https://rpc.onyx.testnets.gno.land:443"
KEYRING = str(ROOT.parent / ".tmp_keyring")
import os
PASSWORD = (os.environ.get("GNOKEY_PASSWORD", "") + "\r\n").encode()


def supply():
    r = subprocess.run(
        ["gnokey", "query", "vm/qeval", "-data", PKG + ".TotalSupply()", "-remote", RPC],
        capture_output=True, text=True, timeout=30,
    )
    m = re.search(r"\((\d+)\s+int\)", r.stdout + r.stderr)
    return int(m.group(1)) if m else None


def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    count = int(sys.argv[2]) if len(sys.argv) > 2 else len(ITEMS)
    end = min(start + count, len(ITEMS))
    print("minting", end - start, "items from index", start, "current supply", supply())
    ok = 0
    for i in range(start, end):
        item = ITEMS[i]
        before = supply()
        cmd = [
            "gnokey", "maketx", "call", "clawbay",
            "-pkgpath", PKG, "-func", "Mint",
            "-args", item["name"],
            "-args", item["description"],
            "-args", item["imageURI"],
            "-args", item["category"],
            "-args", item["rarity"],
            "-args", item["attributes"],
            "-gas-fee", "1000000ugnot", "-gas-wanted", "30000000",
            "-chainid", "onyx-1", "-remote", RPC,
            "-home", KEYRING, "-insecure-password-stdin",
        ]
        r = subprocess.run(cmd, input=PASSWORD, capture_output=True, timeout=120)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        if "OK!" in out and "Error" not in out:
            ok += 1
            print("[%d/%d] minted id=%s %s" % (i + 1, end, before, item["name"]))
        else:
            print("[%d/%d] FAILED %s" % (i + 1, end, item["name"]))
            print(out[-500:])
            break
        # Wait for the chain to reflect the new supply before the next tx.
        deadline = time.time() + 30
        while time.time() < deadline:
            now = supply()
            if now is not None and now > before:
                break
            time.sleep(1)
    print("done, minted", ok)


if __name__ == "__main__":
    main()
