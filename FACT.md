# Fact sheet (excluded from DataHub sync)
Print everything below with one paste, from the dataset folder:

```
python3 - <<'EOF'
import csv,runpy,statistics as st
L=lambda n:list(csv.DictReader(open("data/"+n)))
S=L("summary.csv"); C=L("countries.csv"); f=lambda x:float(x)
ch={r["country"]:f(r["bankruptcies_change_since_2019_pct"]) for r in S if r["bankruptcies_change_since_2019_pct"]}
eu=[r["country"] for r in S if r["eu_member"]=="true" and r["country"] in ch]
print("countries",len(S),"quarters",min(r["quarter"] for r in C),max(r["quarter"] for r in C))
print("EU countries comparable",len(eu),"below 2019",sum(ch[c]<0 for c in eu),sorted((ch[c],c) for c in eu))
big=[r["country"] for r in S if int(r["bankruptcies_in_2019"] or 0)>=500 and r["country"]!="Spain" and r["country"] in ch]
print("in chart",len(big),"down",sum(ch[c]<0 for c in big),{c:ch[c] for c in ("Iceland","Norway")})
print("registrations since 2019",{r["country"]:r["registrations_change_since_2019_pct"] for r in S if r["country"] in ("France","Germany")})
for c in ("Germany","France","Italy","Netherlands"):
    v=[(f(r["bankruptcies_index"]),r["quarter"],r["bankruptcies_vs_2019"]) for r in C if r["country"]==c]; print(c,"low since 2021",min(x for x in v if x[1]>="2021"),"high",max(v),"latest",v[-1],"low 2020-22",min(x for x in v if "2020"<=x[1]<"2023"))
N={(r["country"],int(r["year"])):int(r["bankruptcies"]) for r in L("annual-numbers.csv")}
print("France by year",{y:N["France",y] for y in range(2015,2025)}); print("Greece",{y:N["Greece",y] for y in range(2021,2025)},"Hungary",{y:N["Hungary",y] for y in range(2021,2025)},"Cyprus, Malta 2024",N["Cyprus",2024],N["Malta",2024])
print("Spain",ch["Spain"],[(r["quarter"],r["bankruptcies_index"]) for r in C if r["country"]=="Spain" and r["quarter"] in ("2020-Q4","2021-Q1")])
print("Greece index",[(r["quarter"],r["bankruptcies_index"]) for r in C if r["country"]=="Greece"][::11])
g=[f(r["bankruptcies_index"]) for r in C if r["country"]=="Greece"][-4:]; print("Greece, latest four quarters",g,"estimated bankruptcies in the year",round(st.mean(g)/100*N["Greece",2021]))
v={r["quarter"]:f(r["bankruptcies_index"]) for r in C if r["country"]=="Germany"}; print("Germany latest over 2021 low",round(v["2026-Q3"]/v["2021-Q3"],2))
runpy.run_path("scripts/eu_without_greece.py")
EOF
```

Printed on 23 December 2026:

```
countries 34 quarters 2015-Q1 2026-Q3
EU countries comparable 21 below 2019 15 [(-68.4, 'Malta'), (-57.7, 'Latvia'), (-55.5, 'Slovakia'), (-38.7, 'Lithuania'), (-35.2, 'Romania'), (-28.8, 'Poland'), (-28.1, 'Denmark'), (-25.1, 'Croatia'), (-18.2, 'Slovenia'), (-17.5, 'Cyprus'), (-14.0, 'Bulgaria'), (-8.3, 'Italy'), (-7.3, 'Portugal'), (-7.2, 'Netherlands'), (-1.0, 'Luxembourg'), (10.3, 'Belgium'), (14.8, 'Estonia'), (35.7, 'Germany'), (38.2, 'Austria'), (39.9, 'France'), (174.8, 'Spain')]
in chart 19 down 14 {'Iceland': 24.8, 'Norway': -14.3}
registrations since 2019 {'France': '48.4', 'Germany': '2.8'}
Germany low since 2021 (93.2, '2021-Q3', '69.5') high (189.8, '2026-Q3', '141.6') latest (189.8, '2026-Q3', '141.6') low 2020-22 (93.2, '2021-Q3', '69.5')
France low since 2021 (94.9, '2021-Q1', '50.8') high (265.4, '2026-Q2', '141.9') latest (263.9, '2026-Q3', '141.1') low 2020-22 (84.9, '2020-Q2', '45.4')
Italy low since 2021 (70.8, '2022-Q4', '57.1') high (167.1, '2015-Q3', '134.8') latest (118.3, '2026-Q3', '95.4') low 2020-22 (33.6, '2020-Q2', '27.1')
Netherlands low since 2021 (85.1, '2021-Q3', '40.5') high (384.1, '2015-Q1', '182.9') latest (202.8, '2026-Q3', '96.6') low 2020-22 (85.1, '2021-Q3', '40.5')
France by year {2015: 61074, 2016: 55946, 2017: 52225, 2018: 51920, 2019: 49256, 2020: 30016, 2021: 26330, 2022: 39838, 2023: 54689, 2024: 64468}
Greece {2021: 52, 2022: 111, 2023: 253, 2024: 274} Hungary {2021: 4255, 2022: 7876, 2023: 20104, 2024: 15220} Cyprus, Malta 2024 19 20
Spain 174.8 [('2020-Q4', '65.1'), ('2021-Q1', '107.5')]
Greece index [('2021-Q1', '117.7'), ('2023-Q4', '473.6'), ('2026-Q3', '1170.2')]
Greece, latest four quarters [1174.6, 1079.7, 1349.9, 1170.2] estimated bankruptcies in the year 621
Germany latest over 2021 low 2.04
Greece has 2.8% of EU businesses
Rise since 2019, Eurostat's EU index: 38.6%
Rise since 2019, rebuilt: 37.2% (at most 1.9% away from Eurostat's index in any quarter)
Rise since 2019, rebuilt without Greece: 15.8% (at most 18.0% away from Eurostat's index in any quarter)
Rise since 2019, rebuilt without Greece and Spain: 7.2% (at most 17.3% away from Eurostat's index in any quarter)
```

Not from the CSVs: Eurostat's article says Spain takes its figures from the Registro Público Concursal since 2021 and from court bulletins before; that the EU index weights national indexes by number of active enterprises in 2021; that data before 2021 were voluntary; and that some countries asked to be left out of the EU figure without naming them. That Greece is in the EU figure is our inference: the rebuilt index only matches Eurostat's with Greece in it. The Greek estimate assumes the seasonally adjusted index, averaged over four quarters, moves like the yearly number (52 in 2021 = 100).
