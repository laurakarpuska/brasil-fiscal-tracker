#!/usr/bin/env python3
"""Download the official documentary record for the 2026 fiscal package.

Only official Câmara and Senado endpoints are used. The source manifest records
the exact URL, retrieval timestamp, local path, HTTP metadata and SHA256.
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "sources"
UA = "FiscalPackageDocumentaryAudit/1.0 (research; official legislative sources only)"


def get(url: str) -> tuple[bytes, str, str]:
    req = Request(url, headers={"User-Agent": UA})
    with urlopen(req, timeout=60) as r:
        return r.read(), r.headers.get("Content-Type", ""), r.geturl()


def save_doc(doc_id: str, title: str, url: str, stage: str, chamber: str) -> dict:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", doc_id).strip("_")
    folder = ARCHIVE / chamber
    cached = next(iter(folder.glob(f"{safe}.*")), None) if folder.exists() else None
    if cached and cached.is_file():
        data = cached.read_bytes()
        ctype = "application/pdf" if data.startswith(b"%PDF") else "text/html"
        final_url = url
        path = cached
    else:
        data, ctype, final_url = get(url)
        ext = ".pdf" if "pdf" in ctype.lower() or data.startswith(b"%PDF") else ".html"
        path = folder / f"{safe}{ext}"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return {
        "document_id": doc_id,
        "title": title,
        "instrument": "PEC 26/2026" if "pec" in doc_id.lower() else "PL 6.155/2026",
        "chamber": chamber,
        "legislative_stage": stage,
        "official_url": url,
        "resolved_url": final_url,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "content_type": ctype,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "local_path": str(path.relative_to(ROOT)),
    }


def extract_camara_emendas() -> list[dict]:
    url = "https://www.camara.leg.br/proposicoesWeb/prop_emendas?idProposicao=2662639&subst=0"
    data, _, _ = get(url)
    page = data.decode("utf-8", "replace")
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", page, flags=re.S | re.I)
    docs = []
    jobs = []
    for row in rows:
        hrefs = re.findall(r'href=["\']([^"\']*prop_mostrarintegra[^"\']*)["\']', row, flags=re.I)
        txt = html.unescape(re.sub(r"<[^>]+>", " ", row))
        txt = " ".join(txt.split())
        m = re.search(r"EMP\s*(\d+)\s*=>\s*PL\s*6155/2026", txt, flags=re.I)
        if not m:
            continue
        num = int(m.group(1))
        if not hrefs:
            continue
        href = html.unescape(hrefs[0]).replace("&amp;", "&")
        if not href.startswith(("http://", "https://")):
            href = "https://www.camara.leg.br/proposicoesWeb/" + href.lstrip("/")
        elif href.startswith("/"):
            href = "https://www.camara.leg.br" + href
        if href.startswith("http://"):
            href = "https://" + href[len("http://"):]
        jobs.append((f"PL6155_EMP_{num:02d}", f"EMP {num} ao PL 6155/2026", href, "emenda de Plenário", "camara"))
    with ThreadPoolExecutor(max_workers=8) as pool:
        docs.extend(pool.map(lambda args: save_doc(*args), jobs))
    return docs


def extract_senado_docs() -> list[dict]:
    url = "https://www.congressonacional.leg.br/web/atividade/materias/-/materia/176820"
    data, _, _ = get(url)
    page = data.decode("utf-8", "replace")
    # Bind document links to their visible labels in the official matter history.
    links = re.findall(r'<a\b[^>]*href="([^"]*legis\.senado\.gov\.br/sdleg-getter/documento/download/[^\"]+)"[^>]*>(.*?)</a>', page, flags=re.S | re.I)
    docs = []
    seen = set()
    for href, label in links:
        href = html.unescape(href).replace("&amp;", "&")
        label = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", label)).split())
        uuid = re.search(r"/download/([0-9a-f-]{36})", href, flags=re.I)
        if not uuid or uuid.group(1) in seen:
            continue
        seen.add(uuid.group(1))
        lower = label.lower()
        if "emenda" in lower:
            stage = "emenda de Plenário"
        elif "rqs" in lower or "requerimento" in lower:
            stage = "requerimento/destaque"
        elif "relatório" in lower or "parecer" in lower:
            stage = "relatório/parecer de Plenário"
        else:
            stage = "proposição ou documento de tramitação"
        docs.append(save_doc(f"PEC26_{uuid.group(1)}", label or "documento Senado PEC 26/2026", href, stage, "senado"))
        time.sleep(0.1)
    return docs


def main() -> None:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    docs = []
    # The Senate documents page links to the initial PEC, all listed amendments,
    # reports, and all requests available at the snapshot date.
    docs.extend(extract_senado_docs())
    # The Chamber's official list contains each of the 41 floor amendments.
    docs.extend(extract_camara_emendas())

    fixed = [
        ("PL6155_original", "PL 6.155/2026 — texto inicial", "https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=3211371", "proposição inicial", "camara"),
        ("PL6155_report_1", "Parecer de Plenário pelas Comissões — PL 6.155/2026", "https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=3213486", "parecer/substitutivo", "camara"),
        ("PL6155_report_emendas", "Parecer às Emendas de Plenário — PL 6.155/2026", "https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=3213876", "parecer às emendas", "camara"),
        ("PL6155_session_transcript", "Registro oficial da deliberação em Plenário — PL 6.155/2026", "https://www.camara.leg.br/proposicoesWeb/prop_mostrarintegra?codteor=3213898", "votação/redação final", "camara"),
    ]
    known = {d["document_id"] for d in docs}
    for item in fixed:
        if item[0] not in known:
            docs.append(save_doc(*item))

    # Remove duplicate entries if identical official document was linked twice.
    by_id = {d["document_id"]: d for d in docs}
    manifest = {
        "snapshot_date": datetime.now(timezone.utc).date().isoformat(),
        "scope": ["PEC 26/2026", "PL 6.155/2026"],
        "source_policy": "Official Câmara dos Deputados and Senado Federal endpoints only",
        "document_count": len(by_id),
        "documents": list(by_id.values()),
    }
    (ROOT / "source_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = list(manifest["documents"][0].keys()) if manifest["documents"] else []
    with (ROOT / "source_manifest.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(manifest["documents"])
    print(f"Archived {len(by_id)} official records")
    print(f"Câmara PL amendments archived: {sum(d['document_id'].startswith('PL6155_EMP_') for d in by_id.values())}")
    print(f"Senado PEC linked records archived: {sum(d['document_id'].startswith('PEC26_') for d in by_id.values())}")


if __name__ == "__main__":
    main()
