# A main-point figure for the HIYER poster (issue 99)

Made for [issue 99](https://github.com/vertical-cloud-lab/digital-wetlab/issues/99), from the plate A
results on [PR 84](https://github.com/vertical-cloud-lab/digital-wetlab/pull/84). It puts the poster's
proposed main point in one picture: **whether a well visibly scaled followed how much barium sulfate it
could form, more than how supersaturated it was.**

![Each plate A well's saturation index against the barium sulfate it can form, coloured by whether a deposit showed](visible_vs_supersaturated.png)

## What it shows

Each marker is one well of plate A that PHREEQC puts above saturation (SI > 0), plus the four 20 mM
controls. Across: how supersaturated the well is. Up: how much barium sulfate it can form in 250 µL.
Orange: a deposit shows in the 11-20 photo, taken with the plastic wrap off.

- **All 11 readable wells that can form 110 µg or more show a deposit:** the four controls, E1, F4 and
  G5 (4 + 4 mM), E4, D6 and D11 (2 + 4 and 4 + 2 mM) and E5 (2 + 2 mM, no NaCl). Glare hides 9 more.
- **Of the 36 readable wells that can form 12 µg or less, only D8 reads above the clear wells,** and
  nothing explains it. Those 36 include A3, E3 and B6 at SI 3.2–3.4, which are more supersaturated than
  E4 and D6 (SI 2.9) yet show nothing.
- So a horizontal line (an amount) separates "seen" from "not seen", and no vertical line (a single SI)
  does. For this phone, the limit lies somewhere between 12 and 110 µg a well.

**A caption for the poster:** *Plate A after 72 h. Each marker is one well; replicates are offset
slightly sideways. Orange: a deposit is visible (whiteness more than 2 SD above the clear wells, wrap
off). Grey: glare covers the well's floor. Every readable well that can form 110 µg of barium sulfate or
more showed a deposit. Of the 36 that can form 12 µg or less, only D8 did (cause unknown), though some
sit at SI 3.2–3.4. Concentrations are the planned ones. The 9 undersaturated pairs (SI < 0) aren't
shown; none showed a deposit.*

## Where the numbers come from

- [`plate_a_wells.csv`](plate_a_wells.csv) is the plate A analysis's per-well table, copied unchanged
  from PR 84's branch at
  [`263ca34`](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-results/plate_a_wells.csv)
  (sha256 `709e0536…71bbb9`).
- **SI:** PHREEQC, pitzer.dat, 25 °C (`si_barite_pitzer_25C`).
- **What a well can form:** `baso4_can_form_ug_at_250uL`, from each well's own SI, as described in the
  [plate A README](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-results/README.md#how-it-was-measured).
- **Seen:** `whiteness_end_no_wrap` above +2 SD of the 25 clear wells (10.8 L*), the band the plate A
  analysis uses.
- **Glare, can't tell:** the 12 wells the plate A README says reflections hide: C2, G2, C4, B5, B10,
  F12, D12, B12 and A6 among the 2–4 mM wells, and F11, C12 and H12 among the rest.

Rebuild with `python make_figure.py plate_a_wells.csv .` (needs matplotlib).

## Caveats to keep on the poster

- **The concentrations are the planned ones.** The stock log and the drop weighings aren't posted, and
  a drop is taken as 50 µL. If the sodium sulfate bottle is the decahydrate, every SI is 0.36 lower.
- **One phone, at a slant, through plastic wrap** until the final photo. Glare hides 9 of the 20
  wells that can form 110 µg or more.
- **"Seen" means at 72 h.** The photos can't say when a well clouded; each well's start time is on
  paper that isn't posted yet.
- **The 12 µg / 110 µg bracket is wide.** Pinning the detection limit down is the next plate's job
  (E0 in the [11-02 plan](https://github.com/vertical-cloud-lab/digital-wetlab/blob/10e82b9/docs/first-experiments-v2/README.md)).
