#!/usr/bin/env python3
"""Validate a *normalized* Siga expense CSV; never infer a fiscal forecast.

This is deliberately not a parser for arbitrary native Siga exports. Read
config/export_contract.json and map the source explicitly before using it.
No missing value becomes zero; no RP code is classified as primary here.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import datetime as dt
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "config" / "export_contract.json"
MONTH_RE = re.compile(r"^\d{4}-(?:0[1-9]|1[0-2])$")
NUMBER_RE = re.compile(r"^-?(?:0|[1-9]\d*)(?:\.\d{1,2})?$")
CODE_RE = re.compile(r"^[A-Za-z0-9_-]+$")
TOTAL_CODES = {"total", "totais", "subtotal", "all", "todos", "todas", "na", "nan", "null", "none"}


class ValidationError(ValueError):
    """The input cannot be used without an explicit correction."""


def load_contract(path: Path = CONTRACT_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_rows(rows: list[dict], contract: dict | None = None) -> list[dict]:
    contract = contract or load_contract()
    if not rows:
        raise ValidationError("Arquivo sem observações; nenhuma série validada.")
    fields = set(contract["fields"])
    seen = set()
    periodicity = None
    normalized = []
    timezone = ZoneInfo(contract["reference_timezone"])
    for row_number, original in enumerate(rows, start=2):
        prefix = f"Linha {row_number}: "
        if set(original) != fields:
            missing = sorted(fields - set(original))
            extra = sorted(str(k) for k in set(original) - fields)
            raise ValidationError(prefix + f"colunas incompatíveis; faltantes={missing}; extras={extra}.")
        row = dict(original)
        for field, value in row.items():
            if value is None or not isinstance(value, str) or not value.strip():
                raise ValidationError(prefix + f"{field} ausente; ausência não equivale a zero.")
            if value != value.strip():
                raise ValidationError(prefix + f"{field} contém espaço externo; normalizar explicitamente.")
        month = row["mes_calendario"]
        if not MONTH_RE.fullmatch(month):
            raise ValidationError(prefix + "mes_calendario deve ser YYYY-MM.")
        year, month_number = map(int, month.split("-"))
        if not 1900 <= year <= 2100:
            raise ValidationError(prefix + "ano de referência fora de 1900–2100.")
        if row["exercicio"] != str(year):
            raise ValidationError(prefix + "exercicio deve ser o ano de execução de mes_calendario, não o ano de inscrição do RAP.")
        for field in contract["dimension_fields"]:
            value = row[field]
            if not CODE_RE.fullmatch(value) or value.casefold() in TOTAL_CODES:
                raise ValidationError(prefix + f"{field}: código ausente/ambíguo ou subtotal; fornecer código detalhado da fonte.")
        try:
            cutoff = dt.date.fromisoformat(row["data_corte"])
            if cutoff.isoformat() != row["data_corte"]:
                raise ValueError("format")
            extracted = dt.datetime.fromisoformat(row["extraido_em"].replace("Z", "+00:00"))
            if extracted.tzinfo is None or extracted.utcoffset() is None:
                raise ValueError("timezone required")
        except ValueError as exc:
            raise ValidationError(prefix + "data_corte exige YYYY-MM-DD e extraido_em exige timestamp ISO com fuso.") from exc
        if month > cutoff.strftime("%Y-%m"):
            raise ValidationError(prefix + "mes_calendario posterior à data_corte.")
        if extracted.astimezone(timezone).date() < cutoff:
            raise ValidationError(prefix + "extraido_em anterior à data_corte no fuso de São Paulo.")
        if row["cobertura"] not in contract["cobertura"]:
            raise ValidationError(prefix + "cobertura deve ser parcial ou fechado.")
        if month < cutoff.strftime("%Y-%m") and row["cobertura"] != "fechado":
            raise ValidationError(prefix + "mês anterior ao corte deve estar fechado; preservar cortes parciais em vintage próprio.")
        last_day = calendar.monthrange(cutoff.year, cutoff.month)[1]
        if month == cutoff.strftime("%Y-%m") and cutoff.day < last_day and row["cobertura"] != "parcial":
            raise ValidationError(prefix + "mês em andamento exige cobertura=parcial.")
        if row["unidade"] != contract["unidade"]:
            raise ValidationError(prefix + "unidade deve ser BRL nominal; converter milhões/bilhões e valores reais explicitamente.")
        if row["periodicidade"] not in contract["periodicidade"]:
            raise ValidationError(prefix + "periodicidade deve ser mensal ou acumulado_ano.")
        if periodicity is None:
            periodicity = row["periodicidade"]
        elif periodicity != row["periodicidade"]:
            raise ValidationError(prefix + "mistura de mensal e acumulado_ano; separar arquivos antes de usar.")
        values = {}
        for field in contract["numeric_fields"]:
            if not NUMBER_RE.fullmatch(row[field]):
                raise ValidationError(prefix + f"{field} exige decimal normalizado com ponto e até duas casas (centavos), sem milhares ou notação científica.")
            values[field] = Decimal(row[field])
        # Canonical UTC avoids treating equal instants in different timezones as
        # separate vintages. Decimal precision preserves exact source cents.
        row["extraido_em"] = extracted.astimezone(dt.timezone.utc).isoformat()
        key = tuple(row[field] for field in contract["uniqueness"])
        if key in seen:
            raise ValidationError(prefix + "duplicata da mesma dimensão, mês e vintage; não somar.")
        seen.add(key)
        with localcontext() as context:
            context.prec = max(38, sum(len(v.as_tuple().digits) for v in values.values()) + 8)
            paid = values["valor_pago_exercicio_brl"] + values["valor_rap_pago_brl"]
        row["valor_pago_mais_rap_brl"] = format(paid, "f")
        normalized.append(row)
    return normalized


def validate_file(path: Path) -> tuple[list[dict], dict]:
    contract = load_contract()
    with path.open(encoding=contract["encoding"], newline="") as handle:
        reader = csv.DictReader(handle, delimiter=contract["delimiter"])
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValidationError("Cabeçalho ausente ou nomes de colunas duplicados.")
        normalized = validate_rows(list(reader), contract)
    report = {
        "status": "validado_contrato_normalizado",
        "contract_version": contract["version"],
        "input_file": path.name,
        "input_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "validated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "records": len(normalized),
        "periodicidade": normalized[0]["periodicidade"],
        "first_month": min(row["mes_calendario"] for row in normalized),
        "last_month": max(row["mes_calendario"] for row in normalized),
        "rp_codes_observed": sorted({row["rp_codigo"] for row in normalized}),
        "vintages": sorted({(row["data_corte"], row["extraido_em"]) for row in normalized}),
        "warning": "Soma pago + RAP por linha. Sem filtro primário, ponte RTN, agregação temporal ou previsão. Vintages nunca devem ser somados."
    }
    return normalized, report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV já normalizado segundo config/export_contract.json")
    parser.add_argument("--out", type=Path, help="Diretório novo para CSV validado e relatório; sem --out, apenas valida.")
    args = parser.parse_args()
    try:
        rows, report = validate_file(args.input)
        if args.out:
            if args.out.exists():
                raise ValidationError("--out já existe. Use diretório novo para preservar versões anteriores.")
            args.out.mkdir(parents=True)
            with (args.out / "siga_validated.csv").open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            (args.out / "validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except (ValidationError, OSError, UnicodeError, csv.Error) as exc:
        print(f"Validação interrompida: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
