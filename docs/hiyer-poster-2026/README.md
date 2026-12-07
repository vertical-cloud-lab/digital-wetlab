# HIYER poster: barium sulfate plate A (draft)

Michael Williams's poster for the ME 497R HIYER research class ([issue 99](https://github.com/vertical-cloud-lab/digital-wetlab/issues/99)).
**[`HIYER_poster_Williams_draft.pptx`](HIYER_poster_Williams_draft.pptx)** is 26.7" × 20", the size the class
sets, with one slide. Every text box, picture and QR code on it is a separate PowerPoint object, so all of it can be
edited in PowerPoint.

![Poster preview](preview.png)

*The preview is drawn from the .pptx's own boxes, fonts and images by [`scripts/render_preview.sh`](scripts/render_preview.sh)
(headless Chrome, Liberation Sans standing in for Arial), so PowerPoint may wrap a line or two differently. Open the
.pptx to check before printing.*

## Layout

The "better poster" layout from the template Michael picked:

- **Left sidebar:** title, authors, then Intro, Methods, Results and Next steps as short bullets, logos at the foot.
- **Centre panel:** the one takeaway in plain words, the evidence (three wells just after filling and at 72 h), and a QR
  code to the full results.
- **Right column:** why it matters ($1.4B), the plate itself, the chart behind the takeaway, three more QR codes,
  references.

## The main message, and why this one

The headline is the main point the other reply on issue 99 recommends ([its figure and notes](https://github.com/vertical-cloud-lab/digital-wetlab/tree/14cd1ce/docs/hiyer-poster)),
so the two agree. Plate A ([PR 84](https://github.com/vertical-cloud-lab/digital-wetlab/pull/84)) can't give
"acceptable ranges" of composition for pipelines: it is one plate at 25 °C, filled by hand, with no time zero for
any well. What it does show ([results write-up](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-results/README.md)):

1. **Visible scale followed how much barium sulfate a well could form, not how supersaturated it was.** Every
   readable well that could form 110 µg or more showed a deposit (11 of 11; glare hides 9 more). Of the 36 readable
   wells that could form 12 µg or less, only D8 did, for no known reason. E1 (4 + 4 mM) and E3 (0.2 + 2 mM) have the
   same SI, 3.2: E1 turned grey, E3 stayed clear. So the camera's detection limit lies between 12 and 110 µg a well,
   and a clear well on this plate is not a safe composition.
2. **The photos caught deposits that were missed by eye.** The 2–4 mM wells ended with a faint grey deposit that
   Tim didn't see on 11-20, but the photos show it. The three 4 + 4 mM replicates read 15.0, 15.7 and 14.5 L* above
   clear wells.

## Where everything comes from

| On the poster | Source |
|---|---|
| Well close-ups (G8, E1, E3; F4 spare) | Cut from the original 4608 × 3456 photos `20261116_215131.jpg` (just after the fill, no cover) and `20261120_135140.jpg` (72 h, cover off), from the draft release `plate-a-photos`; both matched their sha256 in `photos.csv`. The PR 84 well grid places the wells in the 72 h photo; the first photo is matched to it with SIFT and RANSAC ([`scripts/crops.py`](scripts/crops.py)). |
| Plate photo | The 72 h photo, cropped to the plate, with the three close-up wells ringed ([`scripts/prep_assets.py`](scripts/prep_assets.py)) |
| Chart | `plate_a_wells.csv` from PR 84, drawn for print ([`scripts/chart_amount.py`](scripts/chart_amount.py)) with the same rules as the other reply's figure: "deposit" means whiteness more than 2 SD above the 25 clear wells (10.75 L*), and "glare" is the 12 wells the PR 84 write-up says reflections hide. |
| $1.4B | Figure 1 of the ACS PRF proposal ([`drafts/problem-approach-outcome-overview.png`](../../drafts/problem-approach-outcome-overview.png): "Scale precipitates cause $1.4B/year in damage"), which gives no source. An earlier draft ([`drafts/draft.tex`](../../drafts/draft.tex), line 87) attributes it to Hamza et al., *Energy & Fuels* 35, 14401–14421 (2021), [doi:10.1021/acs.energyfuels.1c02177](https://doi.org/10.1021/acs.energyfuels.1c02177), as the cost of inorganic scale. **Check the number in the paper before printing:** its abstract doesn't state it, and the proposal's bibliography entry lists the wrong authors (Crossref: Ahmed Hamza, Ibnelwaleed A. Hussein, Rem Jalab, Mohammed Saad, Mohamed Mahmoud). |
| Pipe photo | [Limescale-in-pipe.jpg](https://commons.wikimedia.org/wiki/File:Limescale-in-pipe.jpg), A. Yu. Lebedev, public domain (Wikimedia Commons). It replaces the draft's pipe photo, whose source isn't recorded (`THIRD_PARTY_ASSETS.md`). |
| Logos | From Michael's draft poster |

## QR codes

All four point at commits that already exist, so they won't move ([`assets/qr_targets.json`](assets/qr_targets.json)):

| QR | Opens |
|---|---|
| Centre: full results | [plate A results](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-results/README.md) (PR 84) |
| 3-D animated procedure | [3-D SOP with its animations](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/README.md) (PR 84) |
| Plate photo record | [plate A photos: list, previews, checks](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-photos/README.md) (PR 84) |
| Code and data | [this repository](https://github.com/vertical-cloud-lab/digital-wetlab) |

To point a code somewhere else, replace its picture in PowerPoint with a new QR code of the same size, or change
`qr_targets.json` and rebuild.

## Before printing

- Read the $1.4B figure in Hamza et al. (BYU library access), or swap in a cost figure you can cite.
- Confirm the author list and acknowledgements with Dr. Baird.
- Scan each QR code from a printed proof at full size.

## Rebuilding

Needs python-pptx, segno, Pillow, numpy, opencv-python-headless and matplotlib, and the two photos from the draft
release `plate-a-photos` (parts 1 and 4).

```
python scripts/crops.py 20261116_215131.jpg 20261120_135140.jpg final_photo_grid.json out G8,E1,E3,F4
python scripts/chart_amount.py plate_a_wells.csv assets/chart_amount_vs_si.png
python scripts/prep_assets.py 20261120_135140.jpg final_photo_grid.json <draft media folder> Limescale-in-pipe.jpg assets
python scripts/build_poster.py assets HIYER_poster_Williams_draft.pptx
scripts/render_preview.sh HIYER_poster_Williams_draft.pptx /tmp/preview preview.png
```

`final_photo_grid.json` and `plate_a_wells.csv` are in PR 84's `docs/baso4-sop-3d/protocol/plate-a-results/`.
