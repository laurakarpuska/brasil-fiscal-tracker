#!/usr/bin/env python3
"""Baixa os PDFs oficiais catalogados; não altera dados nem hipóteses do exercício."""
from pathlib import Path
import csv
import hashlib
import json
import urllib.request
from datetime import datetime, timezone

PAF = Path(__file__).resolve().parents[1]
PDF_SOURCES = {'S01', 'S02', 'S03', 'S05', 'S06'}


def main():
    destination = PAF / 'sources' / 'raw'
    destination.mkdir(parents=True, exist_ok=True)
    with (PAF / 'sources' / 'fontes.csv').open(encoding='utf-8-sig', newline='') as f:
        sources = list(csv.DictReader(f, delimiter=';'))
    reference = json.loads((PAF / 'sources' / 'manifesto.json').read_text(encoding='utf-8'))
    expected = {row['source_id']: row['sha256'] for row in reference['arquivos']}
    results = []
    for source in sources:
        sid = source['source_id']
        if sid not in PDF_SOURCES:
            continue
        row = {'source_id': sid, 'url': source['url']}
        try:
            request = urllib.request.Request(source['url'], headers={'User-Agent': 'Mozilla/5.0 (fiscal-source-archive)'})
            with urllib.request.urlopen(request, timeout=30) as response:
                content = response.read()
            if b'%PDF-' not in content[:1024]:
                raise ValueError('A resposta não contém um PDF; arquivo não salvo.')
            digest = hashlib.sha256(content).hexdigest()
            path = destination / f'{sid}_{digest[:12]}.pdf'
            path.write_bytes(content)
            row.update(status='baixado', bytes=len(content), sha256=digest,
                       arquivo=str(path.relative_to(PAF)),
                       confere_com_snapshot=expected.get(sid) == digest if sid in expected else None)
            print(f'{sid}: salvo em {path.name}; confira a versão antes de atualizar os dados.')
        except Exception as exc:
            row.update(status='falha', erro=str(exc))
            print(f'{sid}: falha; o link original permanece no catálogo. {exc}')
        results.append(row)
    log = {'consulta_utc': datetime.now(timezone.utc).isoformat(), 'resultados': results}
    (PAF / 'sources' / 'downloads.json').write_text(json.dumps(log, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
