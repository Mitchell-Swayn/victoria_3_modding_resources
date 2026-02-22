# Trade capacity cost per good (Victoria 3)

Source: base game `game/common/goods/00_goods.txt`.

- **traded_quantity** = units of the good that 1 Trade Capacity can move per route.
- **Trade capacity per unit** = 1 ÷ traded_quantity (capacity consumed per 1 unit of the good).
- **Base cost per trade capacity** = base cost × traded_quantity (£ value of goods that 1 Trade Capacity moves at base price).

Goods with **local = yes** (services, transportation, electricity) or **tradeable = no** (gold) do not use trade capacity.

| Good | Base cost | traded_quantity | Trade capacity per unit | Base cost per trade capacity |
|------|-----------|-----------------|--------------------------|------------------------------|
| grain | 20 | 12 | 0.0833 | 240 |
| fish | 20 | 12 | 0.0833 | 240 |
| fabric | 20 | 10 | 0.1 | 200 |
| wood | 20 | 10 | 0.1 | 200 |
| groceries | 30 | 9 | 0.111 | 270 |
| clothes | 30 | 8 | 0.125 | 240 |
| furniture | 30 | 8 | 0.125 | 240 |
| meat | 30 | 8 | 0.125 | 240 |
| fruit | 30 | 8 | 0.125 | 240 |
| liquor | 30 | 8 | 0.125 | 240 |
| sugar | 30 | 8 | 0.125 | 240 |
| paper | 30 | 7 | 0.143 | 210 |
| coal | 30 | 7 | 0.143 | 210 |
| fertilizer | 30 | 7 | 0.143 | 210 |
| oil | 40 | 6 | 0.167 | 240 |
| silk | 40 | 5 | 0.2 | 200 |
| dye | 40 | 5 | 0.2 | 200 |
| iron | 40 | 5 | 0.2 | 200 |
| lead | 40 | 5 | 0.2 | 200 |
| hardwood | 40 | 5 | 0.2 | 200 |
| rubber | 40 | 5 | 0.2 | 200 |
| glass | 40 | 5 | 0.2 | 200 |
| tools | 40 | 5 | 0.2 | 200 |
| tobacco | 40 | 5 | 0.2 | 200 |
| ammunition | 50 | 5 | 0.2 | 250 |
| wine | 50 | 5 | 0.2 | 250 |
| tea | 50 | 5 | 0.2 | 250 |
| coffee | 50 | 5 | 0.2 | 250 |
| opium | 50 | 5 | 0.2 | 250 |
| sulfur | 50 | 4 | 0.25 | 200 |
| steel | 50 | 4 | 0.25 | 200 |
| merchant_marine | 50 | 4 | 0.25 | 200 |
| explosives | 50 | 4 | 0.25 | 200 |
| small_arms | 60 | 4 | 0.25 | 240 |
| luxury_clothes | 60 | 4 | 0.25 | 240 |
| luxury_furniture | 60 | 4 | 0.25 | 240 |
| engines | 60 | 4 | 0.25 | 240 |
| telephones | 70 | 4 | 0.25 | 280 |
| clippers | 60 | 3.5 | 0.286 | 210 |
| steamers | 70 | 3.5 | 0.286 | 245 |
| artillery | 70 | 3.5 | 0.286 | 245 |
| manowars | 70 | 3.5 | 0.286 | 245 |
| ironclads | 80 | 3.5 | 0.286 | 280 |
| porcelain | 70 | 3.5 | 0.286 | 245 |
| radios | 80 | 3.5 | 0.286 | 280 |
| tanks | 80 | 3 | 0.333 | 240 |
| aeroplanes | 80 | 3 | 0.333 | 240 |
| automobiles | 100 | 3 | 0.333 | 300 |
| fine_art | 200 | 1.5 | 0.667 | 300 |
| services | 30 | — | local | — |
| transportation | 30 | — | local | — |
| electricity | 30 | — | local | — |
| gold | 100 | — | not tradeable | — |

## By category (trade capacity per unit, lowest to highest)

- **Most capacity-efficient (low cost per unit):** grain, fish (0.0833); fabric, wood (0.1); groceries (0.111); clothes, furniture, meat, fruit, liquor, sugar (0.125).
- **Least capacity-efficient (high cost per unit):** fine_art (0.667); tanks, aeroplanes, automobiles (0.333); then 3.5 and 3 traded_quantity goods (0.286–0.333).

## Convoy cost multiplier

Some goods also have **convoy_cost_multiplier** (e.g. 0.25 for grain/fish, 2.0 for tanks/aeroplanes), which affects convoy usage for sea trade, not the trade capacity numbers above.
