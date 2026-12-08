# HIYER poster: barium sulfate plate A (draft, plain-language version)

Michael Williams's poster for the ME 497R HIYER research class ([issue 99](https://github.com/vertical-cloud-lab/digital-wetlab/issues/99)).
**[`HIYER_poster_Williams_draft.pptx`](HIYER_poster_Williams_draft.pptx)** is 26.7" × 20", the size the class
sets, with one slide. Every text box, picture, QR code and chart dot on it is a separate PowerPoint object, so all of
it can be edited in PowerPoint.

![Poster preview](preview.png)

*The preview is a LibreOffice render of the .pptx itself ([`scripts/render_preview.sh`](scripts/render_preview.sh)).
LibreOffice draws Arial with Liberation Sans, which has the same character widths, so lines wrap where they will in
PowerPoint. PowerPoint spaces lines slightly further apart, so the layout leaves room for that.*

## Written for a general audience

The audience is not chemists, so on 2026-12-08 the poster was rewritten in plain words, with bigger type and the key
words in bold. The earlier, more technical draft is at
[`67afd17`](https://github.com/vertical-cloud-lab/digital-wetlab/blob/67afd17/docs/hiyer-poster-2026/HIYER_poster_Williams_draft.pptx).

| Technical term | On the poster | Why |
|---|---|---|
| scale | mineral buildup | "scale" reads as size |
| supersaturated (saturation index above 0) | overloaded: water holding more dissolved mineral than it can keep dissolved | defined in THE PROBLEM; used again in the centre |
| same saturation index (E1 and E3) | "both overloaded" | "equally overloaded, but 19× more" read as a contradiction to a first-time reader |
| well (of a 96-well plate) | tiny cup | on an oil and gas poster, "well" reads as an oil well |
| deposit detected (whiteness above the clear cups) | camera saw mineral, "seen" | one phrase for it everywhere; the opposite is always "clear" |
| detection limit | the smallest amount the camera can see | |
| 0 h / 88 h | start / end | the last photo, cover off, is from 88 h; the time-lapse ran 72 h with two gaps |
| PHREEQC | a chemistry program | named in the small print |
| OT-2 | the lab robot | |

| Text | Before | Now |
|---|---|---|
| Centre headline | 58 pt | 70 pt |
| Centre second line | 30 pt | 36 pt |
| Sidebar bullets | 20 pt | 25 pt |
| Section headings | 24 pt | 28 pt |
| Close-up labels and verdicts | 15–21 pt | 19–26 pt |
| Right-column notes | 16–17 pt | 21 pt |
| Chart text | 13.5 pt | 19–30 pt |
| QR labels, references | 13.5, 11 pt | 17, 12 pt |

Each sidebar section has three bullets of at most two lines. The log-scale chart of saturation index against the
amount each cup could form is replaced by a one-dot-per-cup chart, whose rows use the centre's words ("enough",
"a tiny amount"). The technical chart is still in the
[first reply's folder](https://github.com/vertical-cloud-lab/digital-wetlab/tree/14cd1ce/docs/hiyer-poster), in case
a judge asks about saturation index.

A second read by a fresh agent, as a non-chemist, led to these changes: a number in the centre ("35 of 36"), the
meaning of µg and of the white dashes (light reflections) next to the close-ups, "seen" under each count, larger
cup tags on the plate photo, and "cups that could make the most" in place of "the strongest mixes".

## The main message

> **The camera only saw mineral buildup in cups that could make enough of it.**
> 35 of 36 cups that could make only a tiny amount looked clear, even though chemistry said mineral could form.

From the plate A analysis on [PR 84](https://github.com/vertical-cloud-lab/digital-wetlab/pull/84)
([results write-up](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-results/README.md)):

- **11 of 11** readable cups that could form 110 µg of barium sulfate or more showed mineral in the final photo
  (88 h, cover off). Glare hides 9 more.
- **1 of 36** readable overloaded cups that could form 12 µg or less did: D8, for no known reason.
- **E1** (4 + 4 mM in 1 M NaCl) and **E3** (0.2 + 2 mM in water) have the same saturation index, 3.2. E1 could form
  227 µg, 19 times E3's 12 µg. E1 grew grey specks; E3 stayed clear.
- **No cup fell between 12 and 110 µg,** so the camera's limit is somewhere in that range. The phone took a photo
  every 2 minutes, but stopped twice, so the photos cover 46 of the first 72 hours
  ([photo record](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-photos/README.md#when-there-are-photos)).
  The poster says "1,381 photos over almost 4 days": 1,380 in the three runs and the final one at 88 h.

## Where everything comes from

| On the poster | Source |
|---|---|
| Dot chart and its counts | [`assets/plate_a_wells.csv`](assets/plate_a_wells.csv), the plate A per-well table copied unchanged from PR 84 at [`263ca34`](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-results/plate_a_wells.csv) (sha256 `709e0536…71bbb9`). [`scripts/build_poster.py`](scripts/build_poster.py) recounts it on every build, and stops if the counts no longer match the text. "Camera saw mineral": whiteness in the final photo (88 h, cover off), more than 2 SD (10.75 L*) above the 25 clear cups. Left out: the 12 cups PR 84 says glare hides, and the 25 that could form no mineral (blanks, single salts and the 9 mixes below saturation; none showed any). |
| "110 µg is about one grain of table salt" | A table-salt grain is a cube of sodium chloride (2.16 g/cm³): about 60 µg at 0.3 mm across, about 140 µg at 0.4 mm. |
| Well close-ups (G8, E1, E3; F4 spare) | Cut from the original 4608 × 3456 photos `20261116_215131.jpg` (just after the fill, no cover) and `20261120_135140.jpg` (88 h, cover off), from the draft release `plate-a-photos`; both matched their sha256 in `photos.csv`. The PR 84 well grid places the wells in the 88 h photo; the first photo is matched to it with SIFT and RANSAC ([`scripts/crops.py`](scripts/crops.py)). |
| Plate photo | The 88 h photo, cropped to the plate, with the three close-up cups ringed ([`scripts/prep_assets.py`](scripts/prep_assets.py)). The poster lays larger PowerPoint tags (G8, E3, E1) over the small ones drawn into the photo. |
| $1.4B | Figure 1 of the ACS PRF proposal ([`drafts/problem-approach-outcome-overview.png`](../../drafts/problem-approach-outcome-overview.png): "Scale precipitates cause $1.4B/year in damage"), which gives no source. An earlier draft ([`drafts/draft.tex`](../../drafts/draft.tex), line 87) attributes it to Hamza et al., *Energy & Fuels* 35, 14401–14421 (2021), [doi:10.1021/acs.energyfuels.1c02177](https://doi.org/10.1021/acs.energyfuels.1c02177), as the cost of inorganic scale. **Check the number in the paper before printing:** its abstract doesn't state it, and the proposal's bibliography entry lists the wrong authors (Crossref: Ahmed Hamza, Ibnelwaleed A. Hussein, Rem Jalab, Mohammed Saad, Mohamed Mahmoud). |
| Pipe photo | [Limescale-in-pipe.jpg](https://commons.wikimedia.org/wiki/File:Limescale-in-pipe.jpg), A. Yu. Lebedev, public domain (Wikimedia Commons). It replaces the draft's pipe photo, whose source isn't recorded (`THIRD_PARTY_ASSETS.md`). |
| Logos | From Michael's draft poster |

## QR codes

All four point at commits that already exist, so they won't move ([`assets/qr_targets.json`](assets/qr_targets.json)).
All four decode to these links from a 150 dpi render of the poster.

| QR | Opens |
|---|---|
| Centre: full results | [plate A results](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-results/README.md) (PR 84) |
| How we did it (3-D animation) | [3-D SOP with its animations](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/README.md) (PR 84) |
| Every photo | [plate A photos: list, previews, checks](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-photos/README.md) (PR 84) |
| Code and data | [this repository](https://github.com/vertical-cloud-lab/digital-wetlab) |

To point a code somewhere else, replace its picture in PowerPoint with a new QR code of the same size, or change
`qr_targets.json` and rebuild.

## Before printing

- Read the $1.4B figure in Hamza et al. (BYU library access), or swap in a cost figure you can cite.
- Confirm the author list, affiliations and acknowledgements with Dr. Baird.
- Open the .pptx in PowerPoint and check that the last sidebar bullet clears the navy logo band.
- Scan each QR code from a printed proof at full size.

## Rebuilding

Needs python-pptx, segno, Pillow, numpy, opencv-python-headless, the Liberation Sans fonts (for measuring text), and
the two photos from the draft release `plate-a-photos` (parts 1 and 4) to redo the crops. The preview needs
LibreOffice Impress and poppler-utils.

```
python scripts/crops.py 20261116_215131.jpg 20261120_135140.jpg final_photo_grid.json out G8,E1,E3,F4
python scripts/prep_assets.py 20261120_135140.jpg final_photo_grid.json <draft media folder> Limescale-in-pipe.jpg assets
python scripts/build_poster.py assets HIYER_poster_Williams_draft.pptx
scripts/render_preview.sh HIYER_poster_Williams_draft.pptx /tmp/preview preview.png
```

`final_photo_grid.json` is in PR 84's `docs/baso4-sop-3d/protocol/plate-a-results/`. Only the last two lines are
needed to change the text.
