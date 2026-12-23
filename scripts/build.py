"""Build data/*.csv from Eurostat's bankruptcy and business registration index and its yearly numbers of bankruptcies.
    python3 scripts/build.py        (standard library only)

european-union.csv  the EU and the euro area by quarter, all sectors together
countries.csv       each country by quarter, all sectors together
sectors.csv         the EU and each country by quarter and sector
summary.csv         one row per country: the latest four quarters against 2019
annual-numbers.csv  how many bankruptcies each country had, by year

Eurostat's index sets 2021 to 100. The *_vs_2019 columns set the average of 2019 to 100 instead. Stops if columns,
units, sectors, flags or the list of countries change, a key repeats, a quarter is missing from the EU series, or
there are fewer figures than before.
"""
import csv, pathlib, re, statistics, xml.etree.ElementTree as ET, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
HEADER = ["DATAFLOW", "LAST UPDATE", "freq", "indic_bt", "nace_r2", "s_adj", "unit", "geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG", "CONF_STATUS"]
AREAS = {"EU27_2020": "European Union (27 countries)", "EA21": "Euro area (21 countries)"}
LEFT_OUT = {"EA19", "EA20",  # the euro area before Croatia and Bulgaria joined
            "RS"}            # Serbia: one quarter only, the rest confidential
TOTAL = "B-S_X_O_S94"
SECTORS = {"B-E": "Industry", "F": "Construction", "G": "Trade", "H": "Transport", "I": "Hotels and restaurants",
           "J": "Information and communication", "K-N": "Finance, property and business services",
           "P-S_X_S94": "Education, health, arts and other services"}
FLAGS = {"b": "break in series", "e": "estimated", "p": "provisional", "u": "low reliability", "i": "adjusted or filled in by Eurostat"}
KINDS = ["BKRT", "REG"]
MIN_FIGURES = 26900


def stop(msg):
    raise SystemExit(f"build: {msg}")


def write(name, header, rows):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"data/{name}: {len(rows)} rows")


with open(ROOT / "scripts" / "countries.csv", newline="", encoding="utf-8") as f:
    countries = {r["eurostat_code"]: r for r in csv.DictReader(f)}

val, flag, seen, areas = {}, {}, set(), set()
with open(ROOT / "archive" / "bankruptcy-index.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    if reader.fieldnames != HEADER:
        stop(f"columns changed: {reader.fieldnames}")
    for r in reader:
        if (r["freq"], r["s_adj"], r["unit"]) != ("Q", "SCA", "I21") or r["indic_bt"] not in KINDS or r["nace_r2"] not in {TOTAL, *SECTORS}:
            stop(f"unexpected row: {r}")
        if set(r["OBS_FLAG"]) - set(FLAGS) or r["CONF_STATUS"] not in ("", "C", "N") or not re.fullmatch(r"20\d\d-Q[1-4]", r["TIME_PERIOD"]):
            stop(f"unknown flag or period: {r}")
        k = (r["indic_bt"], r["nace_r2"], r["geo"], r["TIME_PERIOD"])
        if k in seen:
            stop(f"repeated key {k}")
        seen.add(k)
        areas.add(r["geo"])
        if r["OBS_VALUE"]:
            if float(r["OBS_VALUE"]) < 0:
                stop(f"negative index: {r}")
            val[k], flag[k] = float(r["OBS_VALUE"]), r["OBS_FLAG"]
if areas != set(countries) | set(AREAS) | LEFT_OUT:
    stop(f"list of countries changed: {sorted(areas ^ (set(countries) | set(AREAS) | LEFT_OUT))}")
if len(val) < MIN_FIGURES:
    stop(f"only {len(val)} figures, expected at least {MIN_FIGURES}")
eu = sorted(q for k, s, g, q in val if (k, s, g) == ("BKRT", TOTAL, "EU27_2020"))
last = eu[-1]
if eu != [f"{y}-Q{n}" for y in range(2015, 2100) for n in range(1, 5) if f"{y}-Q{n}" <= last]:
    stop("the EU series has gaps")
# An index that is zero in every quarter says nothing (Albania's bankruptcies): leave it blank
for k, s, g in {x[:3] for x in val}:
    keys = [x for x in val if x[:3] == (k, s, g)] if (k, g) == ("BKRT", "AL") else []
    if keys and not any(val[x] for x in keys):
        for x in keys:
            del val[x], flag[x]


def base(kind, sector, g):
    v = [val.get((kind, sector, g, f"2019-Q{n}")) for n in range(1, 5)]
    return statistics.mean(v) if None not in v and min(v) > 0 else None


def cells(sector, g, q):
    """date, then index, against 2019 and status for bankruptcies and for registrations; None if neither has a figure"""
    out = []
    for kind in KINDS:
        v, b = val.get((kind, sector, g, q)), BASE[kind, sector, g]
        out += ["" if v is None else f"{v:g}", "" if v is None or not b else f"{100 * v / b:.1f}"]
    if not any(out):
        return None
    status = ["; ".join(FLAGS[c] for c in flag.get((kind, sector, g, q), "")) for kind in KINDS]
    return [q, f"{q[:4]}-{3 * int(q[-1]) - 2:02d}-01"] + out + status


BASE = {(k, s, g): base(k, s, g) for k in KINDS for s in [TOTAL, *SECTORS] for g in [*countries, *AREAS]}
COLS = ["quarter", "quarter_start", "bankruptcies_index", "bankruptcies_vs_2019", "registrations_index", "registrations_vs_2019",
        "bankruptcies_status", "registrations_status"]
who = lambda g: [countries[g]["country"], countries[g]["iso2"], countries[g]["iso3"], countries[g]["eu_member"]]
write("european-union.csv", ["area"] + COLS, [[AREAS[g]] + c for g in AREAS for q in eu if (c := cells(TOTAL, g, q))])
write("countries.csv", ["country", "iso2", "iso3", "eu_member"] + COLS, [who(g) + c for g in countries for q in eu if (c := cells(TOTAL, g, q))])
write("sectors.csv", ["area", "area_type", "iso3", "sector"] + COLS,
      [[AREAS[g] if g in AREAS else countries[g]["country"], "group" if g in AREAS else "country", "" if g in AREAS else countries[g]["iso3"], SECTORS[s]] + c
       for g in [*AREAS, *countries] for s in SECTORS for q in eu if (c := cells(s, g, q))])

# Yearly numbers: first sheet, a row of years, then one row per country; ":" means no figure
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
with zipfile.ZipFile(ROOT / "archive" / "annual-numbers.xlsx") as z:
    text = ["".join(t.text or "" for t in s.iter(N + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    sheet = [{re.match("[A-Z]+", c.get("r")).group(): (text[int(c.find(N + "v").text)].strip() if c.get("t") == "s" else c.find(N + "v").text)
              for c in row if c.find(N + "v") is not None} for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(N + "row")]
code = {c["country"]: g for g, c in countries.items()}
heads = [r for r in sheet if re.fullmatch(r"20\d\d", r.get("B", "")) and re.fullmatch(r"20\d\d", r.get("C", ""))]
if len(heads) != 1:
    stop("yearly numbers: no single row of years")
years = {c: int(y) for c, y in heads[0].items() if re.fullmatch(r"20\d\d", y)}
number = {}
for r in sheet[sheet.index(heads[0]) + 1:]:
    name = r.get("A", "")
    if name in code:
        for c, y in years.items():
            if (v := r.get(c, ":")) != ":":
                number[code[name], y] = int(float(v))
    elif any(c in r for c in years):
        stop(f"yearly numbers: unknown country {name!r}")
if len(number) < 250 or sorted(years.values()) != list(range(2015, max(years.values()) + 1)):
    stop(f"yearly numbers: {len(number)} figures for {sorted(years.values())}")
write("annual-numbers.csv", ["country", "iso2", "iso3", "eu_member", "year", "bankruptcies"],
      [who(g) + [y, number[g, y]] for g in countries for y in sorted(years.values()) if (g, y) in number])
for (g, y), n in number.items():  # the index should tell the same story as the numbers
    v = [val.get(("BKRT", TOTAL, g, f"{y}-Q{i}")) for i in range(1, 5)]
    if None not in v and number.get((g, 2021), 0) >= 1000 and abs(statistics.mean(v) / 100 / (n / number[g, 2021]) - 1) > 0.1:
        print(f"note: {countries[g]['country']} {y}: index {statistics.mean(v):.0f}, numbers {100 * n / number[g, 2021]:.0f} (2021 = 100)")

rows = []
for g in countries:
    row = []
    for kind in KINDS:
        qs = sorted(q for k, s, a, q in val if (k, s, a) == (kind, TOTAL, g))
        v = [val.get((kind, TOTAL, g, q)) for q in eu[-4:]]
        b = BASE[kind, TOTAL, g]
        row += [qs[-1] if qs else "", f"{100 * (statistics.mean(v) / b - 1):.1f}" if b and None not in v else ""]
    newest = max((y for a, y in number if a == g), default=None)
    rows.append(who(g) + row + [number.get((g, 2019), ""), newest or "", number.get((g, newest), "")])
write("summary.csv", ["country", "iso2", "iso3", "eu_member", "bankruptcies_latest_quarter", "bankruptcies_change_since_2019_pct",
                      "registrations_latest_quarter", "registrations_change_since_2019_pct", "bankruptcies_in_2019", "numbers_latest_year",
                      "bankruptcies_in_latest_year"], rows)
print(f"{len(countries)} countries, {eu[0]} to {last}")
