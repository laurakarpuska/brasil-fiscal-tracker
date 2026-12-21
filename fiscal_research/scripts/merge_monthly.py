"""Combine official RTN and BCB monthly series without filling missing observations."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def merge(rtn_path, recon_path, bcb_path, out):
    rtn = read(rtn_path)
    recon = {r["month"]: r for r in read(recon_path)}
    bcb = {r["month"]: r for r in read(bcb_path)}
    rows = []
    for r in rtn:
        month = r["month"]
        if month not in recon or month not in bcb:
            continue
        c, b = recon[month], bcb[month]
        keys = ("gc_primary_balance_brl_million", "gdp_12m_brl_million", "gdp_monthly_brl_million")
        if any(not b[k] for k in keys):
            continue
        rev, spend, above = (float(r[k]) for k in
            ("net_revenue_brl_mn", "primary_expenditure_brl_mn", "primary_balance_above_line_brl_mn"))
        if abs(rev-spend-above) > 0.02:
            raise ValueError("RTN identity mismatch " + month)
        rows.append(dict(month=month, net_revenue_brl_mn=r["net_revenue_brl_mn"],
            primary_expenditure_brl_mn=r["primary_expenditure_brl_mn"],
            primary_above_brl_mn=r["primary_balance_above_line_brl_mn"],
            rtn_below_brl_mn=c["primary_balance_below_line_brl_mn"],
            bcb_primary_brl_mn=b["gc_primary_balance_brl_million"],
            gdp_monthly_brl_mn=b["gdp_monthly_brl_million"], gdp_12m_brl_mn=b["gdp_12m_brl_million"]))
    if not rows or len({r["month"] for r in rows}) != len(rows):
        raise ValueError("Empty or duplicate monthly data")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "official_monthly.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return {"first": rows[0]["month"], "last": rows[-1]["month"], "rows": len(rows),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("rtn", "reconciliation", "bcb", "out"):
        p.add_argument("--"+key, type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(merge(a.rtn, a.reconciliation, a.bcb, a.out), indent=2))
