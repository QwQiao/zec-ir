# Protocol / roadmap — research pass 1 (2026-12-21)
Upgrade table (height, UTC block time, content):
Overwinter 347,500 2018-06-26 versioning/replay | Sapling 419,200 2018-10-29 efficient shielded | Blossom 653,600 2019-12-11 150s->75s |
Heartwood 903,000 2020-07-16 FlyClient, shielded coinbase | Canopy 1,046,400 2020-11-18 halving 1, dev fund ZIP 214 (BP7/ZF5/MG8) |
NU5 1,687,104 2022-05-31 Orchard, Halo 2 no trusted setup, Unified Addresses | NU6 2,726,400 2024-11-23 halving 2, ZCG 8 + lockbox 12 |
NU6.1 3,146,400 2025-11-24 ZIP 1016/271 coinholder fund (ZIP 255) | soft fork 3,363,426 2026-06-02 Orchard disabled | NU6.2 3,364,600 2026-06-03 Orchard circuit fix (ZIP 256/257) |
NU6.3 "Ironwood" 3,428,143 2026-07-28 new shielded pool, quantum-recoverable (ZIP 258, 2005, 2006, 318) https://z.cash/upgrade/nu6-3/ |
NU7 3,543,405 2026-11-06 02:34 UTC 25s blocks, NSM, v4/Sprout disabled (ZIP 259) https://www.theblock.co/news/defi/2026-11-06-zcashs-nu7-goes-live-435807 |
NU8 3,685,000 2026-12-17 03:33 PQ "Bonsai" transparent addresses (ZIP 273/274, SPHINCS-family, opt-in), Sapling closed to new value (ZIP 219), v7 tx (248), explicit fees (2002), ZIP 233, ZIP 1018 (ZIP 280 draft). https://www.coininsider.org/news/zcash-nu8-mainnet-post-quantum-payments/
Orchard bug: Taylor Hornby, Shielded Labs-funded audit, disclosed to ZODL 2026-05-29, public 2026-06-05. https://www.blockhead.co/2026/06/05/zcash-founder-discloses-critical-orchard-forgery-flaw-fixed-by-emergency-hard-fork/ ; Zebra 5.0.0 https://github.com/ZcashFoundation/zebra/releases/tag/v5.0.0 ; Ironwood launch https://www.theblock.co/news/ecosystems/2026-07-28-zcash-ironwood-upgrade-launching-new-shielded-pool-after-orchard-vulnerability-409934
Zooko verifiable supply snapshot 16,848,458 ZEC 2026-07-29.
Next: PQ shielded (Ironwood proof system PQ) — Jack Grigg (ZODL): Jan 2027 earliest, end Q1 2027 latest, ~10x Ironwood work https://www.tokenpost.com/news/insights/77673 ; CoinDesk staged plan https://www.coindesk.com/research/building-the-zcash-machine-tachyon-and-quantum-readiness ; no NU number.
Crosslink (Shielded Labs): no ZIP/date; M4 2026-02-10 (Tenderlink), M5 2026-04-16; incentivized Feature Net from 2026-04-15 into 2027 https://forum.zcashcommunity.com/t/shielded-labs-crosslink-deployment-updates/49706 https://shieldedlabs.net/crosslink-faq/ ; proposed 40 miners/40 stakers/20 dev fund.
ZSA (QEDIT): ZIPs 226/227/228 draft, not scheduled. https://qed-it.com/zsa-hub/
Tachyon (Sean Bowe): not activated; Valar Group RC on testnet 2026-05-22; target >50k private tx/s. https://www.coindesk.com/tech/2026/09/29/zcash-s-faster-private-payment-code-is-being-rebuilt-for-its-bigger-scaling-plan
ZIP 223 (25s->20s) draft. No NU9.
Software: zcashd halted 3,417,100 2026-07-18, final 6.20.0, archived https://zcash.github.io/zcash/user/end-of-life.html ; Zebra v8.0.1 2026-12-16; Zebra 8.0.x EOS warn h3,752,931 (~Jan 5 2027) stop h3,777,123 (~Jan 12 2027) https://github.com/ZcashFoundation/zebra/releases/tag/v8.0.0 ; Zakura (Bowe/Valar Zebra fork) 1.0 Jul 2026; Zallet beta; Zaino 0.10.1.
Wallets: Zashi renamed Zodl 2026-02-16 https://zodl.com/zashi-is-becoming-zodl/ ; Zingo; Ledger shielded Ironwood desktop 2026-09-23 https://www.ledger.com/blog-native-shielded-zcash-support ; Keystone; Edge; Unstoppable; Trezor transparent only. YWallet->Zkool (unverified).
Cross-chain: NEAR Intents main route; THORChain ZEC pool 2026-10-02; Maya.
Mining: Equihash 200,9; hashrate ~7 GSol/s Jun 2025 -> ~38 Dec 2026 (ATH). Foundry pool ~29% within a month (Mar/Apr 2026) https://cryptonews.com/news/foundry-zcash-hashrate-pool-launch/ ; Sep 2026 ViaBTC 46.8/F2Pool 19.2/Luxor 16.6 (of tracked). Cypherpunk ~13-18%; Fortitude (DCG) ~19% Nov.
