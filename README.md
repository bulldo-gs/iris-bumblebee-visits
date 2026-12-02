# Which bumblebees visited Rocky Mountain iris?

Across seven elevations in Colorado's Elk Mountains, Samantha Day Briggs and Jill Anderson observed 12 named bumblebee species visiting *Iris missouriensis*. Their seven pooled counts for each visitor agree with their annual tables for 2021 and 2022. The named species account for 27 observations. One more bumblebee observation has only a genus identification.

[Download the editable workbook](https://github.com/bulldo-gs/iris-bumblebee-visits/releases/download/v1.0.0/iris-visits.xlsx) · [Read the authors' field data](https://doi.org/10.5281/zenodo.19094892) · [Read the study](https://doi.org/10.1111/jbi.70204)

## Check a visitor in Google Sheets or Excel

1. Download `iris-visits.xlsx`. In Google Sheets, choose **File → Import → Upload → Create new spreadsheet**, or open the workbook in Excel or LibreOffice.
2. On **Review**, find *Bombus insularis*. Its four observed visits reconcile at every elevation. The seven deltas compare 2021 plus 2022 with the authors' separately supplied **Pooled source** value for that elevation.
3. In your copy of **Annual observations**, add one to its first count. **Review** now gives a difference of one at 2,337 m and changes the row to **Counts differ**. Clear the same input to see **Review input**. Restore its original value to recover the match.
4. Find **Bombus sp.** One observation reconciles, but the species is unresolved. The workbook keeps the observation and the export withholds that row.

The source repository includes the two original CSV files unchanged. The observation counts represent the authors' field records. Their range projections appear separately in the paper. A visit alone does not establish pollen transfer or reproductive success.

## Use the cited interaction records

[interactions.tsv](interactions.tsv) gives one study-level pair for each named visitor, in the animal-to-flower direction. The relation is [“visits flowers of”](http://purl.obolibrary.org/obo/RO_0002622). A row summarizes the whole study. Use the workbook to recover counts and elevations. Other flower visitors in the full dataset are outside this bumblebee subset.

This repository provides an independently prepared source for [Global Biotic Interactions](http://globalbioticinteractions.org). Its [dataset template](https://github.com/globalbioticinteractions/template-dataset) explains the indexing process. Source availability and catalog inclusion can be checked separately. To verify the records with GloBI's own software, run `elton review --type summary` in this directory.

To rebuild the export and workbook from the two CSVs in `data/`, install Python with `openpyxl` and run `python build.py`. Rebuilding overwrites the local workbook and TSV. The script matches years and elevations explicitly and verifies all 91 comparisons, including the unidentified genus row.

## Attribution and license

Samantha Day Briggs and Jill Anderson collected and published the data. Their [original dataset](https://doi.org/10.5281/zenodo.19094892) and our derived tables and workbook are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes by [bulldo.gs](https://bulldo.gs/) consist of selecting bumblebee observations, checking counts by elevation, recording species-level flower visits and building the workbook. The authors' [paper](https://doi.org/10.1111/jbi.70204) describes the observation protocol. `build.py` is [MIT licensed](LICENSE).
