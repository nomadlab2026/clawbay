// ClawBay frontend configuration. All paths are relative so this page can be
// dropped into https://nomadlab.site/market/ without rebuilding.
window.CLAWBAY_CONFIG = {
  CHAIN_ID: "onyx-1",
  NETWORK_NAME: "Gno.land Onyx Testnet",
  RPC: "https://rpc.onyx.testnets.gno.land",
  WEB: "https://onyx.testnets.gno.land",
  // GRC721 v2 realm: standard NewToken/Transfer events for Adena, with
  // publicly hosted TokenURI images so wallet artwork renders correctly.
  REALM: "gno.land/r/g1mm2hly28c4hej6trj9xcum2jqju8hgw5as5p7e/clawbay721v2",
  ADENA_URL: "https://www.adena.app/",
  EXPLORER: "https://gnoscan.io/tx/"
};
