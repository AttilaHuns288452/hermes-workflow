# What hit Roblox games' interfaces actually do

Distilled from teardowns of 20 top experiences written from real gameplay captures
(`github.com/MarkRuiz00/RbxUiStudio`, `juegos/README.md`). Patterns, not art: copying a
hit game's layout wholesale is both a legal problem and a design dead end.

Use this when a reviewer says "looks like a prototype" or when designing any new screen.
Aim the checklist in `## The three that break first` at whatever exists today.

## The 16 conventions almost every hit shares

1. **HUD numbers have no box.** Currency = icon + big outlined number floating on the world
   (Pet Sim 99, Grow a Garden, Steal a Brainrot, Blox Fruits). Panels are for windows, never
   for the always-on HUD.
2. **One home edge for menus.** Left column, bottom-centre bar, or right column. Pick one and
   never scatter buttons.
3. **Top-centre is "where am I / how long".** Teleport tabs (Grow a Garden `SEEDS · GARDEN ·
   SELL`), round timers, day counters.
4. **Bottom-centre belongs to the hotbar.** Leave that strip free (default backpack or a
   custom numbered bar).
5. **Close is red and top-right.** Square in stud games, rounded square in simulators, a heart
   in Dress to Impress — always red-ish, always top-right.
6. **Window titles are loud**, often with an icon overlapping the frame edge. Exclamation marks
   are normal in kid-facing games.
7. **The same rarity ladder everywhere**: Common grey → Uncommon green → Rare blue → Epic
   purple → Legendary gold → Mythic pink/red → Divine/Secret special. Players read colour
   before they read text.
8. **Robux buttons are green with the Robux glyph**, frequently with a gift button beside them.
9. **Anchor prices**: strikethrough "was", `GOOD VALUE / BEST DEAL!` tags, `% OFF`, per-item luck
   percentages in packs.
10. **Timers create urgency.** Every shop screen carries at least one clock (restock countdown,
    offer expiry, "next reward in 05m 30s").
11. **Red count badges** on menu buttons pull players toward new things.
12. **Undiscovered = silhouette + "??"** with a progress count (`162/284`), never an empty slot.
13. **Show the key.** PC prints keybinds on buttons (`[B]`); touch turns the same action into a
    big round button on the right.
14. **Feedback is text in the world**: floating `+60xp`, rarity-coloured pickups, short banners
    that vanish in seconds.
15. **Info lives where it belongs.** Prices, rates and timers go on BillboardGuis above the
    object so the screen stays clean.
16. **Colour marks a DESTINATION, at low saturation — it is not a button fill.** Grow a Garden
    and Blade Ball both tint a window's header, badge and tab with that window's hue, and keep
    the button grid itself calm. Distinguish the two roles before applying this: a saturated
    fill on every button in a grid is a paint chart, not wayfinding (see `## One accent`, below).

## Rarity ladder starting point

| Tier | Hex |
|---|---|
| Common | `#B9C0CC` |
| Uncommon | `#5BD15B` |
| Rare | `#3BA1FF` |
| Epic | `#B04BFF` |
| Legendary | `#FFB020` |
| Mythic | `#FF3B6B` |
| Divine / Secret | special (gradient) |

## The three that break first

These are the cheapest to fix and the most damaging when wrong. Check them before restyling
anything else.

1. **A box behind the HUD number.** `panel.BackgroundTransparency = 1` alone removes most of
   the "form" feel. Then: display font, `TextSize` ~34, dark outline
   (`TextStrokeTransparency` ~0.35), currency glyph beside it. Keep the level/status line
   small and white-on-world underneath — not a second card.
2. **A green or grey close button.** Close is the one control users look for first. Red,
   square-ish, top-right of the card, `X` glyph.
3. **A grid of buttons in eleven saturated colours.** Colour is a wayfinding channel, so it
   belongs on the DESTINATION cues — a window header, a tab, a badge — not as the fill of every
   button in one grid. Eleven equal-weight buttons in eleven hues leaves the primary action with
   no visual priority and reads to a reviewer as a paint chart. One calm surface for the
   destinations, one accent for the thing you want tapped.

## One accent (the palette rule that wins over colour-coding)

Six tokens, one job each. The discipline is that only ONE of them is saturated, and it belongs
to the primary action only:

| Token | Role | Constraint |
|---|---|---|
| ink (near-black, slight hue bias) | text stroke, 1px borders | strokes sit *in* the world rather than on it |
| paper (warm off-white) | panel fill, text on dark | panels are paper, not chrome |
| accent (amber/orange) | **primary action only** | never the ground colour |
| secondary (blue/teal) | info, currency, links | complements the accent in VALUE, so it survives colour-blind simulation |
| success (green) | checkmarks, "grown" states | deliberately NOT a button fill — it is the colour already saturating the world |
| alert (red) | close, destructive, sold-out | close-is-red is a separate, older convention |

**The primary-action colour must not be the ground colour.** A green button on green grass is
the specific failure this rule exists to prevent: a fresh palette that reuses the terrain hue
for the buy/plant/claim button makes the most important control the least visible, and the
mistake survives review because the hex looks reasonable in isolation. Pick the accent by
asking what the world already owns.

Reject gradient buttons and a third accent. The reference games keep everything but their two
team colours monochrome.

## Contrast is a number, and the palette must be gated on it

"Secondary text is at least the mid tone" is not a rule a build can enforce — it is an adjective, and a
palette that satisfies it can still put a gold label at 3.0:1 on a recessed row and the success green at
2.8:1 on its own tint. Write the floor as a RATIO (4.5:1 for anything read as text), implement it as a
script that reads the palette straight out of the theme module (plain RGB number tables, since Config is
pure data), computes the WCAG ratios, and exits non-zero below the bar — so a later retint cannot quietly
regress it and the one-line command ships in the project docs.

Two modelling rules keep the check honest, and both were needed on the first run:

- A token used as a FILL that carries paper text is judged by paper-on-fill, not by its own contrast
  against the panel. Judging it both ways flags three correct tokens as broken.
- A token that is never used as text — a deliberate pure-black scrim, the rarity ladder, which is DATA and
  is supposed to be loud — is excluded rather than darkened to satisfy a rule it does not serve. An
  over-strict check that cries about the fills teaches everyone to ignore the check, which is worse than
  having none.

Then fix the real failures by moving VALUE, not hue: darkening the brand green to `(78,92,58)` kept its
hue and red channel and took paper-on-fill from 3.62:1 to 6.38:1, where a 32% uniform darkening would
have turned the brand colour into a different colour.

## Mobile floor: author at 82, not 64

The tap-target minimum is a rendered size, and a design-space number shrinks with the viewport.
Authoring controls at the conventional 64px lands at ~34.7px on an 844x390 phone — under the
44px floor — so controls are authored at **82px** to land at ~44.4px. Same arithmetic for type:
a 17px floor lands at ~9.2px on that phone, which is the smallest legible step; a 13-15px body
size is unreadable there.

Use `AutomaticSize` rather than `TextScaled` on labels. `TextScaled` silently ignores the
player's `PreferredTextSize` accessibility setting — the text stops responding to the OS-level
preference and the label is the wrong size for exactly the users who changed it.

- Steal the **placement and hierarchy** (where the number sits, how loud the title is), never
  the art, mascots or names.
- One convention per pass, verified from a live capture. These are visual claims; a diff proves
  nothing.
- Convention 1 and 5 alone move an independent reviewer's score more than any amount of
  corner-radius tuning — they are structural, not cosmetic.
- When a screen is already shipped, diff it against this list and rank what is missing by
  first-five-minutes damage, not by how fun it is to restyle.
