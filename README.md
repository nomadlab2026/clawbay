# 🦞 ClawBay

**An open, cute NFT marketplace for games, creators and communities, running on the Gno.land Onyx testnet.**

Anyone can upload an image to mint an NFT, browse the featured Lobster Empire collection, trade in-game items and digital collectibles, and use Adena to buy, list, cancel and transfer on chain. A no-wallet demo mode lets judges and visitors try the full flow. The UI is entirely in English and the site is designed to live at `nomadlab.site/market/`.

> The project name does not start with "Gno", in compliance with the Gnome Tavern Hackathon naming rules.

---

## 🏆 Hackathon

| Item | Details |
| --- | --- |
| Hackathon | [Gnome Tavern Hackathon \| Gno.land (DoraHacks)](https://dorahacks.io/hackathon/gnome-tavern/build) |
| Track | Default Track |
| Public repository | https://github.com/nomadlab2026/clawbay |
| Marketplace app | https://nomadlab.site/market/ (live subpage) |
| Live deployment | https://onyx.testnets.gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721v2 |
| On-chain path | `gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721v2` |
| Network | Onyx testnet, chain id `onyx-1` |
| Demo video | [local file](docs/clawbay-demo.mp4) · [public link](https://nomadlab.site/market/clawbay-demo.mp4) |
| Submission notes | [`docs/DORAHACKS_SUBMISSION.md`](docs/DORAHACKS_SUBMISSION.md) |
| Homepage integration | Live at `https://nomadlab.site/market/`; linked from the homepage's Blockchain eco card, NFT project card, Blockchain module and footer |

---

## ✨ Features

### On-chain (Gno realm, standard GRC721)
The realm is built on the standard `gno.land/p/nt/grc721/v0` package. It emits the canonical `NewToken` and `Transfer` events, so purchased NFTs are picked up by the Adena wallet's NFT tab.

- `Mint(name, description, imageURI, category, rarity, attributes)` — mint an NFT to the caller
- `ListForSale(id, price)` — list an item; price is denominated in `ugnot`
- `CancelSale(id)` — cancel a listing
- `Buy(id)` — buy an item; only direct user calls are accepted, and the attached ugnot amount is strictly validated
- `Transfer(id, to)` — transfer an item to another address
- `Withdraw(amount)` — admin withdrawal of the marketplace balance
- `Name()` / `Symbol()` / `BalanceOf(owner)` / `OwnerOf(tokenID)` / `TokenURI(id)` — GRC721 wallet discovery interface
- `TotalSupply()` / `TradeCount()` / `OwnerOfString()` / `BalanceOfString()` / `GetNFT()` / `GetAllPiped()` — read-only queries
- `Render(path)` — gnoweb page; opening the deployment URL shows the gallery

### Frontend (static site, English-only)
- Cute-style open marketplace homepage: hero section, stats, category filters, search and sorting
- Shows items minted by any creator; categories include Collectible / Game Item / Art / Avatar / Lobster Empire
- Item detail modal: attributes, owner, price, and buy / list / cancel / transfer actions
- Creation studio: drag-and-drop image upload, live preview, on-chain minting or local demo
- Adena wallet connection via `window.adena.AddEstablish` / `GetAccount` / `DoContract`
- Live chain state read over RPC `vm/qeval`, with automatic fallback to demo data
- Responsive layout for mobile devices

### Artwork
The featured collection uses 52 pre-cutout lobster PNGs from the local curated-lobster source directory (configured as `SOURCE` in `scripts/prepare_assets_premium.py`). It is only part of what the marketplace offers — other games and users can mint any collectible. All artwork and metadata are in English:

1. Reuse the existing transparent PNGs as-is, without altering the subject;
2. Add a soft macaroon-gradient background, a rounded white card and a coral border;
3. Add English rarity badges, a number ribbon and English names;
4. Export 800×800 display images and 400×400 thumbnails;
5. All 52 items have been genuinely minted on the Onyx testnet.

The originals are never modified. Regenerate with:

```bash
python scripts/prepare_assets_premium.py
```

---

## 🧱 Project structure

```
clawbay/
├── contract/                 # Original self-contained Gno realm (legacy)
│   ├── clawbay.gno
│   ├── gnomod.toml
│   └── filetests/
│       └── z_0_market_filetest.gno
├── contract721/              # First GRC721 realm (legacy, older image URI)
│   ├── clawbay721.gno
│   ├── gnomod.toml
│   └── filetests/
│       └── z_0_grc721_market_filetest.gno
├── contract721v2/            # Active GRC721 realm (public image URI)
│   ├── clawbay721.gno
│   ├── gnomod.toml
│   └── filetests/
│       └── z_0_grc721_market_filetest.gno
├── web/                      # Static frontend, deployable to /market/
│   ├── index.html
│   ├── styles.css
│   ├── config.js
│   ├── app.js
│   └── assets/lobsters/      # Lobster cards, thumbnails, meta.json / meta.js
├── scripts/
│   ├── prepare_assets_premium.py  # Batch-process the 52 English cards
│   ├── list_all.py           # Batch-listing script (legacy realm)
│   ├── mint_all.py           # Batch-minting script (legacy realm)
│   ├── mint_all_721.py       # Batch-minting script (first GRC721 realm)
│   ├── list_all_721.py       # Batch-listing script (first GRC721 realm)
│   ├── mint_all_721v2.py     # Batch-minting script (active v2 realm)
│   ├── list_all_721v2.py     # Batch-listing script (active v2 realm)
│   ├── reprice_721v2.py      # Batch-reprice script (active v2 realm)
│   ├── reprice_by_rarity.py  # Rarity-tier pricing script (active v2 realm)
│   ├── mint_list.json        # Metadata for the 52 items
│   ├── deploy.sh             # Deployment and query commands
│   ├── record_demo.js        # Early demo video recorder
│   └── record_demo_v2.js     # Full UX walkthrough recorder (metallic subtitles)
├── docs/
│   ├── clawbay-demo.mp4      # Hackathon demo video
│   ├── DORAHACKS_SUBMISSION.md
│   └── preview_home.png
├── gnowork.toml
├── LICENSE
└── README.md
```

---

## 🧪 Local tests

```bash
gno test -C contract ./...
```

Expected output: `ok . 0.9s`. The tests cover minting, listing, purchase payments, trade counting, canceling listings, transfers and balances.

---

## 🚀 Deploy to the testnet

```bash
# 1. Import the testnet wallet (never commit keys to the repo)
gnokey add clawbay --recover -home ./.tmp_keyring

# 2. Get test tokens: https://faucet.gno.land (select onyx-1)

# 3. Deploy
bash scripts/deploy.sh
```

After deployment, the package first enters the `gpao` approval queue. Once its status becomes `live`, it can be queried:

```bash
gnokey query vm/qpkgmeta_json -data "gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721v2" -remote https://rpc.onyx.testnets.gno.land:443
```

Current deployment info:

- Active GRC721 v2 realm deployment height: `1669734`, tx `ot37RITPEPBIvo08rzvs6zLrxmAjrv7mdywTJGA60kw=`
- All 52 English lobster items are minted at IDs `1`–`52`; `TotalSupply()` returns `52`. Batch-mint command: `python scripts/mint_all_721v2.py 0 52`
- 50 deployer-owned items are priced by rarity: Legendary 150 GNOT, Epic 100, Rare 60, Common 30 (`python scripts/reprice_by_rarity.py`). Two items held by a test wallet are unchanged (one unlisted, one at 10 GNOT). NFT #1 was transferred to a test wallet at tx `vBfLRO/p4eGiDMg2kWd8GkRGDw3cEqWE1OL/p7EhVQw=`.
- **TokenURI points to an old preview-host URL** (`https://clawbay-market.app.workbuddy.host/assets/lobsters/L00N.jpg?sharecode=N7JC5AOXR5`). That host is no longer reachable (HTTP 502), so Adena may show a grey placeholder for these items in the wallet NFT tab. Because a deployed Gno realm is immutable, this on-chain URI cannot be changed in place; a new realm deployment would be required to repoint it. The marketplace frontend itself is unaffected: it resolves image URIs to its own copies under `https://nomadlab.site/market/assets/lobsters/`, which are live and render correctly.
- The realm emits standard `NewToken` / `Transfer` events from `gno.land/p/nt/grc721/v0`; transfers are confirmed in the Onyx GraphQL indexer, which is how Adena discovers wallet NFTs.
- Frontend seed IDs are aligned with the on-chain IDs (`1`–`52`), so purchases from a local `file://` preview also target the correct on-chain item. Listed items show a "Buy now" button.
- Earlier realms (`.../clawbay`, `.../clawbay721`) remain deployed for reference; the frontend and all new activity use the v2 realm above.

---

## 💻 Local preview

```bash
python -m http.server 8765 --directory web
# Open http://127.0.0.1:8765/
```

The market is deployed at https://nomadlab.site/market/ as a subpage of nomadlab.site. To redeploy, upload the contents of `web/` to the `market/` directory of the static host. All images, styles and scripts use relative paths; the homepage links to it from the Blockchain eco card, the NFT project card, the Blockchain module and the footer.

---

## 🔐 Security notes

- The repository contains **no** mnemonic phrases, private keys, keyring files or hardcoded keyring passwords; `.gitignore` excludes temporary directories. Batch scripts read the keyring password from the `GNOKEY_PASSWORD` environment variable at runtime.
- `Buy` uses `unsafe.OriginSend()` and requires `cur.Previous().IsUserCall()` to prevent cross-contract calls from faking payments.
- The frontend checks that the wallet chain id is `onyx-1` before signing.
- Testnet GNOT has no real value; never use a mainnet wallet mnemonic for testing.

---

## 🏅 Judging criteria mapping

| Criterion | How this project addresses it |
| --- | --- |
| Technical quality 40% | Standard GRC721 realm with wallet-discoverable events, payment validation, filetest coverage, full Adena transaction lifecycle |
| User appeal 20% | Cute visuals, drag-and-drop upload, usable without a wallet, mobile-friendly |
| Creativity 20% | Open marketplace for all games and creators + featured Lobster Empire collection + in-game item NFTs |
| Documentation & demo 20% | This README, submission notes, demo video, screenshots and reproducible scripts |

---

## License

MIT — see [LICENSE](LICENSE). Project code and artwork are copyrighted by the author; the hackathon organizers receive permission to display them.
