#!/usr/bin/env python3
"""Snapshot official CKAN metadata, without guessing current download URLs.

The inventories identify source resources only. They do not establish the
coverage of workbook contents, download microdata, or produce a projection.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
from urllib import error, parse, request

API = "https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show"
DATASETS = ("resultado-do-tesouro-nacional", "despesas-e-transferencias-totais")


def save_json(path: Path, payload: dict | list) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def discover(dataset: str, output: Path, timeout: float) -> dict:
    url = API + "?" + parse.urlencode({"id": dataset})
    retrieved = dt.datetime.now(dt.timezone.utc).isoformat()
    status = {"dataset": dataset, "source_url": url, "retrieved_at_utc": retrieved}
    try:
        req = request.Request(url, headers={"Accept": "application/json", "User-Agent": "siga-short-term/0.1 (fiscal research; metadata)"})
        with request.urlopen(req, timeout=timeout) as response:
            raw = response.read(10_000_001)
            if len(raw) > 10_000_000:
                raise ValueError("Metadata response exceeds 10 MB limit")
            status["http_status"] = response.status
            status["resolved_url"] = response.url
            status["content_type"] = response.headers.get("Content-Type")
        (output / f"{dataset}.json").write_bytes(raw)
        status["sha256"] = hashlib.sha256(raw).hexdigest()
        payload = json.loads(raw)
        if not isinstance(payload, dict) or payload.get("success") is not True:
            raise ValueError("CKAN success is not true")
        result = payload.get("result")
        if not isinstance(result, dict) or not isinstance(result.get("resources"), list) or not result["resources"]:
            raise ValueError("CKAN result.resources is missing or not a list")
        inventory = []
        for resource in result["resources"]:
            if not isinstance(resource, dict):
                raise ValueError("Invalid resource entry")
            inventory.append({key: resource.get(key) for key in (
                "id", "name", "description", "format", "url", "created", "last_modified", "mimetype", "size"
            )})
        save_json(output / f"{dataset}_resources.json", inventory)
        status.update({"status": "metadata_downloaded", "resource_count": len(inventory),
                       "package_metadata_modified": result.get("metadata_modified"),
                       "coverage_status": "not_verified_in_resource_contents"})
    except (error.URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError) as exc:
        status.update({"status": "error", "error_type": type(exc).__name__, "error": str(exc)[:500]})
        if isinstance(exc, error.HTTPError):
            status["http_status"] = exc.code
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="Diretório novo do snapshot; não sobrescreve extrações.")
    parser.add_argument("--timeout", type=float, default=20, help="Timeout por catálogo, em segundos (1–60).")
    args = parser.parse_args()
    if not 1 <= args.timeout <= 60:
        parser.error("--timeout deve estar entre 1 e 60 segundos")
    if args.out.exists():
        parser.error("--out já existe; use um diretório novo para preservar o snapshot")
    args.out.mkdir(parents=True)
    statuses = [discover(dataset, args.out, args.timeout) for dataset in DATASETS]
    report = {"status": "complete" if all(s["status"] != "error" for s in statuses) else "incomplete",
              "datasets": statuses, "forecast_produced": False}
    save_json(args.out / "discovery_status.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
