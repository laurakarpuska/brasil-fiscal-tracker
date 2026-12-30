"""One RTN download, both analysts' workbooks, one validated publication.

Run locally: python fiscal_refresh/run.py [--rtn official.xlsx] [--dry-run].
The GitHub workflow commits only after this process exits successfully.
"""
import argparse
import gc
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
REV=ROOT/"siga_short_term/annual_revenue"
INTEGRATED=REV/"integrated"
PRESENTATION=INTEGRATED/"presentation"
STRUCTURAL=ROOT/"fiscal_impulse/monthly"
sys.path[:0]=[str(INTEGRATED),str(REV),str(PRESENTATION),str(STRUCTURAL)]
import monitor
import model as model
from rtn_source import read_table, discover, download
from update_fiscal import update, fetch_ancillary
from refresh_wide import refresh
from recalculate import recalculate
from validate_release import validate_forecast, validate_structural, structural_manual_snapshot, validate_manual
import house
from house_workbook import update_house, validate_house

STATE=HERE/"state.json"
GDP=HERE/"source_bcb_gdp.csv"
ALLOCATION=HERE/"gdp_allocation.csv"
STRUCT_XLSX=STRUCTURAL/"Brasil_Impulso_Fiscal_12m.xlsx"
WIDE_XLSX=PRESENTATION/"Brasil_Fiscal_Forecast.xlsx"


def load_json(path,default=None):
    return json.loads(path.read_text()) if path.exists() else default


def archives(root):
    return [(load_json(p),p.parent) for p in root.glob("*/manifest.json")]


def fingerprint():
    overrides=load_json(INTEGRATED/"inputs/approved_overrides.json",{})
    d={**model.D,**overrides.get("expense",{})}
    a={**model.A,**overrides.get("revenue",{})}
    d.update({k:a[k] for k in ("gdp_2026","gdp_2027")})
    ledger=model.load(INTEGRATED/"inputs/reviewed_revenue_policy_2027.csv")
    return hashlib.sha256(json.dumps({"expense":d,"revenue":a,"ledger":ledger},sort_keys=True).encode()).hexdigest()

def should_skip(state,sha,release_name,force=False):
    return (not force and state.get("integrated_release")==release_name
            and state.get("workbook_sha256")==sha and not state.get("pending_sources"))


def copy_archives(source,destination):
    if source.exists():shutil.copytree(source,destination)
    else:destination.mkdir(parents=True)


def publish_archives(staged,destination):
    destination.mkdir(parents=True,exist_ok=True)
    for sub in sorted(staged.iterdir()):
        if sub.is_dir() and not (destination/sub.name).exists():
            shutil.move(str(sub),str(destination/sub.name))


def gdp_file(prior,ancillary,out,cutoff):
    with prior.open(newline="") as f:
        series={r["period"]:float(r["value_brl_mn"]) for r in csv.DictReader(f)}
    before=series.copy()
    for k,v in ancillary.get("D",{}).items():
        if k<=cutoff:
            if not isinstance(v,(int,float)) or v<=0:raise ValueError(f"Invalid BCB GDP at {k}")
            series[k]=float(v)
    with out.open("w",newline="") as f:
        writer=csv.writer(f);writer.writerow(["period","value_brl_mn"])
        writer.writerows(sorted(series.items()))
    return series!=before, min(max(series),cutoff)


def recover_validated_rtn(raw_path, old_archives, state, latest, catalog_month, catalog, source_dir):
    """An older CKAN file cannot roll back the model or block companion updates."""
    release=state.get("integrated_release")
    sha=state.get("workbook_sha256")
    if (state.get("validation")!="PASS" or state.get("rtn_month")!=latest
            or not sha or not any(d.name==release and m["workbook_sha256"]==sha
                                  and m["latest_rtn_month"]==latest for m,d in old_archives)):
        raise ValueError("No validated RTN release matching state and archive")
    archived=source_dir/f"{latest}_{sha[:12]}.xlsx"
    if not archived.is_file() or house.digest(archived)!=sha:
        raise ValueError("Archived RTN missing or altered")
    shutil.copyfile(archived,raw_path)
    official=read_table(raw_path)
    if max(official)!=latest:
        raise ValueError("Archived RTN coverage mismatch")
    return official,dict(source=f"fiscal_refresh/sources/rtn/{archived.name}",
                         source_modified=state.get("source_modified"),workbook_sha256=sha,
                         catalog_month=catalog_month,catalog_workbook_sha256=catalog["workbook_sha256"],
                         catalog_url=catalog["source"],rtn_mode="validated_archive_catalog_behind")


def execute(args):
    state=load_json(STATE,{})
    with tempfile.TemporaryDirectory(prefix="fiscal-refresh-") as t:
        stage=Path(t)
        raw_path=stage/(args.rtn.name if args.rtn else "official_rtn.xlsx")
        if args.rtn:
            shutil.copy2(args.rtn,raw_path)
            provenance={"source":args.source or args.rtn.name,"source_modified":None,
                        "workbook_sha256":hashlib.sha256(raw_path.read_bytes()).hexdigest()}
        else:
            resource=discover()
            provenance=download(raw_path,resource)
        official=read_table(raw_path);cutoff=max(official);sha=provenance["workbook_sha256"]
        if cutoff>"2027-12":
            raise ValueError("RTN beyond supported 2026–27 forecast horizon; extend assumptions and layout first")
        old_archives=archives(INTEGRATED/"releases")
        latest=max((m["latest_rtn_month"] for m,_ in old_archives),default="2026-10")
        if cutoff<latest:
            if args.rtn:raise ValueError(f"Refusing local rollback: {cutoff} < {latest}")
            print(f"Official catalog still at {cutoff}. Retaining validated RTN {latest} and checking companion inputs.")
            official,provenance=recover_validated_rtn(raw_path,old_archives,state,latest,cutoff,
                                                      provenance,HERE/"sources"/"rtn")
            cutoff=max(official)
            sha=provenance["workbook_sha256"]
        house.policy()
        if cutoff < state.get("rtn_month",""):
            raise ValueError("RTN older than current calibrated vintage")
        # SGS/ANP can revise independently of the RTN hash. Recheck sources
        # before deciding that there are no changed inputs.
        new_releases=stage/"integrated_releases"
        copy_archives(INTEGRATED/"releases",new_releases)
        release=monitor.run(raw_path.read_bytes(),provenance["source"],args.asof,
                            provenance.get("source_modified"),release_root=new_releases)
        created=release is not None
        if not created:
            same=[(m,d) for m,d in archives(new_releases)
                  if m["workbook_sha256"]==sha and m["assumption_sha256"]==fingerprint()]
            if not same:raise ValueError("Integrated release not available for the exact official workbook and assumptions")
            release=max(same,key=lambda x:x[0]["archived_utc"])[1]
        meta=load_json(release/"manifest.json")
        if meta["latest_rtn_month"]!=cutoff:raise ValueError("RTN cutoff differs between models")
        prior=meta["previous_vintage"]
        prior_path=(INTEGRATED/"vintages"/prior/"monthly_plan.csv") if (INTEGRATED/"vintages"/prior/"monthly_plan.csv").exists() else new_releases/prior/"monthly_plan.csv"
        if not prior_path.exists():raise FileNotFoundError(f"Missing frozen previous plan {prior}")
        calibrated=stage/"house"/house.name(release)
        current=house.STORE/calibrated.name
        if state.get("house_release"):
            previous=house.STORE/state["house_release"]
            house.check_archive(previous)
            # A force refresh or a later BCB/ANP print is not a new RTN vintage.
            # Keep the original variance comparator in this case.
            comparison=state["previous_vintage"] if previous==current else previous.name
            if (house.STORE/comparison).is_dir():
                house.check_archive(house.STORE/comparison)
                prior=comparison
                prior_path=house.STORE/prior/"monthly_plan.csv"
            elif comparison!=prior:
                raise ValueError("Missing previous calibrated plan")
        if args.replay_signed:
            if release.name!=house.policy()['release'] or not args.rtn or args.ancillary_json:
                raise ValueError("Replay requires the signed-off November RTN, without fixtures")
            ancillary={}
            warnings=["Replayed signed RTN with archived companion series. No live companion download."]
        elif args.ancillary_json:
            ancillary=load_json(args.ancillary_json)
            warnings=["Ancillary sources supplied from local fixture; not a live download."]
        else:
            ancillary,warnings=fetch_ancillary(cutoff)
        if provenance.get("catalog_month"):
            warnings.append(f"CKAN at {provenance['catalog_month']}. RTN {cutoff} retained from the validated archive.")
        staged_gdp=stage/"source_bcb_gdp.csv"
        gdp_changed,gdp_cutoff=gdp_file(GDP,ancillary,staged_gdp,cutoff)
        staged_struct=stage/STRUCT_XLSX.name;staged_wide=stage/WIDE_XLSX.name
        shutil.copy2(STRUCT_XLSX,staged_struct);shutil.copy2(WIDE_XLSX,staged_wide)
        frozen_manual=structural_manual_snapshot(staged_struct)
        structural=update(staged_struct,official=official,ancillary=(ancillary,warnings))
        # If BCB/ANP lagged, retry later, but do not create a meaningless daily commit.
        same_release=state.get("integrated_release")==release.name and state.get("workbook_sha256")==sha
        if (same_release and not created and not structural["changes"] and not gdp_changed and not args.force
                and state.get("house_release")==calibrated.name and state.get("house_policy_sha256")==house.POLICY_SHA):
            print(f"No changed inputs; pending sources: {state.get('pending_sources',[])}")
            return None
        validate_manual(staged_struct,frozen_manual)
        bridge=house.build(release,raw_path,calibrated,model)
        house.check_archive(calibrated)
        if current.exists():
            house.check_archive(current)
            if load_json(current/"manifest.json")!=load_json(calibrated/"manifest.json"):
                raise ValueError("Rebuild differs from frozen calibrated vintage, inspect before promotion")
        update_house(staged_struct,calibrated)
        frozen_manual=structural_manual_snapshot(staged_struct)
        payload=stage/"wide.json"
        subprocess.run([sys.executable,str(PRESENTATION/"prepare_wide.py"),str(raw_path),
                        str(ALLOCATION),str(staged_gdp),str(calibrated/"monthly_plan.csv"),
                        str(prior_path),str(payload)],check=True)
        data=load_json(payload);data["prior_vintage"]=prior
        data["asof"]=args.asof;payload.write_text(json.dumps(data,ensure_ascii=False))
        refresh(payload,release/"benchmark_comparison.csv",staged_wide)
        gc.collect()  # Release openpyxl workbook cycles before launching Calc.
        recalculate(staged_struct)
        gc.collect()
        recalculate(staged_wide)
        sv=validate_structural(staged_struct,official,frozen_manual)
        fv=validate_forecast(staged_wide,data)
        hv=validate_house(staged_struct,calibrated)
        for x in house.read(calibrated/"monthly_plan.csv"):
            if x['block']=='balance':
                wide=next(r for r in data["rows"] if r["month"]==x["month"])
                house.eq(wide["values"]["primary"]/1000,float(x["value_brl_bn"]),"Tracker link "+x["month"],1e-6)
        pending=[k for k,v in structural["source_coverage"].items() if v is None or v<cutoff]
        if gdp_cutoff<cutoff and "bcb_gdp" not in pending:pending.append("bcb_gdp")
        # RTN table rows 6–8 can be officially blank until BCB data are released.
        # A later official workbook hash will trigger a fresh ingest even if
        # the reference month has not changed.
        result={"rtn_month":cutoff,"asof":args.asof,**provenance,
                "integrated_release":release.name,"previous_vintage":prior,
                "source_coverage":structural["source_coverage"],"gdp_observed_through":gdp_cutoff,
                "pending_sources":pending,"warnings":warnings,"structural":sv,"forecast":fv,
                "fuel_carryover_requires_review":meta.get("fuel_carryover_requires_update",False),
                "house_release":calibrated.name,"house_policy_sha256":house.POLICY_SHA,
                "revision_bridge":bridge,"house_workbook":hv,"validation":"PASS",
                "annual_structural_scenarios":"RTN cash updated. Conditional macro and classification inputs as of "+house.policy()["as_of"]}
        # Preserve the existing revenue-only scoring archive; it receives the
        # exact same downloaded bytes and never independently queries CKAN.
        legacy=stage/"legacy_releases"
        copy_archives(REV/"releases",legacy)
        cmd=[sys.executable,str(REV/"update_release.py"),"--xlsx",str(raw_path),
             "--asof",args.asof,"--source",provenance["source"],"--release-root",str(legacy)]
        if provenance.get("source_modified"):cmd+=["--modified",provenance["source_modified"]]
        subprocess.run(cmd,check=True)
        print(json.dumps(result,indent=2,ensure_ascii=False))
        if args.dry_run:
            print("DRY RUN PASS: no repository files replaced.")
            if args.report:args.report.write_text(json.dumps(result,indent=2)+"\n")
            return result
        # All accounting, coverage, spreadsheet caches, and model checks have
        # passed. Only now promote staged output to the working tree.
        publish_archives(calibrated.parent,house.STORE)
        publish_archives(new_releases,INTEGRATED/"releases")
        publish_archives(legacy,REV/"releases")
        shutil.copy2(staged_struct,STRUCT_XLSX);shutil.copy2(staged_wide,WIDE_XLSX)
        shutil.copy2(staged_gdp,GDP)
        official_dir=HERE/"sources"/"rtn";official_dir.mkdir(parents=True,exist_ok=True)
        raw_archive=official_dir/f"{cutoff}_{sha[:12]}.xlsx"
        if not raw_archive.exists():shutil.copy2(raw_path,raw_archive)
        STATE.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
        print("PASS: both trackers and all release archives ready for one Git commit.")
        return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--rtn",type=Path);p.add_argument("--source")
    p.add_argument("--asof",default=datetime.now(timezone.utc).date().isoformat())
    p.add_argument("--replay-signed",action="store_true",help="Use the signed November RTN and existing workbook companion data")
    p.add_argument("--ancillary-json",type=Path,help="Offline fixture only; requires --dry-run")
    p.add_argument("--dry-run",action="store_true");p.add_argument("--force",action="store_true")
    p.add_argument("--report",type=Path,help="Optional dry-run report path")
    args=p.parse_args()
    if args.ancillary_json and not args.dry_run:p.error("Local ancillary fixtures are for dry-run tests only")
    execute(args)


if __name__=="__main__":main()
