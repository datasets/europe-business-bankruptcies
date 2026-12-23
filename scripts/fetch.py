"""Download Eurostat's quarterly bankruptcy and business registration index, and its yearly numbers of bankruptcies, into archive/.
    python3 scripts/fetch.py        (standard library only)

The index comes from Eurostat's API: seasonally adjusted, 2021 = 100, all sectors (about 2.5 MB). The yearly numbers are a
spreadsheet linked from a Statistics Explained article and replaced once a year under a new address, so the link is looked up
each time; if it can't be found the archived copy is kept. Writes archive/sources.json (URL, bytes, sha256, date).
"""
import datetime, hashlib, html, json, pathlib, re, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
INDEX = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/STS_RB_Q/Q.BKRT+REG..SCA.I21.?format=SDMX-CSV"
SITE = "https://ec.europa.eu"
ARTICLE = SITE + "/eurostat/statistics-explained/index.php?title=Quarterly_registrations_of_new_businesses_and_declarations_of_bankruptcies_-_statistics"


def get(url, starts):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180) as r:
                body = r.read()
            if not body.startswith(starts):
                raise ValueError(f"not the file expected: {body[:200]!r}")
            print(f"{url}: {len(body)} bytes")
            return body
        except Exception as e:  # noqa: BLE001 - retry, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


def note(name, url, body):
    (ARCHIVE / name).write_bytes(body)
    return {"name": name, "url": url, "retrieved": datetime.date.today().isoformat(), "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


ARCHIVE.mkdir(exist_ok=True)
old = ARCHIVE / "sources.json"
files = {f["name"]: f for f in json.loads(old.read_text())["files"]} if old.exists() else {}
files["bankruptcy-index.csv"] = note("bankruptcy-index.csv", INDEX, get(INDEX, b"DATAFLOW,"))
page = get(ARTICLE, (b"<!", b"<html", b"\n", b"\r", b" ")).decode("utf-8", "replace")
links = sorted({html.unescape(u) for u in re.findall(r'href="([^"]*Annual_bankruptcies[^"]*\.xlsx)"', page)})
if len(links) == 1:
    url = links[0] if links[0].startswith("http") else SITE + links[0]
    files["annual-numbers.xlsx"] = note("annual-numbers.xlsx", url, get(url, b"PK"))
elif "annual-numbers.xlsx" in files:
    print(f"note: found {len(links)} links to the yearly numbers; keeping the archived copy")
else:
    raise SystemExit(f"fetch: expected one link to the yearly numbers, found {links}")
old.write_text(json.dumps({"userAgent": UA, "files": list(files.values())}, indent=2) + "\n")
