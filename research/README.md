# Research notes (working files, not published)

Notes from research passes. Each fact used on the site goes into data/facts.json with a source id from data/sources.json.

## Live data endpoints (tested 2026-12-21, all CORS `*`)
- CoinGecko: https://api.coingecko.com/api/v3/coins/zcash?localization=false&tickers=false&community_data=false&developer_data=false
  and /coins/zcash/market_chart?vs_currency=usd&days=365
- Zcash Explorer (own zebra node): https://mainnet.zcashexplorer.app/api/v1/{blockchain-info,pools,supply,upgrades,blocks,block/{h}}
  docs: https://mainnet.zcashexplorer.app/llms.txt ; stay < 5 req/s
- Blockchair: https://api.blockchair.com/zcash/stats (blocks_24h, tx_24h, hashrate_24h, nodes, fees)

## Chain facts read from the node, 2026-12-21 (height ~3,701,444, zebra v8.0.1)
- Upgrades + activation heights: Overwinter 347500, Sapling 419200, Blossom 653600, Heartwood 903000, Canopy 1046400,
  NU5 1687104, NU6 2726400, NU6.1 3146400, NU6.2 3364600, NU6.3 3428143, NU7 3543405, NU8 3685000
- Value pools (ZEC): transparent 12,108,376; sprout 12,224; sapling 246,240; orchard 234,391; ironwood 4,422,231;
  lockbox 84,316; fdldf 685; nsm (removed) 419.8. chainValue total 17,108,463
- Block 3,701,000 reward: subsidy 0.52083333 ZEC -> miner 0.41666668 (80%), lockbox 0.06249999 (12%),
  "Future Dev and Legal Defense Fund" 0.04166666 (8%, held in lockbox-type pool "fdldf"). fees 0.0033236, removed (burned) 60%.
- Block 3,000,000 (Jul 2025): subsidy 1.5625 -> miner 1.25, ZCG 0.125 (8%), lockbox 0.1875 (12%).
- Blockchair: ~3,420 blocks/24h (=25 s target), ~9.4k tx/24h, median fee ~$0.005, ~978 nodes.
