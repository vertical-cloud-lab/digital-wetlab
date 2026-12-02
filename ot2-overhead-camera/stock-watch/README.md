# HQ Camera stock watch

The overhead camera rebuild (issue 92, "Rebuild the OT-2 overhead camera and network-link Pi") is
waiting on a **Raspberry Pi HQ Camera, C/CS-mount (SC1220)**. On 2026-11-12 the ME office ordered
every other part but skipped the camera, because CanaKit had sold out, and most US resellers
were still sold out on 2026-12-02. This folder checks the sellers once a day and says so on the
issue when one has it.

| File | What |
|---|---|
| [`hq_camera_watch.py`](hq_camera_watch.py) | The check. Standard library only |
| [`hq-camera-watch.yml`](hq-camera-watch.yml) | The GitHub Actions workflow that runs it every day at 15:23 UTC |

## Turning it on

The Claude GitHub app can't write workflow files, so a maintainer does this once: copy
`hq-camera-watch.yml` to `.github/workflows/hq-camera-watch.yml` on `main`. Scheduled workflows
only run from the default branch. To get the first status comment straight away rather than
the next morning, start it by hand from the Actions tab (*HQ Camera stock watch* → *Run workflow*).

## What it does each day

1. **Stops** if issue 92 is closed or has the `hq-camera-ordered` label.
2. **Looks for an order.** It searches vertical-cloud-lab's issues and PRs for comments, since
   2026-12-02 21:00 UTC, that say an HQ Camera (or SC1220) was ordered, purchased or bought, and
   skips bots, quoted text, questions, and sentences with "not", "never", "yet", "if" and
   similar. On a match it adds the `hq-camera-ordered` label, posts the sentence and a link,
   and stops. If that was a false alarm, remove the label and it carries on the next day.
3. **Reads each seller's own stock flag:** the schema.org offer on GigaParts, Adafruit, PiShop
   and Elecrow; the buy button on SparkFun (its "In stock" label is static, and the button says
   "Backorder") and CanaKit; Shopify's product JSON for Vilros, The Pi Hut and Pimoroni; Micro
   Center's ship and pickup lines; CQRobot's stock line. DigiKey, Newark, Mouser, Amazon, eBay,
   B&H and Waveshare refuse automated requests, so they aren't checked.
4. **Keeps one status comment** on issue 92 up to date with a table of every seller. Edits
   don't notify anyone.
5. **Posts a new comment** that mentions `timothy-commins` when a seller that wasn't in stock
   at the last check is in stock now, with the link and price.

Only the official C/CS-mount camera counts. The M12 version can't take the 8–50 mm C-mount
zoom lens.

## Running it by hand

```bash
GH_TOKEN=... python3 -I ot2-overhead-camera/stock-watch/hq_camera_watch.py --dry-run
```

`--dry-run` reads the sellers and the issue and prints the status comment, and any alert,
without posting. `--notify`, `--since`, `--label` and `--issue` change the defaults.

## If a seller changes its page

A seller whose page can't be read shows as `unknown` in the table with the reason, and never
triggers an alert. Fix its reader in `hq_camera_watch.py`, or drop it from `SELLERS`.
