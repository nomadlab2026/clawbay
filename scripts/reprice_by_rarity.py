#!/usr/bin/env python3
"""Reprice deployer-owned ClawBay NFTs by rarity on Onyx testnet.

Reads rarity from the realm's GetAllPiped() query and calls ListForSale with
the tier price. Reuses the keyring/RPC/password constants from the existing
list script so no credentials are duplicated here.

Usage:
  python scripts/reprice_by_rarity.py
"""
import collections
import subprocess
import time

from list_all_721v2 import DEPLOYER, KEYRING, PASSWORD, RPC, qeval

PRICES = {
    "Legendary": 150000000,
    "Epic": 100000000,
    "Rare": 60000000,
    "Common": 30000000,
}


def rows_full():
    out = []
    for line in str(qeval("GetAllPiped()")).split(";"):
        f = line.split("|")
        if len(f) >= 10:
            out.append({
                "id": f[0], "name": f[1], "rarity": f[5],
                "owner": f[8], "price": int(f[9] or 0),
            })
    return out


def rows_retry(retries=8, delay=2):
    last = None
    for _ in range(retries):
        try:
            return rows_full()
        except Exception as exc:
            last = exc
            time.sleep(delay)
    raise last


def main():
    rows = rows_retry()
    targets = [r for r in rows
               if r["owner"] == DEPLOYER
               and PRICES.get(r["rarity"], 0) != r["price"]]
    print("targets:", len(targets), "prices:", PRICES, flush=True)
    ok = 0
    fail = 0
    for i, item in enumerate(targets, 1):
        target = PRICES[item["rarity"]]
        cmd = [
            "gnokey", "maketx", "call", "clawbay",
            "-pkgpath", "gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721v2",
            "-func", "ListForSale",
            "-args", item["id"], "-args", str(target),
            "-gas-fee", "1000000ugnot", "-gas-wanted", "20000000",
            "-chainid", "onyx-1", "-remote", RPC,
            "-home", KEYRING, "-insecure-password-stdin",
        ]
        out = ""
        submitted = False
        for attempt in range(4):
            try:
                r = subprocess.run(cmd, input=PASSWORD, capture_output=True, timeout=120)
                out = (r.stdout + r.stderr).decode("utf-8", "replace")
            except Exception as exc:
                out = str(exc)
            if "OK!" in out:
                submitted = True
                break
            try:
                current = {x["id"]: x["price"] for x in rows_retry(retries=3, delay=1)}
                if current.get(item["id"]) == target:
                    submitted = True
                    break
            except Exception:
                pass
            transient = "502" in out or "timed out" in out.lower() or "timeout" in out.lower()
            if transient and attempt < 3:
                time.sleep(3 * (attempt + 1))
                continue
            break
        if not submitted:
            print("[%d/%d] FAILED id=%s %s %s" %
                  (i, len(targets), item["id"], item["rarity"], item["name"]), flush=True)
            print(out[-400:], flush=True)
            fail += 1
            break
        deadline = time.time() + 60
        while time.time() < deadline:
            current = {x["id"]: x["price"] for x in rows_retry()}
            if current.get(item["id"]) == target:
                break
            time.sleep(1)
        else:
            print("[%d/%d] CONFIRM TIMEOUT id=%s" % (i, len(targets), item["id"]), flush=True)
            fail += 1
            break
        ok += 1
        print("[%d/%d] id=%s %-9s %-20s -> %d GNOT" %
              (i, len(targets), item["id"], item["rarity"], item["name"],
               target // 1000000), flush=True)
        time.sleep(1)
    print("done ok=%d fail=%d" % (ok, fail), flush=True)
    final = rows_retry()
    print("final by rarity:", dict(collections.Counter(
        (x["rarity"], x["price"]) for x in final if x["owner"] == DEPLOYER)), flush=True)


if __name__ == "__main__":
    main()
