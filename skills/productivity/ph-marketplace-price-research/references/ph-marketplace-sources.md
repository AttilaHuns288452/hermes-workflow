# PH marketplace sources and extraction recipes

## CanvazPC (primary for PC parts)

- Part page: `https://canvazpc.com/part/<slug>` (capacity-specific, e.g. `adata-ultimate-su650-512gb`, `hiksemi-wave-p-512gb`, `lexar-nm610pro-500gb`). Find slugs with `web_search "canvazpc <brand> <model> <capacity>"` or browse `https://canvazpc.com/category/storage`.
- Each row is `Shopee · <store> PHP <vouchered> PHP <SRP> Buy` or `Lazada · <store>` or a local shop (PC Worth, PC Express, Bermorzone, DataBlitz, Netcodex, DynaQuest). Buy links are `https://s.shopee.ph/<code>` and `https://s.lazada.com.ph/s.<code>` short links.
- Prices are voucher-applied, not sticker prices.
- Row extraction (run in `browser_exec` after `goto_url` + `wait_for_load`):

```js
(() => {
  const out = [];
  for (const tr of document.querySelectorAll('tr')) {
    const txt = (tr.innerText || '').replace(/\s+/g, ' ').trim();
    const a = tr.querySelector('a[href]');
    if (txt.includes('₱')) out.push({row: txt.slice(0, 90), href: a ? a.href : null});
  }
  return out;
})()
```

Pair per row; do not index the page's anchors separately (header/footer links come first and shift the mapping).

## Baratobot (cross-check for PC parts)

- `https://baratobot.com/c/computers/ssds` lists per-size "you pay" prices across PC Worx, DynaQuest, DSSi, Game One PH, IT World, Itech. Good second opinion on branded floor prices.

## Lazada

- Catalog search renders in the headless browser: `https://www.lazada.com.ph/catalog/?q=<url+encoded>&sort=priceasc`.
- After `wait_for_load()`, take `document.body.innerText` from the first `items found` onward. Each card is title, price, discount, sold count, reviews, location.
- **Variant trap:** the sorted price is the cheapest variant in a multi-capacity listing. A "256GB/512GB" listing at PHP 3,295 is the 256GB SKU. Only trust rows whose title names the requested capacity.
- Sorted low-to-high is dominated by no-name junk (Superheer, SomnAmbulist, Ramsta, Waludisk, HUADISK, etc.); useful for locating the junk floor, not for recommending.

## Shopee

- Direct product short links and `shopee.ph` search hit the traffic-verification page: URL becomes `shopee.ph/verify/traffic/error?...` and body reads "Page Unavailable" with a timestamp. This is a bot wall, not a dead listing. Do not retry or loop.
- Use CanvazPC's Shopee rows instead, label them as voucher-applied prices from the daily canvass, and tell the user to claim the voucher at checkout.

## Facebook Marketplace and Carousell

- `web_search` snippets return listing titles and prices without login (e.g. "512GB NVMe" at PHP 2,000-2,300 on FB Marketplace Manila; Carousell used Samsung PM9B1 / Kioxia / Intel 550 at PHP 1,500-2,800).
- Individual FB Marketplace listing pages require login; do not claim you opened them. Report the snippet range and say so.
- For used SSDs require a CrystalDiskInfo screenshot (health %, powered-on hours, TBW) and a meet-up test.

## Brand spec checks

- Before quoting warranty/TBW, `web_search "<brand> <model> warranty TBW"`. Budget branded NVMe drives are commonly 3-year / 120TBW; ADATA SU650 is 3-year / 280TBW.
