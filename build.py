"""Build the audited study-level flower visits and editable handoff. Requires openpyxl."""
from pathlib import Path
import csv
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as letter

ROOT = Path(__file__).resolve().parent
STUDY = "10.1111/jbi.70204"
DATA = "https://doi.org/10.5281/zenodo.19094892"
CREDIT = ("Day Briggs, S. and Anderson, J. (2026). Spatial Mismatches of Plant-Pollinator "
          "Interactions Under Future Climate Conditions. Journal of Biogeography. "
          "Field observations; data: doi:10.5281/zenodo.19094892.")
PLANT = "Iris missouriensis"
GENUS_ONLY = "Bombus sp."


def read(filename):
    with (ROOT / "data" / filename).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def nonnegative_integer(value):
    result = int(value)
    if result < 0:
        raise ValueError(f"Negative observation count: {value}")
    return result


def create():
    annual_rows = read("poll_obs_year.csv")
    pooled_rows = read("poll_obs_all.csv")
    annual = {(int(row["Elevation"]), int(row["Year"])): row for row in annual_rows}
    pooled = {int(row["Elevation"]): row for row in pooled_rows}
    sites = sorted(pooled)
    years = sorted({year for _, year in annual})
    taxa = sorted(name for name in annual_rows[0] if name.startswith("Bombus "))
    if (len(annual) != len(annual_rows) or len(pooled) != len(pooled_rows)
            or set(annual) != {(site, year) for site in sites for year in years}
            or set(taxa) != {name for name in pooled_rows[0] if name.startswith("Bombus ")}):
        raise ValueError("Duplicate or mismatched elevation/year/taxon keys")
    if years != [2021, 2022] or len(sites) != 7 or GENUS_ONLY not in taxa:
        raise ValueError("Unexpected source edition")

    book = Workbook()
    audit = book.active
    audit.title = "Review"
    editable = book.create_sheet("Annual observations")
    reference = book.create_sheet("Pooled source")
    notes = book.create_sheet("Read me")
    audit.append(["Visitor as published", *[f"Δ {site} m" for site in sites], "Total visits", "Export decision"])
    editable.append(["Visitor as published", *[f"{site} m / {year}" for site in sites for year in years]])
    reference.append(["Visitor as published", *[f"{site} m" for site in sites]])
    edges = []
    for row_id, name in enumerate(taxa, start=2):
        counts = [nonnegative_integer(annual[site, year][name]) for site in sites for year in years]
        sums = [nonnegative_integer(pooled[site][name]) for site in sites]
        if any(sum(counts[i * 2:i * 2 + 2]) != n for i, n in enumerate(sums)):
            raise ValueError(f"The two sources disagree for {name}")
        editable.append([name, *counts])
        reference.append([name, *sums])
        deltas = []
        for i in range(len(sites)):
            a = f"'Annual observations'!{letter(2+i*2)}{row_id}"
            b = f"'Annual observations'!{letter(3+i*2)}{row_id}"
            original = f"'Pooled source'!{letter(2+i)}{row_id}"
            deltas.append(f'=IF(COUNT({a},{b})<>2,"Check input",IF(OR({a}<0,{b}<0,MOD({a},1)<>0,MOD({b},1)<>0),"Check input",{a}+{b}-{original}))')
        area = f"B{row_id}:H{row_id}"
        total = f'=IF(COUNT({area})=7,SUM(\'Annual observations\'!B{row_id}:O{row_id}),"")'
        decision = (f'=IF(COUNT({area})<>7,"Review input",IF(COUNTIF({area},0)<>7,"Counts differ",'
                    f'IF(A{row_id}="{GENUS_ONLY}","Withhold genus",IF(I{row_id}>0,"Include species","No positive visit"))))')
        audit.append([name, *deltas, total, decision])
        if name != GENUS_ONLY and sum(counts) > 0:
            edges.append([name, "http://purl.obolibrary.org/obo/RO_0002622",
                          "visits flowers of", PLANT, STUDY, DATA, CREDIT])

    with (ROOT / "interactions.tsv").open("w", newline="") as target:
        out = csv.writer(target, delimiter="\t", lineterminator="\n")
        out.writerow(["sourceTaxonName", "interactionTypeId", "interactionTypeName", "targetTaxonName",
                      "referenceDoi", "referenceUrl", "referenceCitation"])
        out.writerows(edges)

    for row in [
        ["Iris flower visits", "Original field observations by Samantha Day Briggs and Jill Anderson. Curated subset by bulldo.gs."],
        ["Question", "Do the yearly counts match the independently supplied pooled table at every elevation?"],
        ["Read the review", "Each delta is 2021 plus 2022 minus the published pooled count. Every delta must be zero."],
        ["Try a correction", "In a copy, add one to a number in Annual observations. Review changes to Counts differ for that visitor. Undo the edit to restore the source."],
        ["Try a missing count", "Clear one annual cell. Review shows Review input. An explicit zero remains a recorded count."],
        ["Species resolution", "One observation has only the genus label Bombus sp. It stays in the workbook and is withheld from the species-level export."],
        ["The exported unit", "One supported visitor–plant pair per named Bombus species across the study. Numbers count observations. They do not establish pollen transfer, fruit set or future range."],
        ["Primary data (CC BY 4.0)", DATA], ["Primary paper", "https://doi.org/" + STUDY],
        ["Curated records", "interactions.tsv reproduces the observed source edition. Editing this workbook does not change any public record."],
    ]:
        notes.append(row)
    for sheet in book:
        sheet.freeze_panes = "B2"
        sheet.sheet_view.showGridLines = False
        for row in sheet:
            for cell in row:
                header = cell.row == 1
                cell.font = Font(name="Arial", size=11, bold=header, color="FFFFFF" if header else ("204878" if sheet==editable else "1C3734"))
                if header:
                    cell.fill = PatternFill("solid", fgColor="184E4A")
                elif cell.row % 2 == 0:
                    cell.fill = PatternFill("solid", fgColor="EAF4F2")
        sheet.row_dimensions[1].height = 28
        sheet.column_dimensions["A"].width = 25
        for col in range(2, sheet.max_column + 1):
            sheet.column_dimensions[letter(col)].width = 19
    audit.column_dimensions["J"].width = 22
    notes.column_dimensions["B"].width = 98
    for row in notes:
        row[1].alignment = Alignment(wrap_text=True, vertical="center")
        notes.row_dimensions[row[0].row].height = 32
    book.save(ROOT / "iris-visits.xlsx")


if __name__ == "__main__":
    create()
