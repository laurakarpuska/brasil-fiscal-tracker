#!/usr/bin/env python3
"""Reproduz o PAF 2026 e organiza uma ponte ainda incompleta para 2027.

Somente biblioteca padrão. Execute de qualquer diretório: python3 conciliar.py.
CSV usa ponto decimal, ponto e vírgula e célula vazia para valor não apurado.
"""
from pathlib import Path
from decimal import Decimal
import csv
import json


PAF = Path(__file__).resolve().parents[1]
INPUT = PAF / "data" / "inputs"
OUTPUT = PAF / "data" / "results"
D = Decimal
ADJUSTMENTS = (
    "principal_bcb_sem_caixa", "ajuste_orcamento_caixa",
    "demais_usos_financeiros", "receitas_financeiras_sem_emissao",
    "variacao_colchao",
)


def number(value):
    return None if value is None or value == "" else D(str(value))


def pt(value, places=1):
    return f"{value:,.{places}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def format_value(value):
    return "" if value is None else str(value)


def write_csv(name, rows):
    with (OUTPUT / name).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter=";")
        writer.writeheader()
        writer.writerows({key: format_value(value) for key, value in row.items()}
                         for row in rows)


def funding(service, primary, adjustments, temporal_basis):
    """Primário positivo é superávit; incógnitas não recebem valor zero."""
    result = dict(servico_caixa=None, necessidade_antes_caixa=None, emissao=None)
    if not temporal_basis:
        return result
    bcb = adjustments["principal_bcb_sem_caixa"]
    cash_adjustment = adjustments["ajuste_orcamento_caixa"]
    if bcb is None or cash_adjustment is None:
        return result
    result["servico_caixa"] = service - bcb + cash_adjustment
    uses = adjustments["demais_usos_financeiros"]
    receipts = adjustments["receitas_financeiras_sem_emissao"]
    if primary is None or uses is None or receipts is None:
        return result
    result["necessidade_antes_caixa"] = result["servico_caixa"] - primary + uses - receipts
    buffer_change = adjustments["variacao_colchao"]
    if buffer_change is not None:
        result["emissao"] = result["necessidade_antes_caixa"] + buffer_change
    return result


def main():
    with (INPUT / "valores_oficiais.csv").open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream, delimiter=";"))
    data = {row["id"]: row for row in records}
    if len(data) != len(records):
        raise ValueError("IDs duplicados nos dados oficiais")
    value = lambda key: number(data[key]["valor"])
    with (INPUT / "hipoteses_2027.json").open(encoding="utf-8-sig") as stream:
        assumptions = json.load(stream, parse_float=D)
    adjustments = {key: number(assumptions["ajustes"][key]) for key in ADJUSTMENTS}
    temporal = assumptions["base_temporal_conciliada"]
    if type(temporal) is not bool:
        raise ValueError("base_temporal_conciliada deve ser booleano")
    for key in ("principal_bcb_sem_caixa", "demais_usos_financeiros", "receitas_financeiras_sem_emissao"):
        if adjustments[key] is not None and adjustments[key] < 0:
            raise ValueError(f"{key}: informar magnitude não negativa; o sinal está na fórmula")
    OUTPUT.mkdir(parents=True, exist_ok=True)

    # O total oficial de serviço é usado na ponte; subtotais arredondados são auditados à parte.
    residual_market = value("paf26_vencimentos_mercado") - value("paf26_principal_mercado") - value("paf26_juros_mercado")
    residual_service = value("paf26_servico_total") - value("paf26_vencimentos_mercado") - value("paf26_juros_bcb")
    need26 = value("paf26_servico_total") + value("paf26_garantias") + value("paf26_outras_despesas") - value("paf26_recursos")
    residual_need = value("paf26_necessidade_liquida") - need26
    rows26 = []
    for key, record in data.items():
        if key.startswith("paf26_"):
            rows26.append(dict(id=key, ano=2026, valor=value(key), unidade="BRL_bn",
                               source_id=record["source_id"], natureza=record["natureza"],
                               observacao=record["observacao"]))
    for key, amount, note in (
        ("paf26_residual_vencimentos", residual_market, "Vencimentos publicados menos principal e juros em mercado; arredondamento."),
        ("paf26_residual_servico", residual_service, "Serviço total publicado menos vencimentos em mercado e juros do BCB; arredondamento."),
        ("paf26_necessidade_calculada", need26, "Serviço total + garantias + outras despesas - recursos; não adicionar primário separado."),
        ("paf26_residual_necessidade", residual_need, "Necessidade publicada menos necessidade calculada."),
    ):
        rows26.append(dict(id=key, ano=2026, valor=amount, unidade="BRL_bn", source_id="S01",
                           natureza="calculo", observacao=note))
    write_csv("reconciliacao_2026.csv", rows26)

    # As previsões de primário são alternativas; não entram aditivamente entre si.
    scenarios = [
        ("IFI_2026", 2026, value("ifi26_primario"), value("ifi26_pib"), "S04", "Projeção IFI; primário integral."),
        ("RARDP_2026_pre", 2026, value("rardp26_primario_pre"), value("rardp26_pib"), "S03", "Antes do contingenciamento."),
        ("RARDP_2026_apos", 2026, value("rardp26_primario_pre") + value("rardp26_contingenciamento"), value("rardp26_pib"), "S03", "Cálculo aritmético condicionado à entrega do contingenciamento; não é nova projeção independente."),
        ("PLOA_2027", 2027, value("ploa27_primario"), value("ploa27_pib"), "S02", "Proposta do Executivo; primário integral."),
        ("IFI_2027", 2027, value("ifi27_primario"), value("ifi27_pib"), "S04", "Alternativa ao cenário PLOA; não somar ambos."),
    ]
    own = assumptions.get("cenario_proprio", {})
    if own.get("primario_integral") is not None:
        if not own.get("justificativa") or number(own.get("pib_nominal")) is None:
            raise ValueError("Cenário próprio exige PIB e justificativa")
        scenarios.append(("PROPRIO_2027", 2027, number(own["primario_integral"]), number(own["pib_nominal"]), "hipotese", own["justificativa"]))
    primary_rows = []
    for name, year, primary, gdp, source, note in scenarios:
        if gdp <= 0:
            raise ValueError("PIB deve ser positivo")
        primary_rows.append(dict(id=name, ano=year, primario_brl_bi=primary, pib_brl_bi=gdp,
                                 primario_pct_pib=(100 * primary / gdp).quantize(D("0.0001")),
                                 sinal_na_necessidade=-primary, source_id=source, observacao=note))
    write_csv("primario_cenarios.csv", primary_rows)

    service27 = value("ploa27_gnd6") + value("ploa27_gnd2")
    bridge = []
    results = {}
    for name, year, primary, gdp, source, note in scenarios:
        if year != 2027:
            continue
        result = funding(service27, primary, adjustments, temporal)
        results[name] = result
        lines = [
            ("gnd6", "Amortização orçamentária", "+", value("ploa27_gnd6"), "S02", "Inclui atualização monetária e carteira BCB; não acrescentar correção novamente."),
            ("gnd2", "Juros e encargos orçamentários", "+", value("ploa27_gnd2"), "S02", "Manter juros pagos ao BCB; diferente de juros nominais por competência."),
            ("servico_orcamentario", "Serviço orçamentário da dívida", "subtotal", service27, "S02", "Subtotal conhecido de dotações propostas; não é necessidade de mercado."),
            ("principal_bcb_sem_caixa", "Principal BCB rolado sem caixa", "-", adjustments["principal_bcb_sem_caixa"], "hipotese", assumptions["convencoes"]["principal_bcb_sem_caixa"]),
            ("ajuste_orcamento_caixa", "Ajuste entre orçamento e caixa", "+/-", adjustments["ajuste_orcamento_caixa"], "hipotese", assumptions["convencoes"]["ajuste_orcamento_caixa"]),
            ("servico_caixa", "Serviço em caixa após conciliação", "subtotal", result["servico_caixa"], "calculo", "Bloqueado enquanto a base temporal não estiver conciliada ou faltarem ajustes."),
            ("primario", "Primário integral do cenário", "-", primary, source, note + " Superávit positivo reduz a necessidade."),
            ("demais_usos_financeiros", "Demais usos financeiros", "+", adjustments["demais_usos_financeiros"], "hipotese", assumptions["convencoes"]["demais_usos_financeiros"]),
            ("receitas_financeiras_sem_emissao", "Receitas financeiras sem emissão", "-", adjustments["receitas_financeiras_sem_emissao"], "hipotese", assumptions["convencoes"]["receitas_financeiras_sem_emissao"]),
            ("necessidade_antes_caixa", "Necessidade antes da gestão do colchão", "total", result["necessidade_antes_caixa"], "calculo", "Serviço em caixa - primário + outros usos - receitas financeiras."),
            ("variacao_colchao", "Variação desejada do colchão", "+/-", adjustments["variacao_colchao"], "hipotese", assumptions["convencoes"]["variacao_colchao"]),
            ("emissao", "Necessidade analítica de emissão", "total", result["emissao"], "calculo", "Necessidade antes do colchão + sua variação; não é PAF 2027 oficial."),
        ]
        for order, (key, description, sign, amount, src, comment) in enumerate(lines, 1):
            bridge.append(dict(cenario=name, ordem=order, id=key, descricao=description, sinal=sign,
                               valor=amount, unidade="BRL_bn", status="pendente" if amount is None else "disponivel",
                               source_id=src, observacao=comment))
    write_csv("ponte_2027.csv", bridge)

    zeros = {key: D(0) for key in ADJUSTMENTS}
    unknown_bcb = dict(zeros, principal_bcb_sem_caixa=None)
    synthetic_ploa = funding(service27, value("ploa27_primario"), zeros, True)
    synthetic_ifi = funding(service27, value("ifi27_primario"), zeros, True)
    checks = {
        "ponte_paf2026_fecha": residual_need == 0,
        "residuais_arredondamento_ate_01": all(abs(x) <= D("0.1") for x in (residual_market, residual_service)),
        "subtotal_orcamentario_2027_correto": service27 == D("3485.0"),
        "bcb_ausente_bloqueia_totais": all(x is None for x in funding(service27, D(0), unknown_bcb, True).values()),
        "base_temporal_false_bloqueia_mesmo_com_numeros": all(x is None for x in funding(service27, D(0), zeros, False).values()),
        "primario_ifi_substitui_ploa": synthetic_ifi["emissao"] - synthetic_ploa["emissao"] == value("ploa27_primario") - value("ifi27_primario"),
        "resultados_2027_respeitam_bloqueio": temporal or all(x is None for result in results.values() for x in result.values()),
    }
    validation = dict(aprovado=all(checks.values()), verificacoes=checks,
                      base_temporal_conciliada=temporal,
                      ajustes_pendentes=[key for key, amount in adjustments.items() if amount is None],
                      residual_vencimentos_brl_bi=str(residual_market), residual_servico_brl_bi=str(residual_service),
                      residual_necessidade_brl_bi=str(residual_need))
    (OUTPUT / "validacao.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not validation["aprovado"]:
        raise ValueError("Falha de validação: consulte validacao.json")

    lines = ["# Conciliação de financiamento: PAF 2026 e PLOA 2027", "",
             f"Data de corte: {assumptions['data_corte']}. Valores em R$ bilhões.", "",
             "## 2026 — ponte oficial do PAF", "", "| Componente | R$ bi |", "|---|---:|"]
    for label, key in (("Serviço total da dívida", "paf26_servico_total"), ("Honras de garantias", "paf26_garantias"),
                       ("Outras despesas orçamentárias", "paf26_outras_despesas"), ("Recursos sem emissão, a deduzir", "paf26_recursos"),
                       ("Necessidade líquida publicada e reproduzida", "paf26_necessidade_liquida")):
        lines.append(f"| {label} | {pt(value(key))} |")
    lines += ["", "Fonte: [S01](../../sources/README.md). A ponte fecha sem acrescentar déficit primário separado. Os subtotais de vencimentos e serviço apresentam resíduos de arredondamento de +0,1 e −0,1; usa-se o serviço total publicado.",
              "", "O PAF parte do estoque inicial: não é execução observada nem uma previsão já conciliada de todos os fluxos de emissões e recompras do ano. Uma eventual sobreposição na conta de aproximadamente 19% do PIB precisa ser verificada contra sua fonte; não foi estabelecida como erro.",
              "", "## 2027 — subtotal orçamentário conhecido", "", "| Componente | R$ bi |", "|---|---:|",
              f"| Amortização (GND6) | {pt(value('ploa27_gnd6'))} |", f"| Juros e encargos (GND2) | {pt(value('ploa27_gnd2'))} |",
              f"| Serviço orçamentário | {pt(service27)} |", "",
              "Fonte: [S02](../../sources/README.md). O subtotal reúne dotações propostas, não uma necessidade de emissão em mercado. Inclui principal da carteira do BCB e atualização monetária; estes componentes não podem ser tratados duas vezes.",
              "", "## Primário — cenários alternativos", "", "Positivo = superávit; negativo = déficit. Cada percentual usa o PIB do próprio cenário.", "",
              "| Cenário | Primário, R$ bi | % do PIB |", "|---|---:|---:|"]
    lines += [f"| {row['id']} | {pt(row['primario_brl_bi'], 4)} | {pt(row['primario_pct_pib'], 2)} |" for row in primary_rows]
    lines += ["", "O resultado RARDP após contingenciamento é cálculo condicionado à entrega da contenção. PLOA e IFI são alternativas: o déficit IFI não se soma ao primário do PLOA.",
              "", "## Pendências para fechar 2027", "",
              "Fórmula: serviço em caixa − primário + demais usos financeiros − receitas financeiras sem emissão + variação desejada do colchão.", ""]
    labels = {"principal_bcb_sem_caixa": "Principal da carteira do BCB rolado sem caixa", "ajuste_orcamento_caixa": "Ajustes entre dotações propostas e pagamentos efetivos", "demais_usos_financeiros": "Demais usos financeiros", "receitas_financeiras_sem_emissao": "Receitas financeiras do ano sem emissão", "variacao_colchao": "Variação desejada do colchão de liquidez"}
    lines += [f"- {labels[key]}: não apurado." for key in validation["ajustes_pendentes"]]
    if not temporal:
        lines += ["- Base temporal ainda não conciliada: verificar pagamentos intra-ano, inclusive os gerados pelas emissões e recompras."]
    lines += ["", "**Necessidade de financiamento e emissão de 2027 permanecem pendentes enquanto faltarem dados ou a conciliação temporal.** Células vazias nos CSV significam valor ausente; não equivalem a zero. Receitas financeiras excluem receitas já incluídas no primário e uso do colchão; juros pagos ao BCB permanecem no serviço em caixa.",
              "", "Resultados reproduzíveis com `python3 PAF/scripts/conciliar.py`; verificações em [validacao.json](validacao.json). Fontes e limites na [metodologia](../../metodologia.md)."]
    (OUTPUT / "resumo.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Conciliação concluída: {OUTPUT}; {len(checks)} verificações aprovadas.")


if __name__ == "__main__":
    main()
