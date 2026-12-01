"""Download official RFB source files; no parsing or inference."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent
HISTORY = "https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/dados-abertos/receitadata/arrecadacao/serie-historica"
REPORTS = "https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal"
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=Retry(total=4, backoff_factor=2, status_forcelist=[429, 500, 502, 503, 504])))
session.headers["User-Agent"] = "FederalRevenueMonitor/1.0"

def get(url):
    if urlparse(url).hostname != "www.gov.br":
        raise ValueError("Unexpected source host: " + url)
    r = session.get(url, timeout=90)
    r.raise_for_status()
    return r

def links(url, extension):
    r = get(url)
    soup = BeautifulSoup(r.text, "html.parser")
    result = set()
    for a in soup.select("a[href]"):
        u = urljoin(r.url, a["href"])
        if urlparse(u).hostname == "www.gov.br" and re.search(r"\." + extension + r"(?:/|$)", urlparse(u).path, re.I):
            result.add(u.split("#")[0])
    return sorted(result)

def archive(url, extension):
    r = get(url)
    data = r.content
    if not data.startswith(b"PK" if extension == "xlsx" else b"%PDF"):
        raise ValueError("Unexpected file signature: " + url)
    digest = hashlib.sha256(data).hexdigest()
    folder = ROOT / "raw" / digest
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / ("source." + extension)
    if not path.exists():
        path.write_bytes(data)
    metadata = folder / "metadata.json"
    if not metadata.exists():
        metadata.write_text(json.dumps({"url": url, "sha256": digest, "retrieved_at": datetime.now(timezone.utc).isoformat()}, indent=2))
    print(path)
    return path

def main():
    historical = links(HISTORY, "xlsx")
    if not historical:
        raise RuntimeError("No historical workbooks discovered")
    for url in historical:
        archive(url, "xlsx")
    year = datetime.now(timezone.utc).year
    for y in (year-1, year):
        reports = links(f"{REPORTS}/{y}", "pdf")
        if not reports:
            raise RuntimeError(f"No reports discovered for {y}")
        for url in reports:
            archive(url, "pdf")

if __name__ == "__main__":
    main()
