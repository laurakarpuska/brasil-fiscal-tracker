# PAF e necessidades de financiamento do Tesouro — 2026–2027

**Atualizado em 17/11/2026.** Este diretório reúne fontes oficiais e uma conciliação em construção das necessidades de financiamento do Tesouro brasileiro. Não contém uma previsão oficial de financiamento para 2027 nem uma estimativa de emissões externas.

## O que estamos montando

1. **2026: reproduzir a conta oficial do PAF**, mantendo suas categorias, sinais e data de referência.
2. **2027: partir do PLOA e conciliar orçamento com caixa**, separando a rolagem do principal da carteira do Banco Central, os pagamentos ao mercado, o primário integral e os demais fluxos financeiros.
3. **Chegar a uma comparação consistente e, depois, a uma estimativa de emissão.** O primário da proposta e o da IFI são cenários alternativos. As parcelas ainda desconhecidas ficam vazias, sem serem tratadas como zero.

## O que já sabemos

*R$ bilhões; propostas e projeções, não execução realizada.*

| Informação | 2026 | 2027 | Como interpretar |
| --- | ---: | ---: | --- |
| Necessidade líquida de financiamento publicada no PAF | **1.677,9** | **Pendente** | Conceito operacional do Tesouro; não equivale automaticamente à emissão do ano. O PAF 2027 não foi localizado na consulta de 17/11/2026. |
| Serviço da dívida na base usada para este exercício | **1.722,1 — PAF** | **3.485,0 — PLOA** | **Bases distintas.** O valor de 2027 inclui amortização da carteira do BCB e ainda precisa ser conciliado com caixa. |
| Resultado primário integral — IFI, outubro/2026 | **−60,3** | **−86,1** | Déficits do governo central; cenário independente. Não somar o déficit de 2026 à necessidade líquida do PAF sem refazer sua conciliação. |
| Necessidade de emissão em mercado, ano-calendário | **Não estimada nesta versão** | **Pendente** | Exige calendário completo de pagamentos, fontes financeiras e decisão sobre o colchão de liquidez. |

**A conta de aproximadamente 19% do PIB para 2026 ainda não foi validada.** Precisamos identificar a fonte e a classificação de suas parcelas. Juros já estão nos vencimentos do PAF; em determinadas tabelas orçamentárias, a atualização monetária pode aparecer tanto no principal atualizado quanto nos juros nominais. A [metodologia](metodologia.md) mostra como evitar essas duas possíveis duplicações.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| [Resultado da conciliação](data/results/resumo.md) | Conta oficial de 2026, ponte incompleta de 2027 e cenários de primário. |
| [Metodologia](metodologia.md) | Perímetro, sinais, diferenças entre orçamento e caixa, atualização monetária e denominadores. |
| [Pendências](pendencias.md) | O que falta, por que importa e onde procurar. |
| [Fontes oficiais](sources/README.md) / [catálogo CSV](sources/fontes.csv) | Links, páginas, instituições, datas e limitações. |
| [Valores extraídos](data/inputs/valores_oficiais.csv) | Dados oficiais granulares; cada linha aponta a fonte e a localização. |
| [Hipóteses de 2027](data/inputs/hipoteses_2027.json) | Ajustes ainda não apurados e convenções de sinal; nenhum valor foi imputado. |
| [Diagnóstico da classificação de 2026](data/inputs/diagnostico_ploa2026.csv) | Principal, atualização monetária e juros no PLOA original; não é uma previsão atualizada. |
| [Script de conciliação](scripts/conciliar.py) | Reproduz as tabelas a partir dos dados e das hipóteses. |
| [Validação](data/results/validacao.json) | Fechamento aritmético, arredondamento e controle de dados ausentes. |
| [Download das fontes](scripts/baixar_fontes.py) | Baixa PDFs oficiais e registra SHA-256; preserva os links mesmo se o portal estiver indisponível. |

## Como atualizar

```bash
python PAF/scripts/conciliar.py
# Opcional: baixar os PDFs das fontes para consulta local.
python PAF/scripts/baixar_fontes.py
```

Os scripts usam apenas a biblioteca padrão do Python. Os CSVs usam `;` como separador; valores numéricos usam ponto decimal e estão em R$ bilhões. Nos arquivos de resultados, um campo vazio significa **pendente**, não zero.

Atualizar os dados de entrada com a fonte e a referência temporal, preencher somente ajustes apurados e rodar o script. Manter as hipóteses separadas dos dados oficiais. Antes de marcar a base temporal de 2027 como conciliada, conferir todos os pagamentos do ano, inclusive fluxos gerados por emissões no próprio ano e recompras.

**Próximo marco:** obter a abertura de principal e juros de 2027 entre mercado e BCB e a passagem de dotações para pagamentos. Quando o PAF 2027 estiver disponível, acrescentar sua conta oficial sem apagar a referência do PLOA.
