#!/usr/bin/env python3
"""Batch-mint the English lobster collection on Gno.land Onyx testnet.

Usage:
  python scripts/mint_all.py [start_index] [count]

Each transaction is confirmed by polling TotalSupply() before the next one is
sent, which avoids account sequence conflicts. The password is supplied via
stdin and never written to disk.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITEMS = json.loads((ROOT / "scripts" / "mint_list.json").read_text(encoding="utf-8"))
PKG = "gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay"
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
    log = ROOT / "scripts" / "mint_progress.json"
    done = json.loads(log.read_text(encoding="utf-8")) if log.exists() else []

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
            "-gas-fee", "1000000ugnot", "-gas-wanted", "20000000",
            "-chainid", "onyx-1", "-remote", RPC,
            "-home", KEYRING, "-insecure-password-stdin",
        ]
        r = subprocess.run(cmd, input=PASSWORD, capture_output=True, timeout=90)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        ok = False
        after = before
        for _ in range(30):
            time.sleep(1)
            after = supply()
            if after is not None and before is not None and after > before:
                ok = True
                break
        status = "OK" if ok else "FAILED"
        print(f"[{i + 1}/{len(ITEMS)}] {status} {item['name']} supply={after}", flush=True)
        if not ok:
            print(out[-1500:], flush=True)
            break
        done.append({"id": item["id"], "name": item["name"]})
        log.write_text(json.dumps(done, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
