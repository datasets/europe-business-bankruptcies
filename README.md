France declared about 64,000 businesses bankrupt in 2024, more than in any year since at least 2015, and the pace has kept rising: over the year to September 2026 bankruptcies ran 40% above their 2019 level. Germany is up 36%. Yet in most EU countries fewer businesses are going bankrupt than before the pandemic. This dataset follows bankruptcies and new business registrations in 34 European countries by quarter since 2015, for the whole economy and by sector.

Updated quarterly. The newest quarter is July to September 2026.

## What stands out

- **Germany's bankruptcies have doubled since their low in mid-2021.** By the third quarter of 2026 they were the highest since at least 2015.
- **Most EU countries are below 2019.** That is true of 15 of the 21 that can be compared, including Italy, the Netherlands, Poland and Portugal.
- **France is starting more businesses as well as losing more.** New registrations are up 48% since 2019. In Germany they are up only 3%.
- **The EU total is misleading.** Eurostat's index for the whole EU is up 39% since 2019, but by our calculation more than half of that comes from Greece, which had only an estimated 620 bankruptcies in the year to September 2026.

## Data

- `data/summary.csv`: one row per country, with the change since 2019 and the yearly number of bankruptcies. Start here.
- `data/countries.csv`: one row per country and quarter, with the index for bankruptcies and for new registrations.
- `data/annual-numbers.csv`: how many bankruptcies each country had, by year, to 2024.
- `data/sectors.csv`: the quarterly index for eight parts of the economy, such as construction, trade, and hotels and restaurants.
- `data/european-union.csv`: the quarterly index for the EU and the euro area.

The quarterly figures are indexes, not counts. Eurostat sets the average of 2021 to 100, but 2021 was a very low year, which makes later rises look bigger. The columns ending `_vs_2019` set 2019 to 100 instead: 140 means 40% more than in 2019.

## Caveats

- **Don't quote the EU bankruptcy index without Greece and Spain in mind.** Eurostat weights each country by [how many businesses it has](https://ec.europa.eu/eurostat/databrowser/view/sbs_ovw_act/default/table), not by how many go bankrupt. Greece has about 3% of EU businesses, but its bankruptcies went from about 50 in 2021 to an estimated 620 in the year to September 2026. We rebuilt the EU index that way, to within 2% (`scripts/eu_without_greece.py`). Without Greece the rise since 2019 is about 16%; without Greece and Spain, whose source changed, about 7%. The EU and euro area rows in the sector file have the same problem.
- **That Greece is in the EU figure is our inference.** Eurostat says some countries asked to be left out, without naming them. But without Greece our rebuilt index is up to 18% off.
- **Compare each country with its own past.** What counts as a bankruptcy differs from country to country, and small countries jump around.
- **Spain changed its source in 2021**, and its index jumped by two thirds in one quarter. Its 175% rise since 2019 is not like for like.
- **Hungary rose about fivefold between 2021 and 2023.** Such jumps may reflect legal or administrative changes.
- **Some countries start late**: Greece, Hungary, Sweden and others in 2021, Finland and North Macedonia in 2020. They have no comparison with 2019.
- **A bankruptcy is a court declaration.** Some firms carry on afterwards, and many firms close without one.
- **Recent quarters get revised.** Ireland and Albania have registrations only.
- **Montenegro's registrations index is 0 in the first quarter of 2026**, in the country file (1 row) and in each of its 8 sector rows, between 157 the quarter before and 110 the quarter after. That is how Eurostat gives it (December 2026 download); it may mean no figure rather than no new businesses, so leave it out of averages and charts.

## Source and licence

Source: Eurostat, [Business registration and bankruptcy index by NACE Rev. 2 activity, quarterly data](https://ec.europa.eu/eurostat/databrowser/view/sts_rb_q/default/table) (sts_rb_q), last updated by Eurostat on 11 December 2026, and the yearly numbers published with its [article on registrations and bankruptcies](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Quarterly_registrations_of_new_businesses_and_declarations_of_bankruptcies_-_statistics), updated in February 2026. The check on Greece also uses the number of businesses in 2021 from [Enterprises by detailed NACE Rev. 2 activity](https://ec.europa.eu/eurostat/databrowser/view/sbs_ovw_act/default/table) (sbs_ovw_act), last updated on 30 September 2026. Accessed on 23 December 2026.

Licence: CC BY 4.0. Eurostat's [copyright notice](https://ec.europa.eu/eurostat/web/main/help/copyright-notice) says: "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged." It makes an exception for countries outside the EU, EFTA and the official candidates, whose data "may not be reused for commercial purposes"; here that could affect Kosovo. Comparisons with 2019 worked out by DataHub. Eurostat is not responsible for this version.

## Upkeep

Living, updated quarterly: a [GitHub Actions workflow](https://github.com/datasets/europe-business-bankruptcies/blob/main/.github/workflows/update.yml) checks Eurostat eight times a year. The yearly numbers are replaced each February. The build stops if the columns, sectors, flags or list of countries change, or if figures disappear. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
