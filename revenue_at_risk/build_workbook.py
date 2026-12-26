"""
Writes excel/tuition_revenue_at_risk.xlsx.

The workbook does its own maths with formulas (Data -> Calc -> Summary), so
changing an input on the Inputs sheet updates everything. The Checks sheet
compares the workbook's totals with what model.py produced, which is how I know
the two agree.

Layout follows the usual modelling rule of keeping inputs, workings and outputs
on separate sheets, with no typed-in numbers inside formulas.

    python revenue_at_risk/model.py            # first, to refresh outputs/
    python revenue_at_risk/build_workbook.py
"""
from pathlib import Path

import shutil
import subprocess
import tempfile

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "outputs"
XLSX = HERE / "excel" / "tuition_revenue_at_risk.xlsx"

INPUT_FONT = Font(color="0000FF")              # blue = a number you can change
HEAD_FONT = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="1F3864")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
BOLD = Font(bold=True)
THIN = Side(style="thin", color="BFBFBF")

MONEY = '#,##0;[Red]-#,##0'
MONEY_M = '$#,##0.0,,"M"'
PCT = '0.0%'
INT = '#,##0'


def header(ws, row, labels, col=1):
    for i, text in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=text)
        c.font, c.fill = HEAD_FONT, HEAD_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")


def widths(ws, sizes):
    for i, w in enumerate(sizes, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def build():
    exposure = pd.read_csv(OUT / "exposure_by_university.csv")
    scen = pd.read_csv(DATA / "scenarios.csv")
    results = pd.read_csv(OUT / "scenario_results.csv")
    bridge = pd.read_csv(OUT / "unt_bridge.csv", index_col="measure")["value"]
    fs = pd.read_csv(DATA / "unt_fact_sheets.csv")

    n = len(exposure)
    first, last = 5, 5 + n - 1          # data rows on Data and Calc

    wb = Workbook()
    wb.properties.creator = "Likhit Vardhan Chiliveri"

    # ------------------------------------------------------------------ About
    ws = wb.active
    ws.title = "About"
    lines = [
        ("Tuition revenue at risk: international graduate students, Texas public universities", BOLD),
        ("", None),
        ("What it answers", BOLD),
        ("If international graduate enrollment falls by X%, how many tuition dollars does each university lose,", None),
        ("and how many resident students would it take to make that up?", None),
        ("", None),
        ("How to use it", BOLD),
        ("1. Inputs: pick a university and a scenario, or change the decline percentages. Blue cells are inputs.", None),
        ("2. Summary: statewide totals for each scenario, the picked university, and a sensitivity table.", None),
        ("3. UNT_Bridge: the one school with published before and after numbers, as a back-test.", None),
        ("4. Checks: every check should say OK. They compare this workbook with the Python model.", None),
        ("", None),
        ("Sheets", BOLD),
        ("Inputs = assumptions.  Data = IPEDS figures, not to be edited.  Calc = workings.  Summary and UNT_Bridge = results.", None),
        ("", None),
        ("Low and high", BOLD),
        ("High = every nonresident graduate student pays the published out-of-state rate.", None),
        ("Low = every one pays the in-state rate (Texas waives the difference for teaching and research assistants", None),
        ("and competitive scholarship holders). The real figure is between the two, and public data cannot say where.", None),
        ("", None),
        ("Sources", BOLD),
        ("IPEDS Fall Enrollment 2023 (EF2023A), Institutional Characteristics 2023-24 (IC2023_AY), Finance FY2023 (F2223_F1A): nces.ed.gov/ipeds", None),
        ("UNT fact sheets, fall 2023 to fall 2025: institutionalresearch.unt.edu/fact-book", None),
        ("Scenario percentages: sources listed next to each one on the Inputs sheet.", None),
        ("", None),
        ("Built by Likhit Vardhan Chiliveri. Model logic is in revenue_at_risk/model.py in the same repo.", None),
    ]
    for i, (text, font) in enumerate(lines, start=1):
        c = ws.cell(row=i, column=1, value=text)
        if font:
            c.font = font
    ws.column_dimensions["A"].width = 120

    # ----------------------------------------------------------------- Inputs
    ws = wb.create_sheet("Inputs")
    ws["A1"] = "Inputs"
    ws["A1"].font = BOLD
    header(ws, 3, ["Scenario", "Decline in nonresident graduate students", "Basis", "Source"])
    for i, r in scen.iterrows():
        row = 4 + i
        ws.cell(row=row, column=1, value=r["scenario"])
        c = ws.cell(row=row, column=2, value=float(r["decline_in_nonresident_graduate_students"]))
        c.font, c.fill, c.number_format = INPUT_FONT, INPUT_FILL, PCT
        ws.cell(row=row, column=3, value=r["basis"])
        ws.cell(row=row, column=4, value=r["source"])
    s_first, s_last = 4, 4 + len(scen) - 1

    ws["A9"] = "Scenario shown on Summary"
    ws["B9"] = scen["scenario"].iloc[1]
    ws["A10"] = "University shown on Summary"
    ws["B10"] = "University of North Texas"
    ws["A11"] = "Credit hours a part-time graduate student takes per year"
    ws["B11"] = 12
    ws["C11"] = "Assumption: 6 hours in fall and 6 in spring. IPEDS does not report hours for part-time students."
    for ref in ("B9", "B10", "B11"):
        ws[ref].font, ws[ref].fill = INPUT_FONT, INPUT_FILL

    dv_s = DataValidation(type="list", formula1=f"=Inputs!$A${s_first}:$A${s_last}", allow_blank=False)
    dv_u = DataValidation(type="list", formula1=f"=Data!$B${first}:$B${last}", allow_blank=False)
    ws.add_data_validation(dv_s)
    ws.add_data_validation(dv_u)
    dv_s.add("B9")
    dv_u.add("B10")

    ws["A13"] = "Decline used on Summary"
    ws["B13"] = f"=INDEX($B${s_first}:$B${s_last},MATCH(B9,$A${s_first}:$A${s_last},0))"
    ws["B13"].number_format = PCT
    widths(ws, [52, 28, 90, 60])

    # ------------------------------------------------------------------- Data
    ws = wb.create_sheet("Data")
    ws["A1"] = "IPEDS data, fall 2023 enrollment, 2023-24 published graduate rates, FY2023 finance. Do not edit."
    ws["A1"].font = BOLD
    ws["A2"] = "Nonresident = IPEDS 'U.S. Nonresident': not a US citizen or permanent resident, here on a visa or temporary basis."
    cols = [
        ("unitid", "IPEDS id", None), ("institution", "University", None),
        ("grad_total", "Graduate students", INT), ("grad_nonres", "Nonresident graduate students", INT),
        ("ft_grad_nonres", "Full-time nonresident", INT), ("pt_grad_nonres", "Part-time nonresident", INT),
        ("grad_outstate_tuition", "Out-of-state tuition, full-time year", MONEY),
        ("grad_outstate_fees", "Out-of-state required fees", MONEY),
        ("grad_outstate_per_credit_hour", "Out-of-state per credit hour", MONEY),
        ("grad_instate_tuition", "In-state tuition, full-time year", MONEY),
        ("grad_instate_fees", "In-state required fees", MONEY),
        ("grad_instate_per_credit_hour", "In-state per credit hour", MONEY),
        ("net_tuition_and_fees", "Net tuition and fees, all students, FY2023", MONEY),
    ]
    header(ws, 4, [c[1] for c in cols])
    for i, r in exposure.iterrows():
        for j, (key, _, fmt) in enumerate(cols, start=1):
            v = r[key]
            c = ws.cell(row=first + i, column=j, value=v if isinstance(v, str) else int(v))
            if fmt:
                c.number_format = fmt
    widths(ws, [10, 44, 12, 14, 12, 12, 14, 12, 12, 14, 12, 12, 20])
    ws.freeze_panes = "C5"

    # ------------------------------------------------------------------- Calc
    ws = wb.create_sheet("Calc")
    ws["A1"] = "Workings. One row per university, same order as Data."
    ws["A1"].font = BOLD
    calc_cols = ["University", "Out-of-state rate", "In-state rate", "Exposure, high", "Exposure, low",
                 "Nonresident share of graduate students", "High exposure as % of net tuition",
                 "Residents per nonresident", "Students lost (chosen scenario)", "At risk, high (chosen scenario)",
                 "At risk, low (chosen scenario)", "Residents needed to replace (high)"]
    header(ws, 4, calc_cols)
    for i in range(n):
        r = first + i
        ws[f"A{r}"] = f"=Data!B{r}"
        ws[f"B{r}"] = f"=Data!G{r}+Data!H{r}"
        ws[f"C{r}"] = f"=Data!J{r}+Data!K{r}"
        ws[f"D{r}"] = f"=Data!E{r}*B{r}+Data!F{r}*Data!I{r}*Inputs!$B$11"
        ws[f"E{r}"] = f"=Data!E{r}*C{r}+Data!F{r}*Data!L{r}*Inputs!$B$11"
        ws[f"F{r}"] = f"=Data!D{r}/Data!C{r}"
        ws[f"G{r}"] = f"=D{r}/Data!M{r}"
        ws[f"H{r}"] = f"=B{r}/C{r}"
        ws[f"I{r}"] = f"=Data!D{r}*Inputs!$B$13"
        ws[f"J{r}"] = f"=D{r}*Inputs!$B$13"
        ws[f"K{r}"] = f"=E{r}*Inputs!$B$13"
        ws[f"L{r}"] = f"=J{r}/C{r}"
        for col, fmt in zip("BCDEFGHIJKL", [MONEY, MONEY, MONEY, MONEY, PCT, PCT, '0.00', INT, MONEY, MONEY, INT]):
            ws[f"{col}{r}"].number_format = fmt
    tot = last + 2
    ws[f"A{tot}"] = "Total, all universities"
    ws[f"A{tot}"].font = BOLD
    for col in "DEIJKL":
        ws[f"{col}{tot}"] = f"=SUM({col}{first}:{col}{last})"
        ws[f"{col}{tot}"].number_format = INT if col in "IL" else MONEY
        ws[f"{col}{tot}"].font = BOLD
    widths(ws, [44, 14, 14, 18, 18, 14, 14, 12, 14, 18, 18, 16])
    ws.freeze_panes = "B5"

    # ---------------------------------------------------------------- Summary
    ws = wb.create_sheet("Summary")
    ws["A1"] = "Summary"
    ws["A1"].font = Font(bold=True, size=14)

    ws["A3"] = "Statewide, 35 Texas public universities"
    ws["A3"].font = BOLD
    ws["A4"] = "Nonresident graduate students, fall 2023"
    ws["B4"] = f"=SUM(Data!D{first}:D{last})"
    ws["A5"] = "Tuition and fees billed to them in a year, low"
    ws["B5"] = f"=Calc!E{tot}"
    ws["A6"] = "Tuition and fees billed to them in a year, high"
    ws["B6"] = f"=Calc!D{tot}"
    ws["B4"].number_format = INT
    ws["B5"].number_format = MONEY_M
    ws["B6"].number_format = MONEY_M

    header(ws, 8, ["Scenario", "Decline", "Students lost", "Dollars at risk, low", "Dollars at risk, high"])
    for i in range(len(scen)):
        r = 9 + i
        ws[f"A{r}"] = f"=Inputs!A{s_first + i}"
        ws[f"B{r}"] = f"=Inputs!B{s_first + i}"
        ws[f"C{r}"] = f"=$B$4*B{r}"
        ws[f"D{r}"] = f"=$B$5*B{r}"
        ws[f"E{r}"] = f"=$B$6*B{r}"
        ws[f"B{r}"].number_format = PCT
        ws[f"C{r}"].number_format = INT
        ws[f"D{r}"].number_format = MONEY_M
        ws[f"E{r}"].number_format = MONEY_M

    ws["A14"] = "Chosen university"
    ws["A14"].font = BOLD
    ws["B14"] = "=Inputs!B10"
    ws["A15"] = "Chosen scenario"
    ws["B15"] = "=Inputs!B9"
    ws["C15"] = "=Inputs!B13"
    ws["C15"].number_format = PCT
    look = f"MATCH($B$14,Calc!$A${first}:$A${last},0)"
    card = [
        ("Nonresident graduate students, fall 2023", f"=INDEX(Data!$D${first}:$D${last},{look})", INT),
        ("Share of all graduate students", f"=INDEX(Calc!$F${first}:$F${last},{look})", PCT),
        ("Out-of-state rate, full-time year", f"=INDEX(Calc!$B${first}:$B${last},{look})", MONEY),
        ("In-state rate, full-time year", f"=INDEX(Calc!$C${first}:$C${last},{look})", MONEY),
        ("Exposure, low", f"=INDEX(Calc!$E${first}:$E${last},{look})", MONEY_M),
        ("Exposure, high", f"=INDEX(Calc!$D${first}:$D${last},{look})", MONEY_M),
        ("High exposure as % of FY2023 net tuition and fees", f"=INDEX(Calc!$G${first}:$G${last},{look})", PCT),
        ("Students lost in chosen scenario", f"=INDEX(Calc!$I${first}:$I${last},{look})", INT),
        ("Dollars at risk, low", f"=INDEX(Calc!$K${first}:$K${last},{look})", MONEY_M),
        ("Dollars at risk, high", f"=INDEX(Calc!$J${first}:$J${last},{look})", MONEY_M),
        ("Resident students that bring in the same as one nonresident", f"=INDEX(Calc!$H${first}:$H${last},{look})", '0.00'),
        ("Extra full-time resident students needed to replace the high case", f"=INDEX(Calc!$L${first}:$L${last},{look})", INT),
    ]
    for i, (label, formula, fmt) in enumerate(card):
        r = 16 + i
        ws[f"A{r}"] = label
        ws[f"B{r}"] = formula
        ws[f"B{r}"].number_format = fmt

    # two-way table: decline (down) by share of students paying the out-of-state rate (across)
    t0 = 31
    ws[f"A{t0 - 1}"] = "Sensitivity for the chosen university: dollars at risk"
    ws[f"A{t0 - 1}"].font = BOLD
    ws[f"A{t0}"] = "Decline (down) / share of nonresident students paying the out-of-state rate (across)"
    shares = [0, 0.25, 0.5, 0.75, 1]
    declines = [0.05, 0.10, 0.15, 0.22, 0.30, 0.35, 0.45, 0.60]
    for j, s in enumerate(shares):
        c = ws.cell(row=t0, column=2 + j, value=s)
        c.number_format, c.font, c.fill = '0%', INPUT_FONT, INPUT_FILL
    for i, d in enumerate(declines):
        r = t0 + 1 + i
        c = ws.cell(row=r, column=1, value=d)
        c.number_format, c.font, c.fill = '0%', INPUT_FONT, INPUT_FILL
        c.alignment = Alignment(horizontal="right")
        for j in range(len(shares)):
            col = get_column_letter(2 + j)
            f = ws.cell(row=r, column=2 + j, value=f"=$A{r}*({col}${t0}*$B$21+(1-{col}${t0})*$B$20)")
            f.number_format = MONEY_M

    # ranking
    k0 = t0 + len(declines) + 3
    ws[f"A{k0 - 1}"] = "Ten largest exposures (high case)"
    ws[f"A{k0 - 1}"].font = BOLD
    header(ws, k0, ["University", "Exposure, high", "Exposure, low", "Nonresident share of graduate students",
                    "High exposure as % of net tuition"])
    for i in range(10):
        r = k0 + 1 + i
        pos = f"MATCH(LARGE(Calc!$D${first}:$D${last},{i + 1}),Calc!$D${first}:$D${last},0)"
        ws[f"A{r}"] = f"=INDEX(Calc!$A${first}:$A${last},{pos})"
        ws[f"B{r}"] = f"=LARGE(Calc!$D${first}:$D${last},{i + 1})"
        ws[f"C{r}"] = f"=INDEX(Calc!$E${first}:$E${last},{pos})"
        ws[f"D{r}"] = f"=INDEX(Calc!$F${first}:$F${last},{pos})"
        ws[f"E{r}"] = f"=INDEX(Calc!$G${first}:$G${last},{pos})"
        ws[f"B{r}"].number_format = MONEY_M
        ws[f"C{r}"].number_format = MONEY_M
        ws[f"D{r}"].number_format = PCT
        ws[f"E{r}"].number_format = PCT
    widths(ws, [66, 18, 16, 20, 20, 14])

    # ------------------------------------------------------------- UNT_Bridge
    ws = wb.create_sheet("UNT_Bridge")
    ws["A1"] = "UNT back-test: what the published drop is worth in tuition and fees"
    ws["A1"].font = BOLD
    ws["A2"] = "Figures typed from UNT's fall fact sheets (blue). IPEDS has not released fall 2024 or fall 2025 yet."
    header(ws, 4, ["From the fact sheets", "Fall 2023", "Fall 2024", "Fall 2025"])
    rows = [
        ("Total enrollment", "total_enrollment", INT),
        ("Graduate students", "graduate_total", INT),
        ("Master's students", "master", INT),
        ("Non-resident alien students, all levels", "nonresident_alien_all_levels", INT),
        ("Graduate tuition and fees per semester, 9 hours, resident", "grad_resident_per_semester_9hrs", '#,##0.00'),
        ("Graduate tuition and fees per semester, 9 hours, non-resident", "grad_nonresident_per_semester_9hrs", '#,##0.00'),
    ]
    for i, (label, key, fmt) in enumerate(rows):
        r = 5 + i
        ws[f"A{r}"] = label
        for j, year in enumerate([2023, 2024, 2025]):
            v = fs.loc[fs["fall"] == year, key].iloc[0]
            c = ws.cell(row=r, column=2 + j, value=float(v) if "per_semester" in key else int(v))
            c.number_format, c.font = fmt, INPUT_FONT
    ws["A12"] = "Semesters in a year"
    ws["B12"] = 2
    ws["B12"].font = INPUT_FONT

    header(ws, 14, ["Fall 2024 to fall 2025", "Value", "Note"])
    calc = [
        ("Non-resident students lost", "=C8-D8", INT, "All levels. The fact sheet does not split this by undergraduate and graduate."),
        ("Decline in non-resident students", "=B15/C8", PCT, "Press reports give roughly 35% for all international students, which matches."),
        ("Graduate students lost", "=C6-D6", INT, "Total graduate headcount, residents included."),
        ("Decline in graduate students", "=B17/C6", PCT, ""),
        ("Annual rate, non-resident", "=D10*B12", '#,##0.00', "Two semesters at 9 hours."),
        ("Annual rate, resident", "=D9*B12", '#,##0.00', ""),
        ("Tuition and fees on the lost students, high", "=B15*B19", MONEY_M, "If every lost student paid the non-resident graduate rate."),
        ("Tuition and fees on the lost students, low", "=B15*B20", MONEY_M, "If every lost student paid the resident rate."),
        ("Residents that bring in the same as one non-resident", "=B19/B20", '0.00', "Tuition and fees only. UNT's president has said 'more than two'."),
        ("Resident students needed to replace the high case", "=B21/B20", INT, ""),
    ]
    for i, (label, formula, fmt, note) in enumerate(calc):
        r = 15 + i
        ws[f"A{r}"] = label
        ws[f"B{r}"] = formula
        ws[f"B{r}"].number_format = fmt
        ws[f"C{r}"] = note
    ws["A26"] = "For scale: UNT projected a $45 million structural deficit in February 2026, up from $31.2 million the previous August."
    ws["A27"] = "That deficit also reflects about $32 million less state formula funding, so the tuition figure above is not an explanation of it."
    widths(ws, [62, 16, 16, 16])

    # ----------------------------------------------------------------- Checks
    ws = wb.create_sheet("Checks")
    ws["A1"] = "Checks. Every row should say OK."
    ws["A1"].font = BOLD
    header(ws, 3, ["Check", "Workbook", "Python model", "Difference", "Status"])
    totals = results.groupby("scenario", sort=False)[["at_risk_low", "at_risk_high", "students_lost"]].sum()
    unt_row = exposure[exposure["unitid"] == 227216].iloc[0]
    checks = [
        ("Number of universities", f"=COUNTA(Data!B{first}:B{last})", n),
        ("Nonresident graduate students, total", "=Summary!B4", int(exposure["grad_nonres"].sum())),
        ("Full-time plus part-time equals total nonresident, every row",
         f"=SUMPRODUCT(--(Data!E{first}:E{last}+Data!F{first}:F{last}<>Data!D{first}:D{last}))", 0),
        ("Exposure high, total", "=Summary!B6", float(exposure["exposure_high"].sum())),
        ("Exposure low, total", "=Summary!B5", float(exposure["exposure_low"].sum())),
        ("Exposure high, UNT", f"=INDEX(Calc!D{first}:D{last},MATCH(\"University of North Texas\",Calc!A{first}:A{last},0))",
         float(unt_row["exposure_high"])),
        ("Low never above high, every row", f"=SUMPRODUCT(--(Calc!E{first}:E{last}>Calc!D{first}:D{last}))", 0),
    ]
    for i, name in enumerate(scen["scenario"]):
        checks.append((f"At risk high, {name}", f"=Summary!E{9 + i}", float(totals.loc[name, "at_risk_high"])))
        checks.append((f"At risk low, {name}", f"=Summary!D{9 + i}", float(totals.loc[name, "at_risk_low"])))
    checks += [
        ("UNT bridge: non-resident students lost", "=UNT_Bridge!B15", float(bridge["nonresident_students_lost"])),
        ("UNT bridge: tuition lost, high", "=UNT_Bridge!B21", float(bridge["tuition_lost_high"])),
        ("UNT bridge: tuition lost, low", "=UNT_Bridge!B22", float(bridge["tuition_lost_low"])),
    ]
    for i, (label, formula, py) in enumerate(checks):
        r = 4 + i
        ws[f"A{r}"] = label
        ws[f"B{r}"] = formula
        ws[f"C{r}"] = py
        ws[f"D{r}"] = f"=B{r}-C{r}"
        ws[f"E{r}"] = f'=IF(ABS(D{r})<0.5,"OK","CHECK")'
        for col in "BCD":
            ws[f"{col}{r}"].number_format = '#,##0.00'
    end = 4 + len(checks)
    ws[f"A{end + 1}"] = "All checks"
    ws[f"A{end + 1}"].font = BOLD
    ws[f"E{end + 1}"] = f'=IF(COUNTIF(E4:E{end - 1},"OK")={len(checks)},"OK","CHECK")'
    ws[f"E{end + 1}"].font = BOLD
    ws[f"A{end + 3}"] = "The Python column is written by build_workbook.py from outputs/. It only matches while the inputs are at their original values."
    widths(ws, [62, 20, 20, 14, 10])

    XLSX.parent.mkdir(exist_ok=True)
    wb.save(XLSX)
    recalculate(XLSX)
    print("wrote", XLSX.relative_to(HERE.parent))


def recalculate(path):
    """
    openpyxl writes formulas but not their results, so a file straight from it shows
    empty cells in anything that does not recalculate (GitHub preview, pandas).
    If LibreOffice is installed, open and re-save the file once so the values are stored.
    Excel recalculates on open either way.
    """
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        print("LibreOffice not found: open the workbook in Excel and save it once to store the values")
        return
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([soffice, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", tmp, str(path)],
                       check=True, capture_output=True)
        shutil.copy(Path(tmp) / path.name, path)


if __name__ == "__main__":
    build()
