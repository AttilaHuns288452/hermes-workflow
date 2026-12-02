# Presenting a real product asset honestly

When the supplied 3D/model asset disagrees with the marketing claim, the decision
is a CONTENT decision, not an engineering one. Engineering's job is to establish
the facts that make the decision possible, then stop.

## Establish the facts before offering options

Any of these can be measured in a few minutes and each one changes which options
exist:

| Question | Probe | Consequence |
|---|---|---|
| Does the model contain a closed shell at all? | Hide every non-body mesh and re-render | If the shell alone renders nothing, there is no closed form to "just close" |
| Are there door/hinge components? | Grep node names for door/hinge/lid/cover; check for rotation transforms | Zero matches means the panels are the body, not moving parts |
| Do the marketing photos match the model's proportions? | Compare hero photo aspect to the export's measured bbox | A portrait photo against a landscape export is two different products on one page |
| Is the exterior textured? | Count `images` in the glTF; list material texture entries | A model with solid-colour materials only will read as CAD no matter the lighting |

Only after those are known can you name the real options. Offering "re-export it
closed" before checking whether a closed form exists wastes the owner's time.

## The three options, and what each costs the owner

1. **Re-export from source** — best fidelity, costs owner time in the authoring
tool. The only route to a photograph-style closed product shot.
2. **Present it as it is, labelled** — no new geometry, no owner time. Turns an
   awkward asset into a cutaway/exploded/technical view. Requires on-page framing
   text or it reads as broken.
3. **Model a replacement shell** — fastest to look "finished", but the exterior a
   visitor judges is then the agent's geometry, not the product. On a graded,
   defended, or client-facing project this is the option with the real cost, and
   it should be named as such rather than quietly chosen.

## The framing rule

Identical geometry reads two ways depending only on the text around it:

- unlabelled open front → "the door is broken / the model is unfinished"
- "Open view · inside the unit" + a caption naming the internal parts →
  "deliberate engineering cutaway"

If the asset cannot be closed, the minimum viable fix is the label and the
caption — not more geometry work. Do not ship the open state silently and hope
nobody notices; do not fabricate a closed state either.

## Never imply an artifact that does not exist

The same rule as store badges, applied to installers and downloads: an
"install" affordance needs a real artifact behind it. Before promising an
install path, grep the user's project dirs for a `.apk`/`.aab`/`.ipa`/release
archive. None found means the page says so plainly ("direct install, not through
an app store yet") rather than rendering a button that cannot deliver.

## Reporting back

State which option you recommend AND why, with the measurement that drove it,
then let the owner choose. "Your decision" without evidence is abdication;
picking for them without saying so is worse. When the recommendation needs no
owner action (labelling an existing asset), do it — do not ask.
