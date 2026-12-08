# Receitas e despesas primárias do governo central — projeções e séries históricas

**Atualizado: 8/12/2026.** Esta pasta preserva a comparação PLOA 2027 × IFI e documenta a construção de uma série histórica longa. O modelo de despesas e sua validação estão em [`expenditure_simulator/`](../expenditure_simulator/README.md).

## Comparação de projeções 2027

[Comparação PLOA × IFI e pontes orçamentárias/fiscais — CSV](projecoes_2027_ploa_ifi.csv). Unidade: **R$ bilhões correntes**. A comparação agrega linhas selecionadas da tabela de caixa PLOA/IFI e acrescenta uma ponte orçamentária distinta com totais da Tabela 14, exclusões da Tabela 15 e exclusões da meta primária.

Perímetros principais:

- PLOA: R$3.418,4506 bi de dotações primárias, incluindo R$592,3622 bi de transferências. A despesa primária líquida orçamentária é R$2.826,0884 bi; R$2.576,5441 bi estão dentro do limite, frente a um limite oficial de R$2.576,5446 bi. Os R$0,0005 bi são diferença de arredondamento da apresentação.
- O total oficial de exclusões do limite na Tabela 15 é R$249,5444 bi. As linhas individuais incluem categorias agregadas, sublinhas e possíveis sobreposições; não somar categorias entre si nem com o total.
- Na projeção financeira/de caixa, o gasto PLOA é R$2.830,1 bi e a receita líquida é R$2.848,7 bi, gerando resultado primário efetivo de R$18,6 bi. A diferença de R$4,0116 bi frente à despesa orçamentária líquida é uma ponte de escopo/timing, não uma identidade entre caixa e dotação.
- A IFI projeta gasto de R$2.806,9 bi, receita líquida de R$2.720,8 bi e resultado efetivo de −R$86,1 bi. PLOA supera IFI em R$127,9 bi de receita e R$23,2 bi de gasto; o resultado diverge R$104,7 bi.
- Exclusões da meta primária são separadas das exclusões do limite. Na PLOA 2027, o total itemizado é R$64,7356 bi; acrescentado ao saldo efetivo, resulta em saldo ajustado à meta de R$83,3356 bi.
- Para 2026, a projeção do quinto RARDP do Tesouro é saldo efetivo −R$89,3065 bi, exclusões de R$76,9847 bi e saldo ajustado −R$12,3218 bi.

A série completa de valores, escopos e notas está no CSV. Não somar transferências, despesa orçamentária e caixa como se fossem uma única medida.

## Dados históricos e validação

A série histórica RTN detalhada paga desde 2008 foi importada e é usada no simulador de despesas, junto com IPCA, DBGG e insumos administrativos de AEPS, MTE e MDS. A janela anual comparável atualmente construída é 2008–25; 2026 está parcial e não é tratado como ano realizado. Os resultados são fluxo de caixa pago, não empenho nem dotação.

O simulador publica validação rolling-origin, comparação com Treasury RARDP 2026, PLOA e IFI 2027, cenários até 2036, tabela de exclusões do limite/meta e documentação de rubricas. Isso não conclui a harmonização desde 1997: quebras históricas de classificação ainda impedem apresentar uma série longa homogênea. Ver pendências em [`expenditure_simulator/tasks.md`](../expenditure_simulator/tasks.md).

## Fontes oficiais e atualização do RTN

- [Resultado do Tesouro Nacional — Série Histórica](https://www.tesourotransparente.gov.br/ckan/dataset/resultado-do-tesouro-nacional), dados mensais desde janeiro de 1997, com arquivo XLSX e API.
- [Manual Externo RTN](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/28153_894487/Manual%20Externo%20RTN%20VF.pdf): conceitos, mudanças de classificação e rubricas.
- [Base de despesas mensais desde 2008](https://www.tesourotransparente.gov.br/ckan/organization/c646886c-711a-4094-8340-3eec2c1dcdd2?license_id=cc-by&res_format=CSV&res_format=Visualiza%C3%A7%C3%A3o&tags=Despesas&tags=Governo+Central&tags=Previd%C3%AAncia&tags=RTN): fonte de despesa paga usada pelo simulador.

Script para descobrir e importar a vintage histórica: [update_rtn.py](update_rtn.py).

```bash
python -m pip install -r governo_central/requirements.txt
python governo_central/update_rtn.py
# Alternativa sem acesso ao catálogo, usando arquivo oficial já baixado:
python governo_central/update_rtn.py --input /caminho/seriehistorica.xlsx
```

O script extrai rubricas mensais preservando nome de aba, código e descrição originais, sem classificar automaticamente categorias com mudança histórica. As saídas são `governo_central/data/rtn_source_latest.xlsx`, `rtn_monthly_long.csv` e `manifest.json`. A importação longa desde 1997 ainda requer validação de cabeçalhos, tratamento documentado das quebras, conciliação de identidades e medidas mensal, 12m e % do PIB. Não preencher lacunas com valores inferidos.

## Regras de uso

1. Separar pago, empenhado, liquidado e dotação; registrar a vintage e o escopo de cada comparação.
2. Distinguir resultado efetivo acima da linha, exclusões de meta, teto de pagamento e resultado abaixo da linha do BCB.
3. Não duplicar precatórios nem combinar exclusões do limite com exclusões da meta.
4. Manter os vintages PLOA, IFI, Tesouro e PLDO separados e preservar cada revisão para avaliação posterior.
