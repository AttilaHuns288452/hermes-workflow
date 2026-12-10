# Installed Submod Content Inventory

How to answer "what does this submod do?" for a MAS/DDLC install, plus the
packs already documented. Written from the live source at
`game/Submods/`, not from READMEs.

## Method

1. **Find the pack.** Folder names are mangled (`halamandra_s Ask Monika How
   She_s Feeling Submod`). Search before asking the user:

   ```bash
   find game/Submods -maxdepth 1 -iname '*<frag>*'
   ```

2. **Enumerate the events and their gates.**

   ```bash
   grep -n 'Event(' -A10 game/Submods/<Mod>/*.rpy | grep -E 'category|pool|unlocked|random|aff_range'
   ```

3. **Check whether the pack registers itself.**

   ```bash
   grep -rn 'Submod(' game/Submods/<Mod>/
   ```

   No hit means it never appears under Settings → Submods, regardless of how
   much content it adds. Do not tell the user to look there.

4. **Read each topic's whole label** before summarizing. Bulk packs often ship
   several topics with the identical placeholder body ("still working on it"),
   and a first-line grep makes those read like shipped features.

5. **Report per pack:** what it adds, the exact click path that reaches it, and
   the one caveat that changes behaviour (content warnings, unfinished topics,
   where saves land).

## Reachability rules (MAS)

| Registration | Where it actually appears |
|---|---|
| `pool=True, unlocked=True` | Talk → "Hey, Monika…" → `<category>` |
| `pool` absent | Talk → **Unseen** first time, then **Repeat conversation** |
| `pool=True, unlocked=False` | Invisible until something sets `unlocked` |
| `random=True` | Arrives unprompted; not browsable |
| Separate game database entry | Play button / `P` key, not the talk menu |

`category="Monika"` is a grouping label, not a menu path: without `pool=True`
the topic is not in that submenu at all.

## Packs documented on this install

| Pack | Adds | Reach it | Caveat |
|---|---|---|---|
| Salad7 (Ask Monika How She's Feeling) | One `mas_feeling` topic with five affection-tier answers, including a possible kiss and a late-night "go to bed" branch | No `pool`: **Unseen** first, then **Repeat conversation** | Low-affection branches are genuinely heavy (deletion-adjacent dialogue) |
| Plus Storyline | "DDLC Plus" category; MES / simulation / Plus rant topics | Talk → Hey, Monika… → DDLC Plus | 3 of 5 topics are the same unfinished placeholder |
| Project Dream | Linear Lovecraft stories (notebook-in-a-house etc.), minigames | Talk → Hey, Monika… → Lovecraft | Depends on labels in a sibling file (`Los_perros_de_Tindalos`), so removing that file breaks the story; child-in-peril, gore, slur in one incantation |
| MoSCL (Memories of Self-Care and Literature) | Large content expansion: ~170 events, new moods, songs, farewells, window reactions, basic achievements | Mostly ordinary/random topics; new moods under Talk → **I feel…**; achievements later at higher affection | Nothing visible on a fresh or low-affection save; not a linear route |
| Whiteboard | Drawable canvas: pencil, fill, eraser, palette, undo/redo | Talk → Hey, Monika… → Misc → "Can I use the whiteboard?" | Save writes `whiteboardNNNN.png` into the install root, not the save dir; closing without saving discards |

## When the user asks "what can I do now?"

Answer as **behaviour before → behaviour after**, not as a list of commits:
what used to crash, what opens now, and what to click to see it. This user asks
for the before/after explicitly and treats a file-and-label dump as non-answers.
