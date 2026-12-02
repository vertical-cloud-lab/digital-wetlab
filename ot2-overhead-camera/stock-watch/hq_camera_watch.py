#!/usr/bin/env python3
"""Daily stock check for the Raspberry Pi HQ Camera (C/CS-mount, SC1220), for issue 92.

Run once a day by hq-camera-watch.yml. Each run:

1. Stops if the issue is closed or carries the stop label (default `hq-camera-ordered`).
2. Searches the vertical-cloud-lab org for comments, since the watch started, saying an HQ
   Camera was ordered. On a hit it adds the stop label, says where in the issue, and stops.
3. Reads each seller's page and keeps one status comment on the issue up to date (edits don't
   notify anyone).
4. When a seller that wasn't in stock last time is in stock now, posts a new comment that
   @-mentions the people in --notify, with the link.

Standard library only. Needs GH_TOKEN (or GITHUB_TOKEN) with issues: write, and
GITHUB_REPOSITORY. `--dry-run` reads everything and prints what it would post.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
MARKER = "hq-camera-watch-state"
API = "https://api.github.com"

# The official camera only: C/CS-mount, SC1220 (older listings say SC0261). Not the M12 version,
# which can't take the C-mount zoom lens. Each entry: name, where it ships from, URL, how to read it.
SELLERS = [
    ("GigaParts", "US", "https://www.gigaparts.com/raspberry-pi-high-quality-camera-rpi-hq-camera.html", "jsonld"),
    ("SparkFun", "US", "https://www.sparkfun.com/raspberry-pi-hq-camera-module.html", "sparkfun"),
    ("Adafruit", "US", "https://www.adafruit.com/product/4561", "jsonld"),
    ("PiShop.us", "US", "https://www.pishop.us/product/raspberry-pi-hq-camera-cs/", "jsonld"),
    ("CanaKit", "US", "https://www.canakit.com/raspberry-pi-hq-camera.html", "canakit"),
    ("Vilros", "US", "https://vilros.com/products/official-raspberry-pi-4-hq-camera", "shopify:SC0261,SC1220"),
    ("Micro Center", "US stores", "https://www.microcenter.com/product/621303/hq-camera", "microcenter"),
    ("CQRobot", "not stated", "https://www.cqrobot.com/product/CQR-WX18038", "cqrobot"),
    ("Elecrow", "China", "https://www.elecrow.com/raspberry-pi-hq-camera-cs-mount-camera-module.html", "jsonld"),
    ("The Pi Hut", "UK", "https://thepihut.com/products/raspberry-pi-high-quality-camera-module", "shopify:SC1220"),
    ("Pimoroni", "UK", "https://shop.pimoroni.com/products/raspberry-pi-high-quality-camera", "shopify:SC1220"),
]
NOT_CHECKED = "DigiKey, Newark, Mouser, Amazon, eBay, B&H and Waveshare block automated requests, so they aren't checked"

IN, BACK, PRE, OUT, STORES, UNKNOWN = "in stock", "backorder", "pre-order", "out of stock", "in stores only", "unknown"
RANK = {IN: 0, BACK: 1, PRE: 2, STORES: 3, OUT: 4, UNKNOWN: 5}


def fetch(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9",
                                               "Accept": "text/html,application/json;q=0.9,*/*;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def visible_text(page: str) -> str:
    page = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))


def from_schema(avail: str) -> str:
    a = avail.rsplit("/", 1)[-1].lower()
    if a in ("instock", "limitedavailability", "onlineonly", "instoreonly"):
        return IN
    if a == "backorder":
        return BACK
    if a in ("preorder", "presale"):
        return PRE
    if a in ("outofstock", "soldout", "discontinued"):
        return OUT
    return UNKNOWN


def read_jsonld(page: str) -> tuple[str, str, str]:
    best = (UNKNOWN, "", "no schema.org offer on the page")
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(m.group(1))
        except ValueError:
            continue
        stack = [data]
        while stack:
            o = stack.pop()
            if isinstance(o, list):
                stack.extend(o)
            elif isinstance(o, dict):
                if "availability" in o:
                    st = from_schema(str(o["availability"]))
                    price = str(o.get("price") or o.get("lowPrice") or "")
                    cur = "$" if o.get("priceCurrency", "USD") == "USD" else str(o.get("priceCurrency", "")) + " "
                    try:
                        price = f"{cur}{float(price):.2f}" if price else ""
                    except ValueError:
                        pass
                    cand = (st, price, "")
                    if RANK[st] < RANK[best[0]]:
                        best = cand
                stack.extend(v for v in o.values() if isinstance(v, (list, dict)))
    return best


def read_sparkfun(page: str) -> tuple[str, str, str]:
    # The page's "In stock" label is static; the main buy button is what changes ("Backorder" now).
    button = re.search(r'<button[^>]*id="product-addtocart-button"[^>]*>', page)
    main = page[page.find("product-info-main"):] if "product-info-main" in page else page
    price = re.search(r'data-price-amount="([\d.]+)"', main)
    p = f"${float(price.group(1)):.2f}" if price else ""
    if not button:
        return UNKNOWN, p, "no buy button found"
    title = re.search(r'title="([^"]*)"', button.group(0))
    title = title.group(1).lower() if title else ""
    if "backorder" in title or "backorder" in button.group(0):
        return BACK, p, "orders accepted, ships when restocked"
    if "add to cart" in title:
        return IN, p, ""
    return OUT, p, f"button says '{title}'"


def read_canakit(page: str) -> tuple[str, str, str]:
    m = re.search(r'\$(\d+)<small>\.(\d+)</small>', page)
    if not m:
        return UNKNOWN, "", "no price found"
    seg, p = page[m.end(): m.end() + 1500], f"${m.group(1)}.{m.group(2)}"
    if re.search(r">\s*Sold Out\s*</button>", seg):
        return OUT, p, ""
    if "Action=AddItem" in seg:
        return IN, p, ""
    return UNKNOWN, p, "no buy button found"


def read_microcenter(page: str) -> tuple[str, str, str]:
    price = re.search(r"'productPrice'\s*:\s*'([\d.]+)'", page)
    p = f"${float(price.group(1)):.2f}" if price else ""
    text = visible_text(page)
    stores = re.findall(r"([A-Z]{2} - [A-Za-z .']+?) \(in stock\)", text)
    if "Shipping Not Available" not in text and "In Store Only" not in text:
        return IN, p, "ships"
    if stores:
        return STORES, p, f"in stock at {len(stores)} stores, pickup only: " + ", ".join(stores)
    return OUT, p, "pickup only"


def read_cqrobot(page: str) -> tuple[str, str, str]:
    text = visible_text(page)
    price = re.search(r"Brand CQRobot \$? ?(\d+) \. (\d+)", text)
    p = f"${price.group(1)}.{price.group(2)}" if price else ""
    m = re.search(r"Quantity (In Stock|Out of Stock|Sold Out|Pre-?order)", text, re.I)
    if not m:
        return UNKNOWN, p, "no stock wording found"
    word = m.group(1).lower()
    return (IN if word == "in stock" else PRE if word.startswith("pre") else OUT), p, ""


def read_shopify(url: str, skus: list[str]) -> tuple[str, str, str]:
    data = json.loads(fetch(url + ".js"))
    for v in data.get("variants", []):
        if (v.get("sku") or "").upper() in skus:
            return (IN if v.get("available") else OUT), "", f"SKU {v.get('sku')}"
    return UNKNOWN, "", "SKU not listed"


def check(name: str, where: str, url: str, how: str) -> dict:
    try:
        if how.startswith("shopify:"):
            st, price, note = read_shopify(url, how.split(":", 1)[1].split(","))
        else:
            page = fetch(url)
            st, price, note = {"jsonld": read_jsonld, "sparkfun": read_sparkfun, "canakit": read_canakit,
                               "microcenter": read_microcenter, "cqrobot": read_cqrobot}[how](page)
    except Exception as e:  # one seller failing must not stop the others
        st, price, note = UNKNOWN, "", f"couldn't read the page ({type(e).__name__}: {str(e)[:80]})"
    return {"name": name, "where": where, "url": url, "status": st, "price": price, "note": note}


# --- GitHub -------------------------------------------------------------------------------------

def gh(method: str, path: str, body: dict | None = None, params: dict | None = None):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    url = path if path.startswith("http") else API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "hq-camera-watch",
                                          "X-GitHub-Api-Version": "2022-11-28",
                                          **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        return json.loads(raw) if raw else None


def issue_comments(repo: str, number: int, since: str | None = None) -> list[dict]:
    out, page = [], 1
    while True:
        params = {"per_page": 100, "page": page, **({"since": since} if since else {})}
        batch = gh("GET", f"/repos/{repo}/issues/{number}/comments", params=params)
        out += batch
        if len(batch) < 100:
            return out
        page += 1


CAMERA = re.compile(r"\b(hq\s*cam(era)?s?|high[- ]quality\s+cam(era)?s?|sc1220|sc0261)\b", re.I)
ORDERED = re.compile(r"\b(ordered|order (was |has been )?placed|placed (an|the|a) order|purchased|bought|on order)\b", re.I)
NEGATED = re.compile(r"\b(not|never|no one|nobody|yet|still|skipped|unable|if|whether|until|once|when|before|should|could)\b|n't\b|\?", re.I)


def order_mentions(org: str, since: str) -> list[dict]:
    """Sentences by people (not bots) since `since` that say an HQ Camera was ordered."""
    q = f'org:{org} ("HQ Camera" OR "HQ cam" OR SC1220 OR "High Quality Camera") updated:>={since[:10]}'
    hits = []
    for item in gh("GET", "/search/issues", params={"q": q, "per_page": 50}).get("items", []):
        repo = item["repository_url"].split("/repos/", 1)[1]
        texts = []
        if item["created_at"] >= since and item["user"]["type"] != "Bot":
            texts.append((item["body"] or "", item["html_url"], item["user"]["login"], item["created_at"]))
        for c in issue_comments(repo, item["number"], since):
            if c["created_at"] >= since and c["user"]["type"] != "Bot" and MARKER not in (c["body"] or ""):
                texts.append((c["body"] or "", c["html_url"], c["user"]["login"], c["created_at"]))
        for body, link, who, when in texts:
            body = re.sub(r"(?m)^\s*>.*$", " ", body)  # skip quoted replies
            for s in re.split(r"(?<=[.!?])\s+|\n+", body):
                if CAMERA.search(s) and ORDERED.search(s) and not NEGATED.search(s):
                    hits.append({"link": link, "who": who, "when": when, "text": s.strip()[:240]})
                    break
    return hits


# --- Comments -----------------------------------------------------------------------------------

def status_body(rows: list[dict], now: str, label: str, notify: list[str]) -> str:
    lines = ["### HQ Camera stock watch",
             "",
             f"Checked every day for the Raspberry Pi HQ Camera, C/CS-mount (SC1220), the camera this "
             f"rebuild needs. Last check: **{now}**. This comment is edited in place; a new comment "
             f"(mentioning {', '.join('@' + n for n in notify) or 'nobody'}) is posted only when a "
             f"seller comes into stock.",
             "",
             "| Seller | Ships from | Status | Price | Note |",
             "|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: RANK[r["status"]]):
        st = f"**{r['status']}**" if r["status"] == IN else r["status"]
        lines.append(f"| [{r['name']}]({r['url']}) | {r['where']} | {st} | {r['price']} | {r['note']} |")
    lines += ["",
              f"{NOT_CHECKED}. Recheck the price and stock on the seller's page before ordering.",
              "",
              f"**To stop the watch,** add the `{label}` label to this issue. It also stops by itself "
              f"when someone writes in a vertical-cloud-lab issue or PR that an HQ Camera was ordered.",
              "",
              f"<!-- {MARKER} " + json.dumps({"in_stock": sorted(r["name"] for r in rows if r["status"] == IN),
                                             "checked": now}) + " -->"]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "vertical-cloud-lab/digital-wetlab"))
    ap.add_argument("--issue", type=int, default=92)
    ap.add_argument("--notify", nargs="*", default=["timothy-commins"], help="GitHub logins to mention on new stock")
    ap.add_argument("--since", default="2026-12-02T21:00:00Z", help="only order mentions after this count")
    ap.add_argument("--label", default="hq-camera-ordered", help="label that stops the watch")
    ap.add_argument("--dry-run", action="store_true", help="read only; print what would be posted")
    a = ap.parse_args()
    org = a.repo.split("/")[0]
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    issue = gh("GET", f"/repos/{a.repo}/issues/{a.issue}")
    if issue["state"] == "closed" or any(lb["name"] == a.label for lb in issue["labels"]):
        print(f"Stopped: issue {a.issue} is closed or has the '{a.label}' label.")
        return 0

    own = [c for c in issue_comments(a.repo, a.issue) if c["user"]["type"] == "Bot"]
    # A mention that already stopped the watch once doesn't stop it again after the label comes off.
    reported = set(re.findall(r"<!-- hq-camera-watch-stop (\S+) -->", "\n".join(c["body"] or "" for c in own)))
    try:
        hits = [h for h in order_mentions(org, a.since) if h["link"] not in reported]
    except urllib.error.URLError as e:
        print(f"Order search failed ({e}); checking stock anyway.", file=sys.stderr)
        hits = []
    if hits:
        h = hits[0]
        quote = h["text"].replace("\n", " ")
        body = (f"Stopping the HQ Camera stock watch: {h['who']} wrote on {h['when'][:10]} "
                f"([link]({h['link']})):\n\n> {quote}\n\nIf that isn't an order for this camera, remove the "
                f"`{a.label}` label and the watch picks up again the next day.\n\n"
                f"<!-- hq-camera-watch-stop {h['link']} -->")
        print(body)
        if not a.dry_run:
            gh("POST", f"/repos/{a.repo}/issues/{a.issue}/labels", {"labels": [a.label]})
            gh("POST", f"/repos/{a.repo}/issues/{a.issue}/comments", {"body": body})
        return 0

    rows = [check(*s) for s in SELLERS]
    for r in rows:
        print(f"{r['name']:<13} {r['status']:<15} {r['price']:<9} {r['note']}")

    status = None
    for c in own:
        if MARKER in (c["body"] or ""):
            status = c
    prev = None
    if status:
        m = re.search(MARKER + r" (\{.*?\}) -->", status["body"])
        prev = set(json.loads(m.group(1))["in_stock"]) if m else None

    body = status_body(rows, now, a.label, a.notify)
    new = [r for r in rows if r["status"] == IN and prev is not None and r["name"] not in prev]
    alert = None
    if new:
        alert = "\n".join([f"{' '.join('@' + n for n in a.notify)} the Raspberry Pi HQ Camera (C/CS-mount, SC1220) "
                           f"is in stock:", ""] +
                          [f"- **[{r['name']}]({r['url']})** ({r['where']}): {r['price'] or 'price not read'}"
                           + (f". {r['note']}" if r["note"] else "") for r in new] +
                          ["", "Recheck the page before ordering; it has been selling out. "
                           "Daily check by `hq-camera-watch.yml`."])
    if a.dry_run:
        print("\n--- status comment ---\n" + body + ("\n\n--- alert ---\n" + alert if alert else "\n\n(no alert)"))
        return 0
    if status:
        gh("PATCH", f"/repos/{a.repo}/issues/comments/{status['id']}", {"body": body})
    else:
        gh("POST", f"/repos/{a.repo}/issues/{a.issue}/comments", {"body": body})
    if alert:
        gh("POST", f"/repos/{a.repo}/issues/{a.issue}/comments", {"body": alert})
    return 0


if __name__ == "__main__":
    sys.exit(main())
