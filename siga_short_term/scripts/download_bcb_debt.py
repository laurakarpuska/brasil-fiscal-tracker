#!/usr/bin/env python3
"""Freeze official monthly DLSP stocks/ratios and end-period USD rates.

New downloads are written to a new directory. --from-bundle rebuilds monthly.csv
from verified original bytes without accessing the network or changing retrieval
timestamps. The GDP panel remains an explicit, separately hashed input.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import datetime as dt
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys
from urllib import request

from download_bcb import fetch_series, json_write, month_range, parse_series

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "config" / "bcb_debt_series.json"
DEFAULT_GDP = ROOT / "data" / "bcb" / "bcb_monthly.csv"


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def fetch_metadata(spec: dict, timeout: float) -> tuple[dict, bytes, dict]:
    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    with request.urlopen(spec["metadata_url"], timeout=timeout) as response:
        raw = response.read(5_000_001)
        status = response.status
    if len(raw) > 5_000_000 or not raw:
        raise ValueError(f"Invalid metadata response size for SGS {spec['code']}")
    return spec, raw, {"source_url": spec["metadata_url"], "retrieved_at_utc": stamp,
                       "timestamp_basis": "UTC immediately before HTTP request",
                       "http_status": status}


def check_ratios(config: dict, values: dict[int, dict[str, Decimal]], gdp_panel: Path) -> tuple[list[dict], dict]:
    raw = gdp_panel.read_bytes()
    column = config["gdp_denominator"]["column"]
    rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    if not rows or "month" not in rows[0] or column not in rows[0]:
        raise ValueError("GDP panel lacks month or configured GDP column")
    gdp = {}
    for row in rows:
        month = row["month"]
        if month in gdp:
            raise ValueError(f"Duplicate month in GDP panel: {month}")
        if row[column]:
            value = Decimal(row[column])
            if not value.is_finite() or value <= 0:
                raise ValueError(f"Invalid GDP denominator at {month}")
            gdp[month] = value
    checks = []
    tolerance = Decimal(config["ratio_tolerance_pp"])
    for scope in ("government_federal_and_central_bank", "consolidated_public_sector"):
        specs = {s["unit"]: s for s in config["series"] if s["scope"] == scope}
        stock = values[specs["BRL_million"]["code"]]
        ratio = values[specs["percent_gdp"]["code"]]
        months = sorted(stock.keys() & ratio.keys() & gdp.keys())
        if not months:
            raise ValueError(f"No common months for debt-ratio validation: {scope}")
        gaps = {m: 100 * stock[m] / gdp[m] - ratio[m] for m in months}
        max_month = max(gaps, key=lambda m: abs(gaps[m]))
        last = months[-1]
        failures = [{"month": m, "derived_minus_published_pp": format(gaps[m], "f")}
                    for m in months if abs(gaps[m]) > tolerance]
        checks.append({"scope": scope, "stock_code": specs["BRL_million"]["code"],
                       "ratio_code": specs["percent_gdp"]["code"], "gdp_code": 4382,
                       "formula": "100 * stock / rolling_12m_GDP",
                       "tolerance_absolute_pp": str(tolerance),
                       "observations_checked": len(months), "first_month": months[0], "last_month": last,
                       "max_absolute_gap_pp": format(abs(gaps[max_month]), "f"),
                       "max_gap_month": max_month,
                       "latest": {"month": last, "stock_brl_million": str(stock[last]),
                                  "gdp_brl_million": str(gdp[last]),
                                  "published_pct_gdp": str(ratio[last]),
                                  "derived_pct_gdp": format(100 * stock[last] / gdp[last], "f")},
                       "failures": failures, "status": "pass" if not failures else "fail"})
    provenance = {"source_file": str(gdp_panel.resolve()), "sha256": sha256(raw),
                  "bytes": len(raw), "code": 4382, "column": column,
                  "first_month": min(gdp), "last_month": max(gdp),
                  "values_retrieved_again": False}
    old_manifest = gdp_panel.parent / "manifest.json"
    if old_manifest.is_file():
        source_manifest = json.loads(old_manifest.read_text(encoding="utf-8"))
        matches = [s for s in source_manifest.get("series", []) if s.get("code") == 4382]
        if matches:
            provenance["original_source"] = matches[0]
    return checks, provenance


def write_readme(output: Path, report: dict) -> None:
    table = ["| SGS | Coluna | Unidade | Primeiro mês | Último mês | Observações |",
             "|---|---|---|---|---|---|"]
    for item in report["series"]:
        table.append(f"| {item['code']} | `{item['column']}` | {item['unit']} | {item['first_month']} | {item['last_month']} | {item['observation_count']} |")
    text = f"""# DLSP e câmbio — coleta {report['as_of_date']}

`monthly.csv` contém valores mensais originais do BCB, sem inverter sinais nem
preencher faltas. Os JSON em `raw/` preservam os bytes recebidos. O manifesto
registra URLs, datas reais de aquisição, SHA-256 e limites observados da história.
Os arquivos em `metadata/` preservam os metadados consultados na mesma coleta.

{chr(10).join(table)}

## Conceito e denominador

A DLSP é o estoque de dívida líquida no fim do mês. Para expressá-la em % do PIB,
divide-se esse estoque pelo PIB corrente acumulado nos últimos 12 meses. Não se
somam 12 estoques mensais. Governo federal + BCB e setor público consolidado são
perímetros distintos; a DLSP não é sinônimo de dívida mobiliária líquida.

Conferimos `100 * estoque / SGS4382` contra os dois percentuais oficiais em todos
os meses comuns. `ratio_checks.json` e o manifesto mostram as diferenças e a
tolerância de 0,005 ponto percentual, compatível com a divulgação em duas casas.
O PIB é uma entrada congelada separada, `data/bcb/bcb_monthly.csv`, identificada
por hash; esta coleta não o altera nem baixa outra versão silenciosamente.

Os estoques mudam pelo resultado nominal e também por ajustes de câmbio,
paridade de moedas externas, reconhecimento de dívidas, privatizações e outros
ajustes patrimoniais. A razão dívida/PIB também muda com o denominador. Uma ponte
baseada apenas no nominal deixa esses ajustes sem explicação.

## Cobertura e câmbio

O consolidado segue o perímetro sem Petrobras e Eletrobras, com exclusões
retroativas a dezembro de 2001, segundo os catálogos BCB. Uma série consolidada
mais antiga com outra cobertura não foi emendada a esta história.

O mês inicial do catálogo pode diferir da primeira observação da API; o
manifesto preserva ambos. Nesta coleta, SGS4503 começa efetivamente em janeiro
de 2002, apesar de o catálogo indicar dezembro de 2001; SGS4468 começa em
fevereiro de 1991, apesar de o catálogo indicar janeiro. Essas faltas não foram
preenchidas. A data `01/MM/AAAA` na API é o rótulo mensal, não uma mudança do
conceito econômico de estoque no fim do mês.

SGS3696 é dólar **venda, fim de período**, confirmado no próprio SGS. SGS3695 é
**compra, fim de período**, e SGS3698 é venda, média do período. Ambos os câmbios
de fim de mês foram preservados; o modelo usa **compra** por convenção do
[manual fiscal BCB](https://www.bcb.gov.br/ftp/infecon/Estatisticasfiscais.pdf),
que converte haveres e obrigações externos pela taxa de compra de fim de período.
O câmbio de venda fica disponível para transparência. A série cambial
original usa unidades monetárias correntes por US$; somente a partir de julho
de 1994 corresponde a R$/US$. O nome de coluna `usd_brl_sell_eop` identifica seu
uso no modelo moderno; não implica que toda a história desde 1953 esteja em
reais. O mesmo cuidado vale para `usd_brl_buy_eop`. Não calcular retornos ingênuos
atravessando reformas monetárias.

## Versão e diferença entre publicações

Esta é a história revisada disponível nas datas de aquisição registradas, não
um painel de versões disponíveis em cada mês histórico. `dataFinal` limita o
mês observado; não reproduz automaticamente a informação que existia naquela
data. Backtests que a usem precisam informar essa limitação.

Para setembro de 2026, o texto BCB divulgado em 29/10/2026 informa déficit
nominal consolidado em 12 meses de **9,51% do PIB**, enquanto o painel SGS5727
congelado neste projeto apresenta **9,52%**. Mantemos os valores de cada fonte.
Não substituímos observações para forçar igualdade. A diferença de publicação
deve ser acompanhada, sem atribuir uma causa não comprovada.

Fontes: [catálogos BCB](https://dadosabertos.bcb.gov.br/),
[nota fiscal de 29/10/2026](https://www.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/202610_Texto_de_estatisticas_fiscais.pdf),
[SGS3696](https://www3.bcb.gov.br/sgspub/consultarvalores/consultarValoresSeries.do?hdOidSeriesSelecionadas=3696&method=consultarGraficoPorId).
As URLs específicas dos quatro estoques/percentuais constam do manifesto.

## Reprodução

A partir da raiz do repositório, para reconstruir os valores a partir dos bytes
congelados, sem nova consulta à API:

```bash
python siga_short_term/scripts/download_bcb_debt.py --as-of {report['as_of_date']} --from-bundle siga_short_term/data/bcb_debt/{report['as_of_date']} --out /tmp/bcb_debt_rebuild
```

Para uma coleta atualizada, omitir `--from-bundle`, fornecer a nova `--as-of` e
usar uma pasta nova em `--out`. Atualizar explicitamente `--gdp-panel` se outra
versão do PIB for desejada. O script recusa sobrescrever uma coleta existente.
"""
    (output / "README.md").write_text(text, encoding="utf-8")


def build_bundle(config: dict, downloads: list[tuple], metadata: list[tuple],
                 output: Path, as_of: dt.date, gdp_panel: Path,
                 attachments: list[tuple[dict, bytes]] | None = None) -> dict:
    if output.exists():
        raise FileExistsError(f"Output already exists: {output}")
    expected = {s["code"] for s in config["series"]}
    supplied = [spec["code"] for spec, _, _ in downloads]
    if set(supplied) != expected or len(supplied) != len(expected):
        raise ValueError("Supply exactly one response for every configured series")
    metadata_by_code = {s["code"]: (raw, provenance) for s, raw, provenance in metadata}
    if set(metadata_by_code) != expected:
        raise ValueError("Metadata is required for each configured series")
    values = {}
    for spec, raw, provenance in downloads:
        if raw is None:
            raise ValueError(f"Missing response for SGS {spec['code']}: {provenance}")
        if not provenance.get("source_url") or not provenance.get("retrieved_at_utc"):
            raise ValueError("An original source URL and acquisition timestamp are required")
        values[spec["code"]] = parse_series(raw, as_of)
    checks, gdp_provenance = check_ratios(config, values, gdp_panel)
    (output / "raw").mkdir(parents=True)
    (output / "metadata").mkdir()
    inventory = []
    for spec, raw, provenance in downloads:
        code = spec["code"]
        series = values[code]
        first, last = min(series), max(series)
        meta_raw, meta_provenance = metadata_by_code[code]
        if not meta_provenance.get("source_url") or not meta_provenance.get("retrieved_at_utc"):
            raise ValueError(f"Metadata acquisition provenance missing for {code}")
        raw_name, metadata_name = f"raw/{code}.json", f"metadata/{code}.html"
        (output / raw_name).write_bytes(raw)
        (output / metadata_name).write_bytes(meta_raw)
        meta_start = spec["metadata_start_month"]
        record = {**spec, **provenance,
                  "raw_file": raw_name, "sha256": sha256(raw), "bytes": len(raw),
                  "observation_count": len(series), "first_month": first, "last_month": last,
                  "latest_value": format(series[last], "f"),
                  "internal_missing_months": sorted(set(month_range(first, last)) - series.keys()),
                  "metadata_months_before_first_observation": [m for m in month_range(meta_start, first) if m < first],
                  "metadata": {**meta_provenance, "file": metadata_name,
                               "sha256": sha256(meta_raw), "bytes": len(meta_raw)}}
        inventory.append(record)
    all_months = sorted({m for series in values.values() for m in series})
    grid = month_range(all_months[0], all_months[-1])
    panel = output / "monthly.csv"
    with panel.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["month"] + [s["column"] for s in config["series"]])
        writer.writeheader()
        for month in grid:
            row = {"month": month}
            for spec in config["series"]:
                value = values[spec["code"]].get(month)
                row[spec["column"]] = format(value, "f") if value is not None else ""
            writer.writerow(row)
    saved_attachments = []
    for info, raw in attachments or []:
        name = Path(info["file"]).name
        if name != info["file"]:
            raise ValueError("Attachment paths must be basenames")
        dest = "metadata/" + name
        (output / dest).write_bytes(raw)
        saved_attachments.append({**info, "file": dest, "sha256": sha256(raw), "bytes": len(raw)})
    json_write(output / "ratio_checks.json", {"gdp_input": gdp_provenance, "checks": checks})
    json_write(output / "config_snapshot.json", config)
    report = {"status": "complete" if all(c["status"] == "pass" for c in checks) else "ratio_check_failed",
              "as_of_date": as_of.isoformat(),
              "bundle_built_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "source": config["source"], "series_count": len(inventory), "series": inventory,
              "sign_convention": config["sign_convention"], "vintage_note": config["vintage_note"],
              "gdp_input": gdp_provenance, "ratio_checks": checks,
              "panel": {"file": "monthly.csv", "sha256": sha256(panel.read_bytes()),
                        "rows": len(grid), "first_month": grid[0], "last_month": grid[-1],
                        "missing_policy": "blank; no zero fill, interpolation or extrapolation"},
              "config_snapshot": {"file": "config_snapshot.json", "sha256": sha256((output / "config_snapshot.json").read_bytes())},
              "attachments": saved_attachments, "forecast_produced": False}
    json_write(output / "manifest.json", report)
    write_readme(output, report)
    return report


def load_bundle(bundle: Path, config: dict, as_of: dt.date) -> tuple[list, list, list]:
    report = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    if report["as_of_date"] != as_of.isoformat():
        raise ValueError("--as-of must equal the original bundle cutoff when reusing bytes")
    actual_config = (bundle / "config_snapshot.json").read_bytes()
    if sha256(actual_config) != report["config_snapshot"]["sha256"] or json.loads(actual_config) != config:
        raise ValueError("Config differs from the original bundle; use its config_snapshot.json")
    by_code = {s["code"]: s for s in report["series"]}
    downloads, metadata, attachments = [], [], []
    for spec in config["series"]:
        info = by_code[spec["code"]]
        raw = (bundle / info["raw_file"]).read_bytes()
        meta = info["metadata"]
        meta_raw = (bundle / meta["file"]).read_bytes()
        if sha256(raw) != info["sha256"] or sha256(meta_raw) != meta["sha256"]:
            raise ValueError(f"Hash mismatch in original bytes for SGS {spec['code']}")
        provenance = {k: info.get(k) for k in ("source_url", "retrieved_at_utc", "timestamp_basis", "method", "http_status")}
        downloads.append((spec, raw, provenance))
        metadata.append((spec, meta_raw, {k: meta.get(k) for k in ("source_url", "retrieved_at_utc", "timestamp_basis", "http_status")}))
    for info in report.get("attachments", []):
        raw = (bundle / info["file"]).read_bytes()
        if sha256(raw) != info["sha256"]:
            raise ValueError(f"Hash mismatch in attachment {info['file']}")
        attachments.append(({**info, "file": Path(info["file"]).name}, raw))
    return downloads, metadata, attachments


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", type=dt.date.fromisoformat, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--gdp-panel", type=Path, default=DEFAULT_GDP)
    parser.add_argument("--from-bundle", type=Path)
    parser.add_argument("--timeout", type=float, default=30)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("--out exists; choose a new snapshot directory")
    if not 1 <= args.timeout <= 60:
        parser.error("--timeout must be between 1 and 60 seconds")
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))
        if args.from_bundle:
            original_report = json.loads((args.from_bundle / "manifest.json").read_text(encoding="utf-8"))
            if sha256(args.gdp_panel.read_bytes()) != original_report["gdp_input"]["sha256"]:
                raise ValueError("GDP panel differs from the original frozen input; restore its recorded version before rebuilding")
            downloads, metadata, attachments = load_bundle(args.from_bundle, config, args.as_of)
        else:
            with ThreadPoolExecutor(max_workers=3) as pool:
                downloads = list(pool.map(lambda s: fetch_series(s, args.as_of, args.timeout), config["series"]))
                metadata = list(pool.map(lambda s: fetch_metadata(s, args.timeout), config["series"]))
            attachments = []
        report = build_bundle(config, downloads, metadata, args.out, args.as_of, args.gdp_panel, attachments)
    except (ValueError, KeyError, OSError) as exc:
        print(f"Debt collection interrupted: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"status": report["status"], "series_count": report["series_count"],
                      "panel": report["panel"], "ratio_checks": report["ratio_checks"]}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
