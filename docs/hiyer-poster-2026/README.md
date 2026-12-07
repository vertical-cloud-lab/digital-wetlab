# HIYER poster: barium sulfate plate A (draft)

Michael Williams's poster for the ME 497R HIYER research class ([issue 99](https://github.com/vertical-cloud-lab/digital-wetlab/issues/99)).
**[`HIYER_poster_Williams_draft.pptx`](HIYER_poster_Williams_draft.pptx)** is 26.7" × 20", the size the class
sets, with one slide. Every text box, picture and QR code on it is a separate PowerPoint object, so all of it can be
edited in PowerPoint.

![Poster preview](preview.png)

*The preview is drawn from the .pptx's own boxes, fonts and images by [`build/render_preview.sh`](build/render_preview.sh)
(headless Chrome, Liberation Sans standing in for Arial), so PowerPoint may wrap a line or two differently. Open the
.pptx to check before printing.*

## Layout

The "better poster" layout from the template Michael picked:

- **Left sidebar:** title, authors, then Intro, Methods, Results and Next steps as short bullets, logos at the foot.
- **Centre panel:** the one takeaway in plain words, the evidence (three wells just after filling and at 72 h), and a QR
  code to the full results.
- **Right column:** why it matters ($1.4B), the plate itself, the chart behind the second finding, three more QR
  codes, references.

## The main message, and why this one

Plate A ([PR 84](https://github.com/vertical-cloud-lab/digital-wetlab/pull/84)) can't give "acceptable ranges" of
composition for pipelines: it is one plate at 25 °C, filled by hand, with no time zero for any well. What it does
show, with replicates behind it ([results write-up](https://github.com/vertical-cloud-lab/digital-wetlab/blob/263ca34/docs/baso4-sop-3d/protocol/plate-a-results/README.md)):

1. **The photos caught a deposit that was missed by eye.** The 2–4 mM wells ended with a faint grey deposit that
   Tim didn't see on 11-20, but the photos show it. The three 4 + 4 mM replicates read 15.0, 15.7 and 14.5 L* above
   clear wells.
2. **What showed up followed how much barium sulfate a well could make, more than its saturation index.** Every
   deposit was in a well that could make 115 µg or more; no well that could make 12 µg or less showed one, even at
   SI 2.2–3.4. E1 (4 + 4 mM) and E3 (0.2 + 2 mM) sit at the same SI, 3.2: E1 turned grey, E3 stayed clear.

That is a result about **monitoring scale with a camera**, which is what the plate was run to test, and it links
to the oilfield problem through the saturation index that scale prediction relies on.

## Where everything comes from

| On the poster | Source |
|---|---|
| Well close-ups (G8, E1, E3; F4 spare) | Cut from the original 4608 × 3456 photos `20261116_215131.jpg` (just after the fill, no cover) and `20261120_135140.jpg` (72 h, cover off), from the draft release `plate-a-photos`; both matched their sha256 in `photos.csv`. The PR 84 well grid places the wells in the 72 h photo; the first photo is matched to it with SIFT and RANSAC ([`build/crops.py`](build/crops.py)). |
| Plate photo | The 72 h photo, cropped to the plate, with the three close-up wells ringed ([`build/prep_assets.py`](build/prep_assets.py)) |
| Chart | `plate_a_wells.csv` from PR 84, redrawn for print ([`build/chart.py`](build/chart.py)). ρ values are from the PR 84 write-up. |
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
python build/crops.py 20261116_215131.jpg 20261120_135140.jpg final_photo_grid.json out G8,E1,E3,F4
python build/chart.py plate_a_wells.csv assets/chart_whiteness_vs_si.png
python build/prep_assets.py 20261120_135140.jpg final_photo_grid.json <draft media folder> Limescale-in-pipe.jpg assets
python build/build_poster.py assets HIYER_poster_Williams_draft.pptx
build/render_preview.sh HIYER_poster_Williams_draft.pptx /tmp/preview preview.png
```

`final_photo_grid.json` and `plate_a_wells.csv` are in PR 84's `docs/baso4-sop-3d/protocol/plate-a-results/`.
