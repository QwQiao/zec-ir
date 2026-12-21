# Tokenomics / issuance / funding — research pass 1 (2026-12-21)
Cap 21M; ZIP 218: issuance falls 0.68062995 ZEC short of cap. https://zips.z.cash/zip-0218
Supply 17,106,224 (ZecHub digest 2026-12-20 https://zechub.substack.com/p/zcash-ecosystem-digest-december-20th); node shows 17,108,463 on 12-21.
Launch 2016-10-28: 12.5 ZEC/150s block, 20k-block slow start. Blossom Dec 2019: 75s, 6.25 (ZIP 208).
Halving1 h1,046,400 2020-11-18 (Canopy) -> 3.125. Halving2 h2,726,400 2024-11-23 (NU6) -> 1.5625.
NU7 h3,543,405 2026-11-06 02:34 UTC (ZIP 259 https://zips.z.cash/zip-0259 ; coindesk research nov 2026 https://www.coindesk.com/research/zcash-monthly-state-of-encrypted-money-november-2026-edition): 75s->25s, subsidy/3 = 0.52083333, halving interval 5,040,000 blocks; ~1,800 ZEC/day unchanged.
Next halving h6,132,390 (ZIP 237 formula) -> 0.26041666; est ~late Nov 2028; supply then ~18.375M. Following ~h11,172,390 ~Nov 2032.
Inflation ~657k/yr ≈ 3.84%; ~1.9% after 2028.
v4 tx invalid at NU7 (ZIP 2003) -> 12,224 ZEC stranded in Sprout.
NSM: ZIP 235 (Final) 60% fees removed to NSM since NU7; ZIP 237 halving-preserving issuance, NSM seeded 368.58445520, reissuance from h8,939,664 (~Feb 2031) at 1375/1e10 of balance per block. ZIP 233 voluntary burn field in v7 tx (NU8). ZIP 234 not deployed. https://zips.z.cash/zip-0235 https://zips.z.cash/zip-0237 https://zips.z.cash/zip-0280
Dev funding history: Founders' Reward 20% 2016-2020; ZIP 1014 2020-11 to 2024-11: ECC 7 / ZF 5 / ZCG 8; ZIP 1015 (NU6) ZCG 8 + lockbox 12; NU6.1 2025-11-24 h3,146,400 ZIP 271 + ZIP 1016: 78,750 ZEC one-time lockbox disbursement to 2-of-3 multisig t3ev37Q2uL1sfTsiJQJiWJoFzQpDhmnUwYo (ZF, ECC, Shielded Labs) = Coinholder-Controlled Fund (CCF); 12% keeps flowing into lockbox. https://zips.z.cash/zip-0271 https://zips.z.cash/zip-1016
CCF votes quarterly; quorum 420,000 ZEC; Q1 2026 1 grant (Maya $45k); Q3 2026 17/37 approved $8.39M (https://crypto.news/zcash-price-holds-1400-as-holders-approve-8-4m-grants/); Q4 2026 vote closes 2026-12-29 20:00 UTC, 55 retroactive proposals.
NU8 ZIP 1018: ZCG 8% stream ended -> "Future Dev and Legal Defense Fund" lockbox (no disbursement mechanism) until h6,132,390; ZCG must burn 50,000 ZEC to NSM within 30d of NU8 (~2027-01-16). https://zips.z.cash/zip-1018 ; ZCG treasury 91,452.98 ZEC + ~$8.8M.
Now: 80% miners / 12% lockbox / 8% FDLDF lockbox — no org gets new issuance directly.
Shielded: 4,914,884 (28.7%) 2026-12-20; Ironwood ~90% of shielded. Trend: ~8% early 2024, ~11% early 2025, ~30% Feb-May 2026, Orchard-bug dip, peak 4,961,337 (29.21%) 2026-10-13; 4,969,824 2026-10-31; 4,875,209 (28.55%) 2026-11-30 (https://zeczcash.com/blog/zcash-shielded-pools-november-2026).
NU8 h3,685,000 2026-12-17 ~03:2x UTC: ZIP 219 no new value into Sapling; Bonsai PQ t-addrs (ZIP 273/274, unaudited); v7 tx (ZIP 248); explicit fees ZIP 2002. Coinholder poll Dec 5-8 ~1.63M ZEC, >99.5% yes. https://zechub.wiki/zcash-tech/nu8 ; Sapling ~418k->247k in 30d.
Orchard deposits restricted (ZIP 2006 turnstile). NU6.3 Ironwood h3,428,143 2026-07-28. zcashd halted 3,417,100.
Fees: ZIP 317 5,000 zat/action, min 10,000 zat; ZIP 2009 (Proposed) 1,000 zat marginal from h3,590,000 — adoption unverified.
