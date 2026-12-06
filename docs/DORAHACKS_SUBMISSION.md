# DoraHacks 参赛提交材料 · ClawBay

比赛：[Gnome Tavern Hackathon | Gno.land](https://dorahacks.io/hackathon/gnome-tavern/build)
提交入口：比赛页右上角 **Submit BUIDL**
截止时间：2026-12-18 01:00 UTC（DoraHacks 页面显示 UTC+1 为 02:00）

---

## 1. 基本信息

| 字段 | 建议填写内容 |
| --- | --- |
| Project name | **ClawBay** |
| Logo | `web/assets/lobsters/L001_thumb.jpg`（英文藏品 Coral Sentinel） |
| One-line description | An open, cute NFT marketplace for games, creators and communities, live on Gno.land testnet. |
| Tags | `Crypto / Web3`, `GameFi`, `NFT`, `Gno.land` |
| Public repository | `<把本地 clawbay 仓库推送到 GitHub 后粘贴链接>` |
| Deployment link | https://nomadlab.site/market/ |
| On-chain realm | https://onyx.testnets.gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721v2 |
| Demo video | `<上传 docs/clawbay-demo.mp4 到 YouTube 后粘贴链接>` |
| README | [仓库根目录 README.md](../README.md) |

> ⚠️ 项目名称不要带 "Gno" 前缀或官方误导性品牌，ClawBay 符合规则。

---

## 2. Short description（英文，可直接粘贴）

**ClawBay** is an open, cute NFT marketplace for **games, creators and communities** on the **Gno.land Onyx testnet**. Anyone can upload an image and mint an NFT, trade in-game items, digital art and collectibles, and settle every listing and purchase with ugnot. A standard GRC721 Gno realm handles minting, listings, payments and transfers; because it emits canonical `NewToken` and `Transfer` events, purchased NFTs show up in the Adena wallet's NFT tab. A fully English, responsive static frontend connects to Adena and reads live chain state through `vm/qeval`. A no-wallet demo mode lets anyone try the full flow. A featured Lobster Empire collection of 52 items showcases how a game can issue its own assets.

---

## 3. Long description（英文，可直接粘贴）

### What problem does it solve?

Game communities, creators and fan communities need a simple, playful place to turn characters, items and art into verifiable on-chain assets. Most NFT marketplaces are heavy, formal and expensive to use. ClawBay makes the experience friendly: upload your own art, choose a category, list it, and trade it with testnet GNOT — whether you are a game studio issuing items or an individual creator selling art.

### What did we build?

- **A real Gno realm** (`gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721v2`) built on the standard `gno.land/p/nt/grc721/v0` package, implementing wallet-discoverable GRC721 ownership plus a marketplace: `Mint`, `ListForSale`, `CancelSale`, `Buy`, `Transfer`, `Withdraw`, and read-only queries. `Buy` validates direct user calls and exact `ugnot` payments via `unsafe.OriginSend()`, then pays the seller with the realm banker and moves the NFT with the standard ledger so Adena indexes the transfer.
- **A curated Lobster Empire collection**: 52 pre-cutout lobster illustrations were framed on pastel cards with English names and rarity tiers, exported as web-ready images, and minted on-chain with English metadata.
- **A fully English, cute-style frontend** deployed as a live subpage at `https://nomadlab.site/market/` and linked from the homepage's Blockchain eco card, NFT project card, Blockchain module and footer. It is open to any creator: categories include Collectible, Game Item, Art, Avatar and Lobster Empire. It supports browsing, filtering, search, sorting, item detail, Adena wallet connection, on-chain minting and trading, plus a local demo mode for visitors without a wallet.
- **Tests and reproducible scripts**: `gno test` filetests cover the full trade lifecycle; Python script regenerates the assets; Playwright script records the demo video.

### How is Gno.land used?

The marketplace logic is written in Gno and deployed on Onyx testnet. The frontend reads realm state through `vm/qeval` and signs transactions through Adena's `DoContract` message (`/vm.m_call`). The realm's `Render()` function also produces a gnoweb gallery, so the deployment URL is useful even without the frontend.

### Live proof

- Active GRC721 v2 realm deployment height: `1669734`, tx `ot37RITPEPBIvo08rzvs6zLrxmAjrv7mdywTJGA60kw=`.
- 52 English lobster NFTs minted on-chain at IDs `1`–`52`; `TotalSupply()` returns `52`.
- All 52 NFTs are listed at 1.5 GNOT each (`python scripts/list_all_721v2.py 1500000`).
- NFT #1 (Coral Sentinel) was transferred to a test wallet at tx `vBfLRO/p4eGiDMg2kWd8GkRGDw3cEqWE1OL/p7EhVQw=`; `OwnerOfString("1")` returns the wallet address.
- Standard `NewToken` / `Transfer` events from `gno.land/p/nt/grc721/v0` are confirmed by the Onyx GraphQL indexer — this is how Adena discovers wallet NFTs.
- TokenURI now points to a publicly hosted image URL, so Adena renders the NFT artwork instead of a grey placeholder. Earlier realms (`.../clawbay`, `.../clawbay721`) remain live as technical references.

### Roadmap

Connect the Lobster Empire NFTs to the upcoming game as inventory assets, onboard more game studios and creators, add IPFS pinning configuration in the UI, and move to mainnet after testnet validation.

---

## 4. 提交前检查清单

| 赛事要求 | 状态 | 位置 |
| --- | --- | --- |
| Gno.land 测试网可用部署 + 链接 | ✅ | 部署链接见上 |
| 公开代码仓库 | ⬜ | 推送 `clawbay/` 到 GitHub 后填写 |
| 真实 Gno 组件（realm / package） | ✅ | `contract721v2/clawbay721.gno`（标准 GRC721，公开图片 URL） |
| README 说明项目与使用方式 | ✅ | `README.md` |
| 演示视频 | ✅ 文件 / ⬜ 公网链接 | `docs/clawbay-demo.mp4`，上传后填 YouTube 链接 |
| 简短项目描述 | ✅ | 上文 Short description |
| 项目名不含 "Gno" 前缀 | ✅ | ClawBay |

---

## 5. 发布公开仓库与视频（需本人 GitHub / YouTube 账号）

```bash
# 在 GitHub 网页端新建空仓库 clawbay（不要勾选 README / .gitignore / License），然后：
cd clawbay
git remote add origin https://github.com/<你的用户名>/clawbay.git
git branch -M main
git push -u origin main
```

把命令输出的仓库地址填入第 1 节的 `Public repository` 字段。

视频：把 `docs/clawbay-demo.mp4` 上传到 YouTube（可设为不公开列表），把视频链接填入 `Demo video` 字段。

---

## 6. 演示视频说明

文件：`docs/clawbay-demo.mp4`（约 2.1 MB，1280×800，H.264）

视频依次展示：
1. 首页与链上实时统计（52 件英文龙虾藏品、1 次真实成交）；
2. 海湾集市筛选与藏品详情弹窗；
3. 创作工坊上传图片、填写信息并铸造演示 NFT；
4. 新藏品出现在市场并可查看详情；
5. 关于页面与链上合约链接。

上传 YouTube 后在 DoraHacks 表单粘贴链接即可获得预览。

---

## 7. 评分维度对应

- **Technical quality (40%)**：标准 GRC721 realm（钱包可发现事件）、支付安全、测试覆盖、真实交易哈希。
- **User appeal (20%)**：英文可爱视觉、拖拽上传、演示模式、响应式。
- **Creativity (20%)**：面向所有游戏与创作者的开放市场 + 龙虾帝国精选系列 + 主页子页面集成。
- **Docs & demo (20%)**：README、本文档、演示视频、截图、可复现脚本。
