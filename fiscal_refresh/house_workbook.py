"""Sync a staged operational tracker with the monthly house release.

The published model supplies the formulas, dashboard and protected analyst
inputs. Refresh the drivers, then independently check the recalculated caches
against the release. Never write into an archived publication.
"""
import csv
import json
import math
from copy import copy
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter as col

YEARS = ("2026", "2027")
SCENARIOS = ("2024A", "2025A", "2026E Own", "2027E Own", "2026E Treasury", "2027E Treasury")
FLOW = ("gdp rev expense primary cycle oil export atyp install relief cancel divdev deposits "
        "balances concessions other_rev extra election aid other_exp cal div claimcash other_fin "
        "credit cash_bridge gap price ref roy reclass bridge struct demand cycle_base "
        "temporary_revenue temporary_expense recurring_revenue recurring_expense").split()
IMPULSES = {13: "headline_impulse_pp", 32: "structural_impulse_pp", 51: "demand_impulse_pp"}
DRIVERS = ("gdp", "primary_pct", "revenue", "rgps", "bpc")
ASSUMPTIONS = ("dividend_reference", "beta", "credit_reference", "revenue_elasticity", "oil_elasticity")
TOL = 2e-6  # R$bn. The integrated source has sub-thousand rounding.


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _close(value, expected, where, tol=TOL):
    _require(type(value) in (float, int) and math.isfinite(value)
             and abs(value - float(expected)) <= tol, f"{where}: {value} != {expected}")


def _index(folder, name, *keys):
    result = {}
    with (folder / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = tuple(row[k] for k in keys)
            _require(key not in result, f"Duplicate {name}: {key}")
            result[key] = row
    return result


def _release(folder):
    folder = Path(folder)
    policy = json.loads((folder / "policy.json").read_text(encoding="utf-8"))
    plan = _index(folder, "monthly_plan", "month", "block", "rubric")
    weights = _index(folder, "weights", "month", "block", "rubric")
    totals = _index(folder, "annual_by_rubric", "year", "block", "rubric")
    profiles = _index(folder, "monthly_scenarios", "scenario", "month")
    annual = _index(folder, "annual", "scenario")
    bridges = (_index(folder, "revision_bridge", "year")
               if (folder / "revision_bridge.csv").exists() else None)
    months = [f"{year}-{n:02}" for year in YEARS for n in range(1, 13)]
    actual = {m for (m, _, _), x in plan.items() if x["status"] == "RTN_actual"}
    _require(actual == set(months[:len(actual)]) and len(actual) >= 11, "RTN actuals must be consecutive")
    _require(len(plan) == 24*81 and len(totals) == 2*81 and len(profiles) == 72
             and set(annual) == {(s,) for s in SCENARIOS}, "Incomplete or unsupported house horizon")
    sums = {}
    for key, x in weights.items():
        m, block, rubric = key
        driver = "revenue" if block == "revenue" and rubric in policy["taxes"] else (
            rubric if block == "expenditure" and rubric in ("rgps", "bpc") else None)
        w = float(x["weight"])
        _require(m not in actual and x["driver"] == driver and plan[key]["role"] == "leaf"
                 and 0 <= w <= 1, f"Ineligible allocation: {key}")
        sums[m[:4], driver] = sums.get((m[:4], driver), 0.) + w
    summary = {}
    for y in YEARS:
        p = policy["years"][y]
        count = sum(m.startswith(y) and m not in actual for m in months)
        for driver in DRIVERS[2:]:
            _close(sums.get((y, driver), 0), int(count > 0), f"Allocation {y} {driver}", 1e-10)
        reduction = -float(totals[y, "revenue", "net"]["calibration"])
        revision = reduction - p["revenue"] if count else 0.
        gap = float(totals[y, "balance", "primary"]["annual"]) - p["gdp"] * p["primary_pct"] / 100
        if bridges is not None:
            bridge = bridges[y,]
            _close(count, bridge["remaining_months"], f"Remaining months {y}")
            # The bridge shows primary impact. The workbook shows a tax reduction.
            _close(-revision, bridge["revision_primary"], f"Revision sign {y}", 1e-9)
            _close(gap, bridge["minus_forecast"], f"Outturn vs original target {y}")
        if count:
            _close(gap, 0, f"Open-year anchor {y}")
        else:
            _close(reduction, 0, f"Closed-year tax reduction {y}")
        summary[y] = {"open_months": count, "tax_revision_brl_bn": 0. if abs(revision) < 1e-11 else revision,
                      "outturn_minus_anchor_brl_bn": None if count else gap}
    return policy, plan, weights, totals, profiles, annual, months, actual, summary


def _lines(wb, totals):
    # Category columns are fixed by the template, never by input CSV order.
    by_name = {}
    for y, block, rubric in totals:
        if y != YEARS[0]:
            continue
        name = {"rgps": "RGPS receipts" if block == "revenue" else "RGPS benefits",
                "total": "Total spending"}.get(rubric, rubric.replace("_", " "))
        by_name[block, name] = rubric
    lines = {}
    sheet = wb["Annual categories"]
    for j in range(4, 85):
        block, name, role = [sheet.cell(j+2, k).value for k in (2, 3, 4)]
        key = (block, by_name[block, name])
        _require(key not in lines and totals[YEARS[0], *key]["role"] == role, f"Category mismatch {name}")
        for tab in ("Bottom up", "By category", "Allocation"):
            _require(wb[tab].cell(5, j).value == name, f"{tab} column {col(j)}")
        lines[key] = j
    return lines


def _style_row(sheet, source, target):
    for j in range(2, 6):
        sheet.cell(target, j)._style = copy(sheet.cell(source, j)._style)
    sheet.row_dimensions[target].height = sheet.row_dimensions[source].height


def _drivers(wb, policy, summary, lines):
    cal, audit = wb["Calibration"], wb["Audit"]
    _style_row(cal, 18, 19)
    _style_row(audit, 6, 17)
    cal["B19"] = "Forecast months remaining"
    cal["E19"] = "Zero closes the year. Approved amounts above remain visible and no adjustment is applied."
    cal["E12"] = "Additional tax reduction from revisions. Negative amounts restore recurring revenue."
    audit["B6"] = "Forecast vs anchor / closed vs RTN (R$bn)"
    audit["E6"] = "An open year must match the anchor. A closed year must match the unadjusted RTN outturn."
    audit["B17"] = "Closed year less original anchor (R$bn)"
    audit["E17"] = "Forecast error for closed years only. The RTN outturn is never adjusted to the anchor."
    for j, y in enumerate(YEARS):
        c, a, b = "CD"[j], "EF"[j], "FI"[j]
        start = 6 + 12*j
        for row, name in enumerate(DRIVERS, 6):
            cal[c+str(row)] = policy["years"][y][name]
        cal[c+"19"] = f'=COUNTIF(\'Bottom up\'!C{start}:C{start+11},"Estimate")'
        cal[c+"12"] = summary[y]["tax_revision_brl_bn"]
        cal[c+"11"] = f"=IF({c}19>0,{c}8+{c}12,0)"
        flag = f"Calibration!{c}19>0"
        primary = f"'Annual Comparison'!{a}60"
        target = f"Calibration!{c}6*Calibration!{c}7/100"
        raw = f"'Annual categories'!{col(5+3*j)}{lines['balance','primary']+2}"
        audit[c+"6"] = f"={primary}-IF({flag},{target},{raw})"
        audit[c+"17"] = f'=IF({flag},"",{primary}-{target})'
        for row, driver in ((8,"rgps"), (9,"bpc")):
            delta = f"'Annual categories'!{b}{lines['expenditure',driver]+2}"
            audit[c+str(row)] = f"={delta}-IF({flag},Calibration!{c}{row+1},0)"


def _november(sheet, r):
    # BCB publishes headline, GDP and inputs to the adjusted measures on
    # different schedules. Use each complete pair independently. Through the
    # transition the demand proxy still uses the RTN cash concept.
    monthly = "'Monthly projection'!"
    start = 30 if sheet[f"B{r}"].value == "Own" else 54
    def trailing(c):
        return f"SUM({monthly}{c}{start}:{c}{start+10},{monthly}{c}29)"
    cash = trailing("F") + "-" + trailing("G")
    sheet[f"K{r}"] = "=Monthly!D367/1000"
    sheet[f"L{r}"] = f"=IF(ISNUMBER('Rolling 12m'!C367),'Rolling 12m'!C367/1000,{cash})"
    sheet[f"Y{r}"] = f"={cash}-L{r}"
    modeled = (f"L{r}", f"L{r}-Z{r}-AA{r}-R{r}+S{r}-T{r}",
               f"L{r}-Z{r}-AA{r}+Y{r}-SUM(U{r}:W{r})-Calibration!$C$14*(X{r}-Calibration!$C$15*K{r})")
    ready = []
    for c, b, i, expr in zip("CHK", "DEF", "GHI", modeled):
        balance, impulse = f"'% of GDP'!{c}367", f"'Fiscal Impulse'!{c}367"
        pair = f"COUNT({balance},{impulse})=2"
        ready.append(pair)
        sheet[b+str(r)] = f"=IF({pair},100*{balance},100*({expr})/K{r})"
        sheet[i+str(r)] = f"=IF({pair},{impulse},{b}{r-12}-{b}{r})"
    sheet[f"J{r}"] = (f'=IF(AND({",".join(ready)}),"Tracker | BCB and adjusted series",'
                      f'IF({ready[0]},"BCB headline | conditional adjustments","RTN | BCB pending, conditional adjustments"))')


def update_house(path, folder):
    """Update the staged file before calling fiscal_refresh.recalculate."""
    policy, plan, weights, totals, profiles, _, months, actual, summary = _release(folder)
    wb = load_workbook(path)
    lines = _lines(wb, totals)
    _drivers(wb, policy, summary, lines)
    base, alloc, result = (wb[name] for name in ("Bottom up", "Allocation", "By category"))
    for i, m in enumerate(months, 6):
        for sheet in (base, alloc, result):
            _require(sheet[f"B{i}"].value == m, f"{sheet.title} month {m}")
            sheet[f"C{i}"] = "RTN actual" if m in actual else "Estimate"
        for key, j in lines.items():
            x = plan[m, *key]
            _require((x["status"] == "RTN_actual") == (m in actual), f"Mixed outturn {m} {key}")
            if m in actual:
                _close(float(x["calibration"]), 0, f"RTN adjustment {m} {key}", 1e-9)
            addr = f"{col(j)}{i}"
            base[addr] = float(x["bottom_up"])
            w = weights.get((m, *key))
            alloc[addr] = float(w["weight"]) if w else None
            if x["role"] != "leaf":
                continue  # retain the template's linked memo and subtotal formulas
            formula = f"='Bottom up'!{addr}"
            if w:
                op, row = {"revenue": ("-",11), "rgps": ("+",9), "bpc": ("+",10)}[w["driver"]]
                c = "C" if m.startswith("2026") else "D"
                formula += f"{op}'Allocation'!{addr}*Calibration!${c}${row}"
            result[addr] = formula
    projection = wb["Monthly projection"]
    for i in range(30, 78):
        s, m = projection[f"B{i}"].value, projection[f"C{i}"].value
        row = profiles[s, m]
        projection[f"D{i}"] = row["status"]
        for j, key in enumerate(FLOW, 5):
            cell = projection.cell(i, j)
            if cell.data_type != "f":
                cell.value = float(row[key])
        if s == "2026E Own":
            # Match the signed model's positive cash profile even if RTN
            # records a negative correction to a particular dividend month.
            projection[f"P{i}"] = (f"=(SUM(Z30:Z41)-Calibration!$C$13)*MAX(0,Z{i})"
                                   '/SUMIF(Z30:Z41,">0")')
    rolling = wb["Forecast 12m"]
    for i in (40, 88):
        _require(rolling[f"C{i}"].value == "2026-11", "Unexpected forecast layout")
        _november(rolling, i)
    for i in range(41, 54):
        if rolling[f"C{i}"].value in actual:
            rolling[f"J{i}"] = "RTN cash | conditional GDP and adjustments"
    coverage = wb["Coverage"]
    coverage["B2"] = "RTN and BCB updates | other series as at 29 December 2026"
    coverage["C6"] = coverage["D6"] = max(actual)
    for i, c in ((7, "C"), (8, "D")):
        # The BCB job updates only Monthly!C:D, independently of RTN.
        last = wb["Monthly"].max_row
        coverage[f"C{i}"] = (f'=TEXT(LOOKUP(2,1/ISNUMBER(Monthly!{c}9:{c}{last}),'
                             f'Monthly!B9:B{last}),"YYYY-MM")')
        coverage[f"D{i}"] = max(actual)
        coverage[f"E{i}"] = f'=IF(C{i}>=D{i},"CURRENT","PENDING_RELEASE")'
        coverage[f"F{i}"] = "Historical tracker coverage. Conditional house inputs remain separate."
    wb.save(path)
    wb.close()
    return {"actual_through": max(actual), "years": summary}


def validate_house(path, folder):
    """Fail publication on any mismatch after LibreOffice cache transfer."""
    policy, plan, weights, totals, profiles, annual, months, actual, summary = _release(folder)
    wb = load_workbook(path, data_only=True)
    lines = _lines(wb, totals)
    checked = 0

    def check(tab, addr, expected, tol=TOL):
        nonlocal checked
        _close(wb[tab][addr].value, expected, f"{tab}!{addr}", tol)
        checked += 1

    for i, m in enumerate(months, 6):
        status = "RTN actual" if m in actual else "Estimate"
        for name in ("Bottom up", "Allocation", "By category"):
            sheet = wb[name]
            _require(sheet[f"B{i}"].value == m and sheet[f"C{i}"].value == status, f"{name} status {m}")
        for key, j in lines.items():
            x, addr = plan[m, *key], f"{col(j)}{i}"
            check("Bottom up", addr, x["bottom_up"], 1e-8)
            check("By category", addr, x["value_brl_bn"])
            w = weights.get((m, *key))
            if w:
                check("Allocation", addr, w["weight"], 1e-10)
            else:
                _require(wb["Allocation"][addr].value in (None, 0), f"Unexpected allocation {addr}")
    for j, y in enumerate(YEARS):
        for key, pos in lines.items():
            for k, field in enumerate(("bottom_up", "calibration", "annual"), 5+3*j):
                check("Annual categories", f"{col(k)}{pos+2}", totals[y, *key][field])
        c = "CD"[j]
        for i, field in enumerate(DRIVERS, 6):
            check("Calibration", c+str(i), policy["years"][y][field], 1e-10)
        check("Calibration", c+"12", summary[y]["tax_revision_brl_bn"], 1e-9)
        check("Calibration", c+"11", -float(totals[y, "revenue", "net"]["calibration"]))
        check("Calibration", c+"18", 0)
        check("Calibration", c+"19", summary[y]["open_months"])
        for i in range(6, 14):
            check("Audit", c+str(i), 0)
        if not summary[y]["open_months"]:
            check("Audit", c+"17", summary[y]["outturn_minus_anchor_brl_bn"])
    for i, key in enumerate(ASSUMPTIONS, 13):
        check("Calibration", f"C{i}", policy[key], 1e-11)
    for i, key in enumerate(policy["taxes"], 23):
        _require(wb["Calibration"][f"B{i}"].value == key, f"Tax code {key}")
        check("Calibration", f"C{i}", policy["taxes"][key]["elasticity"], 1e-11)
    for j, s in enumerate(SCENARIOS):
        c, year = col(3+j), s[:4]
        for t in range(12):
            m, r = f"{year}-{t+1:02}", 6+12*j+t
            x = profiles[s, m]
            _require([wb["Monthly projection"][f"{k}{r}"].value for k in "BCD"]
                     == [s, m, x["status"]], f"Projection status {s} {m}")
            for k, field in enumerate(FLOW, 5):
                check("Monthly projection", f"{col(k)}{r}", x[field])
        a = annual[s,]
        for k, field in enumerate(FLOW):
            check("Scenario rollup", c+str(k+6), a[field])
            if k < 34:
                check("Annual Comparison", c+str(k+57), a[field])
        if j:
            for k, field in IMPULSES.items():
                check("Annual Comparison", c+str(k), a[field], 1e-7)
        if j >= 2:
            december = 41 + 12*(j-2) + (24 if j >= 4 else 0)
            for k, field in zip("DEF", ("primary","struct","demand")):
                check("Forecast 12m", k+str(december), 100*float(a[field])/float(a["gdp"]))
            for k, field in zip("GHI", IMPULSES.values()):
                check("Forecast 12m", k+str(december), a[field])
    rolling = wb["Forecast 12m"]
    for r in (40, 88):
        check("Forecast 12m", f"K{r}", wb["Monthly"]["D367"].value/1000.)
        for c, b, i in zip("CHK", "DEF", "GHI"):
            ratio = wb["% of GDP"][c+"367"].value
            impulse = wb["Fiscal Impulse"][c+"367"].value
            if type(ratio) in (float,int) and type(impulse) in (float,int):
                check("Forecast 12m", b+str(r), 100*ratio)
                check("Forecast 12m", i+str(r), impulse)
    for r in (*range(40,54), *range(88,102)):
        for b, i in zip("DEF", "GHI"):
            expected = rolling[b+str(r-12)].value - rolling[b+str(r)].value
            check("Forecast 12m", i+str(r), expected, 1e-7)
    status = rolling["J40"].value
    for i, c in ((7, "C"), (8, "D")):
        last = max(r for r in range(9, wb["Monthly"].max_row+1)
                   if type(wb["Monthly"][f"{c}{r}"].value) in (float, int))
        month = wb["Monthly"][f"B{last}"].value.strftime("%Y-%m")
        _require(wb["Coverage"][f"C{i}"].value == month, f"Stale BCB coverage {c} {month}")
    wb.close()
    return {"status": "PASS", "numeric_checks": checked, "actual_through": max(actual),
            "november_2026": status, "years": summary}
