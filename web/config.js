// ClawBay frontend configuration. All paths are relative so this page can be
// dropped into https://nomadlab.site/market/ without rebuilding.
window.CLAWBAY_CONFIG = {
  CHAIN_ID: "onyx-1",
  NETWORK_NAME: "Gno.land Onyx Testnet",
  RPC: "https://rpc.onyx.testnets.gno.land",
  WEB: "https://onyx.testnets.gno.land",
  // GRC721 realm: emits standard NewToken/Transfer events so Adena shows
  // purchased NFTs in the wallet's NFT tab.
  REALM: "gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721",
  ADENA_URL: "https://www.adena.app/",
  EXPLORER: "https://gnoscan.io/tx/"
};
