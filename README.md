# 🦞 ClawBay

**An open, cute NFT marketplace for games, creators and communities, running on the Gno.land Onyx testnet.**

Anyone can upload an image to mint an NFT, browse the featured Lobster Empire collection, trade in-game items and digital collectibles, and use Adena to buy, list, cancel and transfer on chain. A no-wallet demo mode lets judges and visitors try the full flow. The UI is entirely in English and the site is designed to live at `nomadlab.site/market/`.

> 项目名称不含 "Gno" 前缀，符合 Gnome Tavern Hackathon 的命名规则。

---

## 🏆 参赛信息

| 项目 | 内容 |
| --- | --- |
| 比赛 | [Gnome Tavern Hackathon \| Gno.land (DoraHacks)](https://dorahacks.io/hackathon/gnome-tavern/build) |
| 赛道 | Default Track |
| 部署链接 | https://onyx.testnets.gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay |
| 链上路径 | `gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay` |
| 网络 | Onyx 测试网，chain id `onyx-1` |
| 演示视频 | [`docs/clawbay-demo.mp4`](docs/clawbay-demo.mp4) |
| 提交说明 | [`docs/DORAHACKS_SUBMISSION.md`](docs/DORAHACKS_SUBMISSION.md) |
| 首页集成 | 作为 `nomadlab.site/market/` 子页面部署，资源全部使用相对路径 |

---

## ✨ 功能

### 链上（Gno realm）
- `Mint(name, description, imageURI, category, rarity, attributes)` — 铸造 NFT
- `ListForSale(id, price)` — 上架，价格单位为 `ugnot`
- `CancelSale(id)` — 取消上架
- `Buy(id)` — 购买；只接受直接用户调用，严格校验附带的 ugnot 金额
- `Transfer(id, to)` — 转账给其他地址
- `Withdraw(amount)` — 管理员提取市场余额
- `TotalSupply()` / `TradeCount()` / `OwnerOf()` / `BalanceOf()` / `GetAllPiped()` — 只读查询
- `Render(path)` — gnoweb 页面，部署链接打开即可看到藏品画廊

### 前端（静态站点，全英文）
- 可爱风格开放市场首页：英雄区、统计、分类筛选、搜索、排序
- 支持任意创作者铸造的藏品；分类涵盖 Collectible / Game Item / Art / Avatar / Lobster Empire
- 藏品详情弹窗：属性、持有者、价格、购买/上架/取消/转账
- 创作工坊：拖拽上传图片、实时预览、链上铸造或本地演示
- Adena 钱包连接：通过 `window.adena.AddEstablish` / `GetAccount` / `DoContract`
- 链上状态通过 RPC `vm/qeval` 实时读取，失败时自动降级到演示数据
- 移动端响应式布局

### 素材
精选系列来自 `龙虾图片/优选龙虾/去背景/` 中的 52 张已去背龙虾图，只是市场上架内容的一部分；其他游戏和用户可铸造任意藏品。全部素材与元数据均为英文：

1. 直接使用已有的透明 PNG，不改动主体；
2. 补上柔和的马卡龙渐变背景、圆角白底卡片和珊瑚色边框；
3. 加入英文稀有度徽章、编号缎带和英文名称；
4. 输出 800×800 展示图与 400×400 缩略图；
5. 52 件藏品已全部真实铸造到 Onyx 测试网。

原始图片未被修改。重新生成命令：

```bash
python scripts/prepare_assets_premium.py
```

---

## 🧱 目录结构

```
clawbay/
├── contract/                 # Gno realm
│   ├── clawbay.gno
│   ├── gnomod.toml
│   └── filetests/
│       └── z_0_market_filetest.gno
├── web/                      # 静态前端，可直接部署到 /market/
│   ├── index.html
│   ├── styles.css
│   ├── config.js
│   ├── app.js
│   └── assets/lobsters/      # 龙虾卡片图、缩略图、meta.json / meta.js
├── scripts/
│   ├── prepare_assets_premium.py  # 52 张英文素材批处理
│   ├── mint_all.py           # 批量铸造清单
│   ├── mint_list.json        # 52 件藏品元数据
│   ├── deploy.sh             # 部署与查询命令
│   └── record_demo.js        # 演示视频录制
├── docs/
│   ├── clawbay-demo.mp4      # 参赛演示视频
│   ├── DORAHACKS_SUBMISSION.md
│   └── preview_home.png
├── gnowork.toml
├── LICENSE
└── README.md
```

---

## 🧪 本地测试

```bash
gno test -C contract ./...
```

预期输出：`ok . 0.9s`。测试覆盖铸造、上架、购买支付、成交计数、取消上架、转账与余额。

---

## 🚀 部署到测试网

```bash
# 1. 导入测试网钱包（不要提交密钥到仓库）
gnokey add clawbay --recover -home ./.tmp_keyring

# 2. 领取测试币：https://faucet.gno.land （选择 onyx-1）

# 3. 部署
bash scripts/deploy.sh
```

部署后包会先进入 `gpao` 审批队列，状态变为 `live` 后即可查询：

```bash
gnokey query vm/qpkgmeta_json -data "gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay" -remote https://rpc.onyx.testnets.gno.land:443
```

当前部署信息：

- 高度：`1665837`
- 交易哈希：`W3tOC4iEYmq1m1nfvtPActEeqquWF0hgdYkH0rymZ4g=`
- 真实购买交易：`v4RVxEi2J6fhlPRIaZuIJwZ0orANoHYDZ4xfl9sgzaQ=`
- 52 件英文龙虾藏品已全部铸造，链上总供应量 `58`（含 6 件初始藏品）；批量铸造命令：`python scripts/mint_all.py 0 52`
- 51 件藏品已真实挂单（每笔 1.5 GNOT），可在市场页直接购买；批量挂单命令：`python scripts/list_all.py 1500000`。另有两件在交易测试中售出（ID 7、9），当前成交数 `TradeCount()=3`。
- 前端种子数据的 ID 与链上 ID 对齐（7–58），本地 `file://` 预览下购买也会调用正确的链上藏品；已挂单藏品显示 "Buy now"，售罄显示 "Not listed"。

---

## 💻 本地预览

```bash
python -m http.server 8765 --directory web
# 打开 http://127.0.0.1:8765/
```

部署到 `nomadlab.site` 时，把 `web/` 目录内容上传到 `market/` 目录即可。页面中的图片、样式和脚本均为相对路径。

---

## 🔐 安全说明

- 仓库中**不包含**任何助记词、私钥或密钥环文件；`.gitignore` 已排除临时目录。
- `Buy` 使用 `unsafe.OriginSend()` 并要求 `cur.Previous().IsUserCall()`，防止跨合约调用伪造付款。
- 前端在签名前检查钱包 chain id 是否为 `onyx-1`。
- 测试网 GNOT 无真实价值，请勿使用主网钱包助记词。

---

## 🏅 评分项对应

| 评审维度 | 本项目的体现 |
| --- | --- |
| 技术质量 40% | 自包含 Gno realm、支付安全校验、filetest 覆盖、Adena 交易生命周期 |
| 用户吸引力 20% | 可爱视觉、拖拽上传、无需钱包也能体验、移动端适配 |
| 创意 20% | 面向所有游戏与创作者的开放市场 + 龙虾帝国精选系列 + 游戏道具 NFT |
| 文档与演示 20% | 本 README、提交说明、演示视频、截图、可复现脚本 |

---

## License

MIT — 详见 [LICENSE](LICENSE)。项目代码与素材版权归作者所有，比赛主办方获得展示许可。
