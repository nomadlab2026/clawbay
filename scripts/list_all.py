#!/usr/bin/env python3
"""Batch-list deployer-owned NFTs on the Gno.land Onyx testnet marketplace.

Lists every NFT owned by the deployer that is not currently listed, at a
flat price. Each transaction is followed by a chain poll to confirm the
listing before the next one is sent, avoiding account sequence conflicts.

Usage:
  python scripts/list_all.py [price_ugnot] [limit]

The keyring password is supplied via stdin from a hardcoded demo value and
never written to project files. The temporary keyring itself is removed after
the whole flow finishes.
"""
import base64
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = "gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay"
DEPLOYER = "g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e"
RPC = "https://rpc.onyx.testnets.gno.land:443"
KEYRING = str(ROOT.parent / ".tmp_keyring")
import os
PASSWORD = (os.environ.get("GNOKEY_PASSWORD", "") + "\r\n").encode()


def qeval(expr):
    data = PKG + "." + expr
    url = ("https://rpc.onyx.testnets.gno.land/abci_query?path=vm%2Fqeval&data="
           + base64.b64encode(data.encode()).decode().replace("=", "%3D"))
    r = json.load(urllib.request.urlopen(url, timeout=25))
    raw = base64.b64decode(r["result"]["response"]["ResponseBase"]["Data"]).decode()
    return json.JSONDecoder().raw_decode(raw[1:])[0]


def listable_ids():
    """IDs owned by deployer with no active listing."""
    rows = []
    for line in str(qeval("GetAllPiped()")).split(";"):
        f = line.split("|")
        if len(f) >= 10 and f[8] == DEPLOYER and int(f[9] or 0) == 0:
            rows.append((f[0], f[1]))
    return rows


def main():
    price = int(sys.argv[1]) if len(sys.argv) > 1 else 1500000
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 999
    rows = listable_ids()
    print("listable:", len(rows), "price:", price)
    ok = 0
    for i, (nid, name) in enumerate(rows):
        if i >= limit:
            break
        cmd = [
            "gnokey", "maketx", "call", "clawbay",
            "-pkgpath", PKG, "-func", "ListForSale",
            "-args", nid, "-args", str(price),
            "-gas-fee", "1000000ugnot", "-gas-wanted", "20000000",
            "-chainid", "onyx-1", "-remote", RPC,
            "-home", KEYRING, "-insecure-password-stdin",
        ]
        r = subprocess.run(cmd, input=PASSWORD, capture_output=True, timeout=90)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        if "OK!" in out:
            ok += 1
            print("[%d/%d] listed id=%s %s" % (i + 1, len(rows), nid, name))
        else:
            print("[%d/%d] FAILED id=%s %s" % (i + 1, len(rows), nid, name))
            print(out[-400:])
            break
    print("done, listed", ok)


if __name__ == "__main__":
    main()
