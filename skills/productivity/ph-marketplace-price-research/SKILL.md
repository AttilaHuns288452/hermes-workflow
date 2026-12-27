---
name: ph-marketplace-price-research
description: "Use when price-hunting in PH marketplaces. Find best value."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [Shopping, PriceResearch, Philippines, Shopee, Lazada, Hardware]
    related_skills: [scraping-bot-walled-sites, shop]
---

# PH marketplace price research

## When to Use

Use when the user asks for the best price or best value on a product in the Philippine market, or names Shopee, Lazada, Facebook Marketplace, Carousell, or local PC shops as sources. For "best price for value X" requests from a Philippine buyer (PHP): Shopee, Lazada, Facebook Marketplace, Carousell, and local shops. Applies to hardware (SSDs, RAM, GPUs) and any consumer product.

## Procedure

1. **Fix the spec before pricing.** If the product has a fit/compatibility dimension (slot, size, wattage, capacity), state it and make the recommendation conditional on the user's device (e.g. M.2 2280 NVMe vs 2.5" SATA vs M.2 2242/2230). Close by asking for the device model so fit can be confirmed.
2. **Aggregators first, marketplaces second.** For PC parts, start with CanvazPC part pages (daily Shopee/Lazada/local-shop canvass, capacity-specific) and Baratobot (per-size price comparison). They carry the direct store buy links and bypass the Shopee bot wall. Recipe + extraction snippet: `references/ph-marketplace-sources.md`.
3. **Lazada live browse** works in the headless browser via `https://www.lazada.com.ph/catalog/?q=<query>&sort=priceasc`, then read `document.body.innerText` from "items found". Use it to see the junk floor and confirm branded prices. Trust only rows whose title states the exact capacity: sorted-by-price shows the cheapest VARIANT of a multi-capacity listing (a "256GB/512GB" listing displays its 256GB price).
4. **Shopee directly** returns its traffic-verification page ("Page Unavailable", `/verify/traffic`) in the headless browser. Do not retry or hunt for a bypass; take Shopee prices from CanvazPC's Shopee rows, label them as voucher-applied, and tell the user to claim the voucher at checkout.
5. **Used route** (FB Marketplace, Carousell): `web_search` snippets give titles and prices without login; listing pages require login, so report the snippet range and say so. For drives, require a CrystalDiskInfo screenshot: health >= 90%, powered-on hours, TBW.
6. **Filter junk from value.** On Lazada/Shopee sorted low-to-high, no-name listings at 15-25% of the branded price are fake-capacity/unreliable (Superheer, SomnAmbulist, Ramsta, Waludisk, HUADISK, etc.). State the branded floor (e.g. SATA ~PHP 3.8k, NVMe ~PHP 4.8k for 500-512GB) and exclude junk from the recommendation. "Value" = best price among branded, warrantied drives, not the cheapest listing.
7. **Compute price per GB** (1000-based) with the terminal/python, not in your head. A 1TB drive is often cheaper per GB than the 512GB (SU650 512GB ~PHP 3,813 = PHP 7.45/GB vs 1TB ~PHP 6,586 = PHP 6.43/GB), so include a one-line "if you can stretch" option.
8. **Confirm specs/warranty before quoting them** with `web_search "<model> warranty TBW"` (branded budget drives are typically 3yr / 120TBW; ADATA SU650 is 280TBW).

## Output shape (what the user wants)

- Verdict first: one named pick per connector/type (e.g. NVMe pick, SATA pick), plus the "best value if you can stretch" 1TB line.
- Compact markdown table per type: drive, size, price + PHP/GB, store, direct Shopee/Lazada buy link.
- Used-marketplace paragraph with the snippet price range and the health-check requirement.
- "Avoid" line naming the junk floor and the price band below it.
- Close with the compatibility question ("tell me your laptop model and I'll tell you which fits").
- Run `date` and stamp the answer "prices checked <date>". Prices are vouchered and change daily.
- Plain English, no em dashes, no fabricated live-check claims: say when a price came from an aggregator rather than a page you opened.

## Pitfalls

- **CanvazPC store-to-link pairing:** extract each `tr` row's text and its own anchor (`tr.querySelector('a[href]').href`); indexing the page's anchors separately loses the store association because header/footer links come first.
- **`browser_exec` IIFEs:** write `(() => { ...; return x; })()`; a malformed arrow wrapper throws `SyntaxError: Unexpected token ')'` and the call returns exit_code 1.
- **Don't present voucher prices as sticker prices.** CanvazPC prices are voucher-applied (it shows price and SRP); say so.
- **Don't present an aggregator figure as a direct Shopee check.** The Shopee traffic wall is expected; name the source honestly.
- **Branded listings with variants:** cheapest row under a brand query may still be the smaller capacity. Verify the capacity in the title or use the capacity-specific part page.

## References

- `references/ph-marketplace-sources.md`: sources, URLs, extraction recipes, bot-wall notes.
- `references/laptop-ssd.md`: laptop SSD compatibility, value structure, branded picks, used-drive checks.
