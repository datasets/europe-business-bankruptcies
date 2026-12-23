"""How much of the rise in Eurostat's EU bankruptcy index comes from Greece and Spain?
    python3 scripts/eu_without_greece.py        (standard library only; run it from anywhere)

Not part of the refresh: it prints a check quoted in README.md and changes no files. Eurostat says it weights each country's
index by its number of active businesses in 2021. This rebuilds the EU index that way from data/countries.csv and
archive/number-of-businesses-2021.csv (Eurostat, sbs_ovw_act), compares it with Eurostat's own, then leaves countries out.
Eurostat also says some countries asked to be left out of the EU figure and does not name them, so that Greece is in it is
our inference: the rebuilt index fits Eurostat's closely with Greece and badly without.
"""
import csv, pathlib, statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent


def read(path):
    with open(ROOT / path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


codes = {r["eurostat_code"]: r["country"] for r in read("scripts/countries.csv") if r["eu_member"] == "true"}
weight = {codes[r["geo"]]: int(r["OBS_VALUE"]) for r in read("archive/number-of-businesses-2021.csv") if r["geo"] in codes}
if set(weight) != set(codes.values()):
    raise SystemExit(f"no number of businesses for {sorted(set(codes.values()) - set(weight))}")
index = {(r["country"], r["quarter"]): float(r["bankruptcies_index"]) for r in read("data/countries.csv") if r["bankruptcies_index"]}
eurostat = {r["quarter"]: float(r["bankruptcies_index"]) for r in read("data/european-union.csv")
            if r["area"].startswith("European Union") and r["bankruptcies_index"]}
quarters = sorted(eurostat)


def rebuilt(leave_out=()):
    out = {}
    for q in quarters:
        use = [c for c in weight if (c, q) in index and c not in leave_out]
        out[q] = sum(weight[c] * index[c, q] for c in use) / sum(weight[c] for c in use)
    return out


def rise(series):
    """Latest four quarters against the 2019 average, percent."""
    return 100 * (statistics.mean(series[q] for q in quarters[-4:]) / statistics.mean(series[f"2019-Q{i}"] for i in range(1, 5)) - 1)


print(f"Greece has {100 * weight['Greece'] / sum(weight.values()):.1f}% of EU businesses")
print(f"Rise since 2019, Eurostat's EU index: {rise(eurostat):.1f}%")
for name, leave_out in (("rebuilt", ()), ("rebuilt without Greece", ("Greece",)), ("rebuilt without Greece and Spain", ("Greece", "Spain"))):
    series = rebuilt(leave_out)
    gap = max(100 * abs(series[q] / eurostat[q] - 1) for q in quarters)
    print(f"Rise since 2019, {name}: {rise(series):.1f}% (at most {gap:.1f}% away from Eurostat's index in any quarter)")
