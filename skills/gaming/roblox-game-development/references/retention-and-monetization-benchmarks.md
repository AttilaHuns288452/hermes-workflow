# Retention, monetization and collection benchmarks

Decisions about price, retention mechanics and launch content size, with the source of each number.
Every claim below was checked against Roblox docs, GameAnalytics' Roblox benchmark report, a USENIX
study of dark patterns in Roblox games, or named-game wikis. Where a figure has no primary source it is
marked **UNVERIFIED** and should not be quoted to the owner.

## Payer conversion — what is actually normal

| Configuration | Payer conversion | Note |
|---|---|---|
| Small game, normal band | 0.2–0.6% | the realistic launch range |
| Strong for a small game | ~1%+ | |
| Cosmetics-only catalogue, 2–3k CCU | 0.12% (0.22% during a sale) | a deliberate anti-pay-to-win game, i.e. the ceiling of a pure-cosmetic shop |
| Game averaging under 3 min per session | median ARPPU $0.48, D1 4.31% | no session length, no spending |

Consequence for planning: a cosmetic-only shop is the **weakest** common configuration. It must sit beside
something repeatable (a boost, a bundle, a convenience pass), or the store earns approximately nothing no
matter how good the art is.

## What converts, ranked

1. **Developer products** (repeatable: currency, boosts, skips) — highest ceiling, same user buys repeatedly. Roblox calls in-experience purchases its most significant revenue driver.
2. **Game passes** (permanent unlock) — best *first* purchase and identity product, weakest engine (one sale per user). Real ladders: 129–149 R$ for a utility pass, 349–399 R$ for a strong convenience pass, 799 R$ for VIP.
3. **Starter packs at 25–99 R$** — negligible revenue, disproportionate effect on payer conversion, because the first purchase is the psychological barrier. Make its effect fade in 15–30 min so it converts rather than satisfies.
4. **Subscriptions** — 0.1–0.5% of active players without a daily loop, 1–3% with one (**UNVERIFIED**, forum aggregation). Only worth adding once the game is part of a routine; use the one-off pass price to anchor it.
5. **Paid random items** — highest ARPPU, highest compliance cost. Roblox requires per-outcome odds summing to 100%, shown before purchase, plus `PolicyService` gating, and no outcome where the player simply loses their money.

Price ladder that fits all of the above: **49 / 99 / 199 / 399 / 799 R$**, where 49 matches the subscription
floor and 99–199 matches observed median transactions (~$1.13, ≈90–140 R$).

## First purchase timing

No platform dataset states the median minute of first purchase — **UNVERIFIED**, do not invent it. What is
documented and consistent across sources:

- Offer a cheap starter SKU from session one; Roblox's ranking models detect new users and surface starter packs automatically, so the product must EXIST to be shown.
- Trigger on an **event** (first pet, first journal entry, first "I can't afford this"), not a global timer. A pop-up at three minutes is the thing every developer panel calls out as spam.
- Practitioner consensus: an ask around 5 minutes in, live for the rest of session one; or "a milestone 10–20 minutes in".
- Never lead with a large SKU; a big dev product at minute two is a turnoff to a new player.

## Free levers that cost one config change

- **Managed pricing / price optimisation** runs automated price tests at least every 90 days and only applies a change that increases revenue — but it **cannot test prices hardcoded in Luau**. Keep prices in data/config, never in script literals.
- **`MarketplaceService:RankProductsAsync`** and **`RecommendTopProductsAsync`** are first-party per-user recommendations and cost nothing.
- Descriptive item titles/descriptions: Roblox runs vision-language models over image, title and description to rank products per user, so vague names lose the free slot.
- Roblox Plus subscribers get a platform-subsidised discount, so the developer's cut rises without changing the listed price.

## What actually moves retention (experiment evidence)

Roblox's own published experiment results, across many titles:

| Change | Effect |
|---|---|
| Free item granted at the end of an obby level | +12.5% playtime, +5.3% D1, no monetization loss |
| Level-based progression replacing a shop | +10% D1 |
| Difficulty tuning | +50% payer conversion, +10% session time |
| Mobile control fix | +8.2% playtime, +23% revenue |

Only ~1 in 4 experiments produces a statistically significant playtime lift, averaging ~5% — so treat any
single retention feature as a ~5% lever, never a 2x lever.

**A daily login stipend is the weakest version of the mechanic.** A developer A/B test of daily login rewards
found *no* increase in playtime per player; the listed causes are an extra dialog before play, granting for
free what players would otherwise earn, and making the game feel cheap. Daily rewards only work when they
feed gameplay (a tool, a pet, a cosmetic) and when the streak is short (5–7 days) with a forgiveness item.

The strongest documented return loop is **offline accrual with a visible pending amount at login** (crops keep
growing while away), followed by one daily objective that takes 3–8 minutes of play, a short streak with
forgiveness, and a weekly reset so D7 has its own reason.

## Retention benchmarks (2025–2026, 500+ titles with 1M+ MAU)

| Metric | Median | Top 1% |
|---|---:|---:|
| D1 | 10.3% | 22.2% |
| D7 | 1.6% | 9.1% |
| D30 | 0.5% | 4.7% |

- Median session is 9.8 minutes; median player opens a game 1.56 times a day.
- The sample excludes sub-1M-MAU games, so these medians describe games that already succeeded — beating 10.3% D1 means beating proven titles.
- Widely circulated "20% D1 good / 40% excellent" targets come from small samples of already-successful games and are inflated; third-party aggregator figures that contradict the primary dataset are marketing copy, not benchmarks (**UNVERIFIED**).
- Practical read for a small simulator: launch-acceptable D1 12–15% / D7 3–4% / D30 1%; good is top-1% territory. Pair it with average session ≥ 8 minutes.
- Discovery weights first-play bounce at **under 60 s** and 61–180 s separately, so a confusing first frame caps distribution before retention is even measured.

## Progression pacing

- First upgrade affordable in **60–90 s**; first *meaningful* multiplier at **3–5 min**; tutorial under ~60 s. "It took five minutes to afford the first upgrade" is a churn complaint in developer feedback threads.
- Cost scaling: `price(n) = base * r^n` with **r = 2.5–3.0 for the first 5–8 tiers, tapering toward 1.3–1.8** so mid-game is not a wall. Price income multipliers at ~2.5x; price capacity/convenience at ~4–8x (capacity is a permanent parallel income stream).
- A pure constant multiplier is the standard failure: too steep early or too flat late. Hybrid exponential + linear, tested numerically before shipping.
- **Prestige is optional.** Two of four reference hits ship no rebirth at all; the ones that do gate it at roughly 3 hours of play and make recovery 30–90 minutes, never a day. With median D7 at 1.6%, any ~3-hour gate is reachable only by a low single-digit percentage of installs — treat prestige as a reward for the surviving cohort, never as a D1/D7 lever. The often-quoted "90% never reach first rebirth" is a forum guess, **UNVERIFIED**.
- Gate prestige on LOCATION or a visible milestone rather than a currency number the player cannot see themselves approaching.

## Collection / catalogue size at launch

- Ship **40–60 entries**, not 200. Reference games expanded 30x after launch; the launch number is the only one that matters for scope.
- Rarity pyramid that widens toward the top, roughly: ~50% common (found in the first hour), ~30% uncommon/rare (first week), ~15% epic (first month), ~5% legendary (multi-month chase). Adopt Me's published split is 7.8% / 12.1% / 19.4% / 27.8% / 32.9% across five tiers.
- Give every entry a **first-discovery reward** so the index advances in session one.
- Add a **second axis** (a variant, mutation or golden form) so 50 entries generate hundreds of collection states without new art.
- Show undiscovered entries as a silhouette plus `??` with a progress count — what the player does not have is the motivation.
- Target: 60–70% of the launch catalogue discovered by D7; the last ~5% intentionally unresolvable inside 30 days.

## Monetization mistakes that waste the work

1. Hiding all products until a late milestone — most players never reach it and never see the store.
2. Copying a hit's price ladder without its retention; the ladder works because of session length.
3. Ignoring the free levers above.
4. Selling relief from a timer you imposed — Roblox's own guidance warns that appointment/timer mechanics are unpopular with Roblox players; sell MORE of the good loop instead.
5. Fabricated urgency (fake discounts, restarting countdowns, false stock) — explicitly prohibited, and it converts a takedown risk into a certainty.
