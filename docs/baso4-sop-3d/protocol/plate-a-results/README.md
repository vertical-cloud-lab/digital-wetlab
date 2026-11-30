# Plate A: what the run showed, what's still unknown, and what to do next

Plate A was filled by hand on 11-16 (local time) with disposable transfer pipettes, 5 drops a well,
covered with plastic wrap, and photographed by a phone every 2 minutes for 72 h
([fill-by-hand.md](../fill-by-hand.md), [the photos](../plate-a-photos/README.md)). This folder holds the
first measurement of every well in every photo, set against each well's composition
([`hand_fill_drops.csv`](../hand_fill_drops.csv)). It was written on 11-29 for
[PR 84](https://github.com/vertical-cloud-lab/digital-wetlab/pull/84).

## What it showed

1. **The four 20 mM controls (D5, C7, G8, A9) turned white at once and stayed the whitest wells.** Tim
   saw them cloud as the strongest sulfate went in. They are already white in the 21:51 photo, taken
   minutes after the fill. In every one of the 1,376 photos through the wrap, each is brighter than the
   filled wells around it (by at least 5 L* for C7, and 8–11 L* for the others), so it stayed white
   throughout ([check of 11-30](fog_check_output.txt)).
2. **The wells with 2–4 mM of both barium and sulfate ended with a faint grey deposit.** Tim saw no
   white in them by eye on 11-20, but the 11-20 photo, taken with the wrap off, shows it. The clearest
   are **E1, F4 and G5** (4 + 4 mM, with NaCl) and **E4 and D6** (2 + 4 mM, with NaCl), all in the
   middle of the plate, where the phone sees the wells' floors. **D11** (4 + 2 mM) and **E5** (2 + 2 mM,
   no NaCl) probably have it too. E1's deposit is grainy; the others are a smooth haze. The three
   4 + 4 mM replicates agree closely: 15.0, 15.7 and 14.5 L* above the clear wells. These wells can
   make 115–230 µg of barium sulfate; the controls can make about 1,160 µg.
   - **The other 2–4 mM wells can't be read.** C2, G2, C4, B5 and B10 read within the clear wells'
     scatter, but reflections cover most of their floors in the close-ups, so a faint deposit could be
     hidden. F12, D12 and B12 read white, but they're in
     column 12, where the phone sees mostly the wells' walls, and their close-ups show reflected light
     in both photos.
3. **No well that can make 12 µg or less shows a deposit,** whatever its saturation index. That covers
   every pair with 0.2 mM or 0.02 mM of either ion, 48 of the 64 pairs, including A3, B6, B9, E3, H5
   and H6 at SI 2.2–3.4. Four of the 48 read above the clear wells' scatter:
   - F11, C12 and H12, in columns 11–12, whose close-ups show reflections;
   - D8 (+15.5), which can make only about 1 µg. Its floor looks a little lighter at the end; the cause
     isn't known.
4. **So what you could see followed how much barium sulfate a well could make, more than its
   saturation index.** Over the 64 pairs, the rank correlation of the end whiteness with the mass that
   can form is 0.53 (p = 7 × 10⁻⁶), and with SI 0.49. Among the 25 pairs at SI ≥ 2, where every well
   is well past saturation, it's 0.55 with the mass (p = 0.005) and 0.35 with SI (p = 0.09). For the
   phone, in this light, **the detection limit lies somewhere between about 12 and 110 µg a well.**
5. **Nothing grew in the photos taken through the wrap.** In each of the three runs of photos, the
   median 2–4 mM well with NaCl ended within 0.4 L* of where it started, like the NaCl blanks. Between the two
   photos without the wrap (21:51 on 11-16 and 13:51 on 11-20) they did get whiter: by 8.5 L*
   (median), against −0.4 to +1.4 L* for the other groups of wells (p = 4 × 10⁻⁵). So the deposit formed or settled
   during the 72 h, but the photos can't say when. The wrap's glare washes out many of these wells, and
   the two gaps leave 26.5 h with no photos at all.
6. **The wrap fogged over the wells without NaCl, water blanks included.** In the first run of photos
   (0–4.7 h), the 20 wells without NaCl got brighter by 3.9 L* (median); the 64 with NaCl didn't
   change (p = 7 × 10⁻⁷). The water blanks, which have no barium or sulfate, brightened by 2.7–5.6 L*
   (C6, H7, G9) and 0.8 (H2); the NaCl blanks didn't (−1.2 to +0.7). By 13:05 on 11-17 (15 h) there
   are visible drops on the wrap over H2, A6 and E5, and by the end over most of the wells without
   NaCl. A few NaCl wells got drops by the end too (F9, F10, F12, D10, B3, B5).
   - **It's the missing NaCl, not where the wells sit.** In run 1, 18 of the 20 wells without NaCl
     brightened more than the NaCl wells around them (median +4.0 L*, Wilcoxon p = 7 × 10⁻⁴). The two
     that didn't, A3 and D12, are at the plate's edges. The gap between the two groups was about
     +1.4 L* at 2 h and still growing at 4.6 h (+4.2) ([check of 11-30](fog_check_output.txt);
     [photos](#drops-on-the-wrap)).
   - **Why:** 1 M NaCl lowers water's vapour pressure by about 3 % (water activity 0.967 at 25 °C). The
     air over a well without NaCl is wetter, so the wrap reaches its dew point there first: at 22 °C,
     about 0.5 °C sooner than over a NaCl well.
   - **What it means:** those wells lose water to the wrap, and perhaps through the shared air to the
     NaCl wells. Tim saw no drop in any well's level, so the loss is small. But the fog brightens these
     wells in the photos, so a camera watching through a cover would score it as precipitate. The
     water blanks show it isn't.
7. **The barium-only wells stayed clear.** E2 (4 mM barium) and F9 (2 mM), both in 1 M NaCl, show no
   deposit, so whatever sulfate the NaCl carries didn't make visible barite.
8. **What the run showed about the method:**
   - **The fill by hand worked,** but it doubled the design's concentrations (5 drops a well instead of
     the robot's 200 µL in 20 µL steps), and the drop weighings weren't posted.
   - **The phone missed the first minutes** (it went on after the fill), and **stopped twice** (10.6 h
     and 15.9 h with no photos). **The picture jumped nine times**; the plate was registered again
     after each jump.
   - **The plastic wrap wasn't a seal,** and it reflects the room's light over a band of wells.
   - **The heater-shaker was probably switched on with the plate already on it** (about 05:00 UTC on
     11-17). Its firmware then closes the latch and shakes the plate for a few seconds. Nobody saw it
     happen.
   - **The two holders printed on the H2D were used on the deck,** and nobody reported a fit problem.
     The stocks were made by weight. But the OT-2 never ran the protocol, and on 11-17 the runner
     couldn't reach the lab network.

![End whiteness against the barium sulfate each well can make, and against the saturation index](whiteness_vs_composition.png)

*Left: each pair's whiteness on 11-20 (wrap off) against the barium sulfate it can make at
equilibrium, for 250 µL. Right: the same whiteness against the saturation index. Blue: 1 M NaCl;
orange: no NaCl; squares: the 20 mM controls. The grey band is ±2 SD of the clear wells. F12, D12 and
B12 sit in column 12, where the phone sees the wells' walls, and their close-ups show mostly reflected
light (below), so they are weak evidence either way.*

![Plate maps: what each well can make, how white it ended up, and where drops formed on the wrap](plate_maps.png)

*Left: the barium sulfate each well can make (top number mM barium, bottom mM sulfate; S or Ba: one
ion only). Middle: whiteness on 11-20. Right: drops on the wrap by 11-19 (the rise in the spread of
brightness inside each well during the last run), with the wells without NaCl marked.*

![Before and after close-ups of 24 wells, both without the wrap](before_after_wells.jpg)

*Each pair: 21:51 on 11-16, just after the fill (left), and 13:51 on 11-20 (right), both without the
wrap. E1, F4, G5, E4 and D6 gain a grey deposit, and the controls were white from the start. In C2,
B5, C4, B10, F12, B12, D12 and A6, reflections cover most of the floor in both photos.*

![Changes under the wrap within each run of photos](under_wrap_time_course.png)

*Changes in brightness within each run of photos, each run zeroed at its own start (the picture jumped
at the start of runs 2 and 3, so the runs can't be joined). Only the water blanks change, and their wells have no barium or
sulfate: it's the wrap fogging.*

<a name="drops-on-the-wrap"></a>

![Three photos through the wrap, at 4.7, 15 and 72 h, with the wells without NaCl ringed](drops_on_wrap_no_nacl.jpg)

*The wrap at 4.7 h, 15 h and 72 h. Orange rings: the 20 wells without NaCl. At 4.7 h the fog is only
measurable (about +4 L*); by 15 h a fine fog shows in several rings; by 72 h there are discs of drops in
nearly every ring, and in only a few unringed wells, mostly near F10–F12. Each photo is registered to
the 11-20 photo, and that photo's grid is carried back ([`drops_figure.py`](tools/drops_figure.py)).*

## What's still unknown

**Records that exist on paper but aren't in the repo yet.** Posting them would firm up every number
above:
- **Each well's sulfate time** (the four pass pages) and which clock it came from. Without them there is
  no induction time for any well, only "between the fill and 72 h".
- **The stock log** (every balance reading from 11-16). The real concentrations come from it; the
  analysis uses the targets.
- **The drop size.** The three 5-drop weighings were never posted. The masses here assume 50 µL a drop,
  from "7 drops fill a well", so 250 µL a well.
- **The sodium sulfate's label.** The 213 mg in the SOP is for the anhydrous salt. If the bottle is the
  decahydrate, every sulfate level was 44 % of the plan, every SI is 0.36 lower, and the masses shrink
  for the wells where sulfate is the smaller ion.
- **The barium chloride bottle:** maker, lot, purity, and whether it was caked.
- **What stopped the app** at 02:29 and 17:05 on 11-17, and whether anyone touched the plate, the phone
  or the lights during the run.

**Questions the plate can't answer:**
- **When the 2–4 mM wells clouded:** within seconds or minutes of mixing, or over hours. The photos
  can't say: those wells sit in the wrap's glare, and the deposit only shows without the wrap.
- **Whether the deposit is barite.** It's in the wells that can make the most, and not in the blanks,
  which fits, but nobody has looked at it under a microscope.
- **Whether NaCl changed anything.** The model says the wells without NaCl were more supersaturated
  (SI 4.1–4.6 against 2.6–3.2), but only 4 of the 2–4 mM wells had no NaCl, and the plate's edge
  reflections and the fog cover the difference.
- **How much water moved** from the wells without NaCl, and whether it changed their concentrations.
- **Where the detection limit really is** between 12 and 110 µg, and how it depends on the light, the
  angle and the cover.
- **The room's temperature** over the 72 h. No logger record was posted.
- **What the few seconds of shaking** at the heater-shaker's switch-on did.

## What to do next

**1. Finish plate A's record (no new experiment).** Post the pass pages, the stock log, the drop
weighings and the bottle labels, especially the sodium sulfate's. If the plate still exists, look at
E1, F4, G5, E4 and D6 under a microscope or a hand lens, and photograph them straight down with the wrap
off. Then a Claude run can redo this analysis with the real concentrations and times.

**2. Run plate A again only after fixing what hid the answer.** As a repeat it would give the same
blind spots. What to change:
- **Seal it with a clear adhesive seal**, not wrap (on the [shopping list](../../shopping-list.md)). It
  closes each well on its own, so wells can't trade water, and it lies flat, so it reflects less. It
  can still fog if the plate is warmer than the air above it, so check that in the dry run.
- **Give every well under one cover the same NaCl,** so they all have the same vapour pressure. That's
  also the swamping-electrolyte design the 11-02 plan recommends. To compare with and without NaCl,
  use separate plates, or the adhesive seal.
- **Fill it with the OT-2** ([the protocol](../README.md) is written and simulated), or with a
  calibrated pipette. Volumes are then known, and each well's start is logged to the second.
- **Start the camera before the first sulfate**, from somewhere the pipette can't reach (the lid camera
  over slot 7), with the light diffuse and the view straight down. Keep it powered, and turn off app
  timeouts and updates so there are no gaps.
- **Put the wells where they can be seen.** Three quarters of plate A's pairs could make 12 µg or less,
  below what the phone could see. Concentrate the wells between about 1 and 4 mM of each ion, where
  each well can make 50–230 µg, in replicates.

**3. Then move to the 11-02 plan's experiments,** which plate A was a rough first pass at
([first-experiments-v2](https://github.com/vertical-cloud-lab/digital-wetlab/blob/10e82b9/docs/first-experiments-v2/README.md)):
- **E0, the 24-hour monitoring plate,** to measure the detection limit properly. Plate A says the phone
  sees about 110 µg in a well but not 12 µg. A dilution series of a barium sulfate suspension, or the
  10 mM controls diluted, would pin it down for the actual camera.
- **E1, barite induction times in 1 molal NaCl at 25 °C**, many replicate wells at a few SI levels. As
  planned, E1a's wells would hold 10–109 µg. By plate A, most of that range is below what a phone at
  a slant, through a cover, can see. So E1 needs better imaging than plate A had (straight down,
  diffuse light, a clear seal, exposure and white balance locked), a plate reader, or the plan's
  fallback of 2–3 molal NaCl, which gives more solid at the same SI. The phone already had about
  200 px across a well, so it isn't the resolution.
- **E2, the same on the heater-shaker at 40, 60 and 80 °C**, to compare with He, Oddo and Tomson
  (1995). Heat makes sealing and fogging more important.

## How it was measured

- **The photos** came from the draft release `plate-a-photos` (all four zips matched their sha256 on
  11-29). Each was decoded at quarter size (864 × 1152).
- **The grid:** a plate-to-photo homography for the 11-20 photo, fitted to the centres of 44 wells
  that the 11-20 run read by eye (56 readings) ([`labelled_zooms.py`](../plate-a-photos/tools/labelled_zooms.py)). It has 2.7 px
  rms at quarter size. It also places columns 7–12 correctly ([check](grid_on_final_photo.jpg)).
- **The other photos:** the photo list's `view_jump` flags split the series into 11 segments. The first
  photo of each segment was matched to the 11-20 photo with SIFT and a RANSAC homography, and every
  photo was lined up with its segment's first photo by phase correlation (at most 2.5 px of drift).
  Every segment's overlay was checked by eye. The 21:49 photo didn't register, so the 21:51 photo,
  also without the wrap, is the "just after the fill" photo.
- **Each well's brightness** is the mean CIE L* (0–100) in a 10 px disk at its centre.
- **Whiteness at the end** is a well's L* minus what clear wells would read at that spot. That comes
  from a quadratic surface over the plate, fitted to the 25 wells that can't precipitate (blanks,
  single-ion wells and SI < 0). Those wells scatter around it by 5.4 L*.
- **Under the wrap,** each run is stitched across its own camera moves and zeroed at its start. The
  median change of the 25 clear wells is subtracted at each photo.
- **"Barium sulfate it can make"** solves (Ba − x)(SO₄ − x) = Ba·SO₄ / 10^SI with each well's own
  PHREEQC SI from `hand_fill_drops.csv`, so the NaCl's effect on solubility is included. It's for
  250 µL a well.

**Files:**
- [`plate_a_wells.csv`](plate_a_wells.csv): one row per well, with its composition, the mass it can
  make, whiteness at the start and end, and the fog and drop measures.
- [`wells_by_photo.csv.gz`](wells_by_photo.csv.gz): every well in every photo, with its L* mean,
  spread and 90th percentile, RGB, the segment and the alignment shift.
- [`fog_check_output.txt`](fog_check_output.txt): the check of 11-30, from `tools/fog_check.py`. It sets
  each well without NaCl against the NaCl wells around it, and each 20 mM control against the wells
  around it in every photo through the wrap.
- [`tools/`](tools/): `grid_final.py` (the 11-20 grid), `reg.py` and `measure.py` (registration and
  measurement), `analyze.py` (the table, the statistics and the three charts), `gallery.py` (the
  close-ups), `fog_check.py` (the check above) and `drops_figure.py` (the three ringed photos; it needs
  `20261117_022931.jpg`, `20261117_130531.jpg`, `20261119_221331.jpg` and `20261120_135140.jpg` from
  parts 1 and 4 of the release). They need opencv-python-headless, numpy, scipy, matplotlib and Pillow:

```
gh release download plate-a-photos --repo vertical-cloud-lab/digital-wetlab --dir /tmp/pa/rel
# extract the four zips into /tmp/pa/photos, then:
python tools/measure.py "/tmp/pa/photos/ot-2 experiment pics" ../plate-a-photos/photos.csv tools/final_photo_grid.json /tmp/pa/work
python tools/analyze.py /tmp/pa/work/wells_by_photo.csv ../hand_fill_drops.csv /tmp/pa/out
python tools/gallery.py "/tmp/pa/photos/ot-2 experiment pics" /tmp/pa/work/centres.json ../hand_fill_drops.csv /tmp/pa/out/plate_a_wells.csv /tmp/pa/out/before_after_wells.jpg
python tools/fog_check.py wells_by_photo.csv.gz ../hand_fill_drops.csv > fog_check_output.txt
python tools/drops_figure.py "/tmp/pa/photos/ot-2 experiment pics" tools/final_photo_grid.json ../hand_fill_drops.csv /tmp/pa/out
```

**Limits of this analysis:**
- **It's one camera, at a slant.** In columns 10–12 and along the left edge the phone sees the wells'
  walls more than their floors, so reflections dominate there.
- **The two photos without the wrap were taken from different spots,** so their comparison leans on the
  clear wells to remove the difference in light.
- **No well's time zero is known,** so nothing here is an induction time.
