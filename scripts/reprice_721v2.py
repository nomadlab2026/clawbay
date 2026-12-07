#!/usr/bin/env python3
"""Reprice deployer-owned ClawBay GRC721v2 NFTs on Onyx via ListForSale.

Reuses the keyring / RPC / helpers from list_all_721v2.py so no credentials
are duplicated in this file. ListForSale lets the current owner overwrite an
existing listing price.

Usage:
  python scripts/reprice_721v2.py [target_ugnot]
"""
import collections
import subprocess
import sys
import time

from list_all_721v2 import KEYRING, PASSWORD, RPC, DEPLOYER, rows


def rows_retry(retries=8, delay=2):
    last = None
    for _ in range(retries):
        try:
            return rows()
        except Exception as exc:
            last = exc
            time.sleep(delay)
    raise last


def main():
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 150000000
    items = [r for r in rows_retry() if r["owner"] == DEPLOYER and r["price"] != target]
    print("reprice targets:", len(items), "target ugnot:", target, flush=True)
    ok = 0
    fail = 0
    for i, item in enumerate(items, 1):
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
            # The tx may have landed even if the proxy returned 502. Check chain state first.
            try:
                if {x["id"]: x["price"] for x in rows_retry(retries=3, delay=1)}.get(item["id"]) == target:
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
            print("[%d/%d] FAILED id=%s %s" % (i, len(items), item["id"], item["name"]), flush=True)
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
            print("[%d/%d] CONFIRM TIMEOUT id=%s" % (i, len(items), item["id"]), flush=True)
            fail += 1
            break
        ok += 1
        print("[%d/%d] repriced id=%s %s -> %d GNOT" %
              (i, len(items), item["id"], item["name"], target // 1000000), flush=True)
        time.sleep(1)
    print("done ok=%d fail=%d" % (ok, fail), flush=True)
    print("final price counts", dict(collections.Counter(x["price"] for x in rows_retry())), flush=True)


if __name__ == "__main__":
    main()
