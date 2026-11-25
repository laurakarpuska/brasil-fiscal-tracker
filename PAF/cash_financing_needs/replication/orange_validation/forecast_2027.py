"""Provisional 2027 scenario. Edit assumptions after RMD/PAF or team forecast revisions.
Not a full contractual forecast. Rates in fractions; primary in percent of GDP.
"""
import argparse,csv,json
from pathlib import Path
def calculate(x):
    w=[x["weight_"+k] for k in ("selic","fixed","price","fx")]
    if abs(sum(w)-1)>0.00001 or min(w)<0: raise ValueError("Invalid weights")
    if min(x["gdp"],x["average_dpf"],x["paf_service"])<=0: raise ValueError("Invalid denominators")
    rates=[x["selic"],x["fixed_cost"],(1+x["ipca"])*(1+x["real_cost"])-1,x["fx_total_cost"]]
    j=x["average_dpf"]*sum(i*k for i,k in zip(w,rates))
    service=100*x["book_maturities"]/x["gdp"]
    share=x["paf_interest"]/x["paf_service"]
    if not 0<=share<=1: raise ValueError("Invalid PAF share")
    return dict(year=2027,accrued_bn=j,accrued_pct=100*j/x["gdp"],cash_gfn_proxy_pct=service+x["primary_deficit"],interest_payments_scenario_pct=service*share,amortization_scenario_pct=service*(1-share),primary_deficit_pct=x["primary_deficit"],status="provisional book-maturity scenario")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--inputs",type=Path,default=Path(__file__).with_name("forecast_assumptions_2027.csv"))
    p.add_argument("--out",type=Path,default=Path(__file__).parent/"outputs"/"forecast_2027.csv")
    a=p.parse_args()
    with a.inputs.open() as f: x={r["parameter"]:float(r["value"]) for r in csv.DictReader(f)}
    result=calculate(x)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=result.keys());writer.writeheader();writer.writerow(result)
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
