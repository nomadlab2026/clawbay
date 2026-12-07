#!/usr/bin/env python3
"""Batch-list deployer-owned NFTs on the GRC721 marketplace realm on Onyx.

Lists every NFT owned by the deployer that is not currently listed, at a
flat price. Each transaction is followed by a chain poll to confirm the
listing before the next one is sent, avoiding account sequence conflicts.

Usage:
  python scripts/list_all_721.py [price_ugnot] [limit]
"""
import base64
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = "gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721v2"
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


def rows():
    out = []
    for line in str(qeval("GetAllPiped()")).split(";"):
        f = line.split("|")
        if len(f) >= 10:
            out.append({"id": f[0], "name": f[1], "owner": f[8], "price": int(f[9] or 0)})
    return out


def main():
    price = int(sys.argv[1]) if len(sys.argv) > 1 else 1500000
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 999
    targets = [r for r in rows() if r["owner"] == DEPLOYER and r["price"] == 0]
    print("listable:", len(targets), "price:", price)
    ok = 0
    for i, item in enumerate(targets):
        if i >= limit:
            break
        cmd = [
            "gnokey", "maketx", "call", "clawbay",
            "-pkgpath", PKG, "-func", "ListForSale",
            "-args", item["id"], "-args", str(price),
            "-gas-fee", "1000000ugnot", "-gas-wanted", "20000000",
            "-chainid", "onyx-1", "-remote", RPC,
            "-home", KEYRING, "-insecure-password-stdin",
        ]
        r = subprocess.run(cmd, input=PASSWORD, capture_output=True, timeout=90)
        out = (r.stdout + r.stderr).decode("utf-8", "replace")
        if "OK!" in out:
            ok += 1
            print("[%d/%d] listed id=%s %s" % (i + 1, len(targets), item["id"], item["name"]))
        else:
            print("[%d/%d] FAILED id=%s %s" % (i + 1, len(targets), item["id"], item["name"]))
            print(out[-400:])
            break
        deadline = time.time() + 30
        while time.time() < deadline:
            current = {r["id"]: r["price"] for r in rows()}
            if current.get(item["id"], 0) == price:
                break
            time.sleep(1)
    print("done, listed", ok)


if __name__ == "__main__":
    main()
