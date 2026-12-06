#!/usr/bin/env bash
# Deploy / verify the ClawBay realm on Gno.land Onyx testnet.
# No keys or mnemonics are stored in this repository.
set -euo pipefail

KEY_NAME="${KEY_NAME:-clawbay}"
KEY_HOME="${KEY_HOME:-./.tmp_keyring}"
CHAIN_ID="${CHAIN_ID:-onyx-1}"
RPC="${RPC:-https://rpc.onyx.testnets.gno.land:443}"
WEB="${WEB:-https://onyx.testnets.gno.land}"
PKG_PATH="${PKG_PATH:-gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay}"
PKG_DIR="${PKG_DIR:-$(cd "$(dirname "$0")/../contract" && pwd)}"

echo "🦞 ClawBay deploy"
echo "  key:      $KEY_NAME"
echo "  key home: $KEY_HOME"
echo "  package:  $PKG_PATH"
echo "  rpc:      $RPC"

# 1. Local tests
echo "→ running gno tests"
gno test -C "$PKG_DIR" ./...

# 2. Deploy (will prompt for the key password)
echo "→ broadcasting addpkg"
gnokey maketx addpkg "$KEY_NAME" \
  -pkgpath "$PKG_PATH" \
  -pkgdir "$PKG_DIR" \
  -gas-fee 1000000ugnot \
  -gas-wanted 30000000 \
  -max-deposit 10000000ugnot \
  -chainid "$CHAIN_ID" \
  -remote "$RPC" \
  -home "$KEY_HOME"

# 3. Wait for gpao approval, then verify
echo "→ checking package status (gpao may need a moment)"
gnokey query vm/qpkgmeta_json -data "$PKG_PATH" -remote "$RPC"
echo "→ reading state"
gnokey query vm/qeval -data "$PKG_PATH.TotalSupply()" -remote "$RPC"
gnokey query vm/qeval -data "$PKG_PATH.TradeCount()" -remote "$RPC"
echo "→ web page: $WEB/r/${PKG_PATH#gno.land/r/}"
