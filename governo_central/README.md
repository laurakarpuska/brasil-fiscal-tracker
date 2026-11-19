# Receitas e despesas primárias do governo central — série longa e projeções

**Data de organização: 19/11/2026.** Esta pasta preserva a comparação PLOA 2027 × IFI apresentada na discussão do *Year Ahead* e documenta a construção de uma série histórica longa.

## Tabela de projeções 2027

[Comparação PLOA × IFI — CSV](projecoes_2027_ploa_ifi.csv). Unidade: **R$ bilhões correntes**. Números transcritos da tabela de trabalho da conversa; **ainda precisam de conferência linha a linha contra as tabelas oficiais da IFI antes de serem tratados como base auditada**.

**Atenção:** os componentes obrigatórios apresentados são **selecionados**; não somam a despesa obrigatória total. A rubrica de precatórios pode ter tratamentos e classificações distintos. A diferença entre a receita líquida e a despesa total produz o resultado primário, sujeito a arredondamento e ajustes metodológicos. Não somar subtotais com seus componentes.

## Histórico de longo prazo: fonte oficial

- [Resultado do Tesouro Nacional — Série Histórica](https://www.tesourotransparente.gov.br/ckan/dataset/resultado-do-tesouro-nacional), dados mensais **desde janeiro de 1997**, com arquivo XLSX e API.
- [Manual Externo RTN](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/28153_894487/Manual%20Externo%20RTN%20VF.pdf): conceitos, mudanças de classificação e rubricas.
- [Despesas da União mensais desde 2008](https://www.tesourotransparente.gov.br/ckan/organization/c646886c-711a-4094-8340-3eec2c1dcdd2?license_id=cc-by&res_format=CSV&res_format=Visualiza%C3%A7%C3%A3o&tags=Despesas&tags=Governo+Central&tags=Previd%C3%AAncia&tags=RTN): fonte complementar para despesa paga.

**Status da coleta:** fonte oficial e janela histórica identificadas; **séries históricas ainda não importadas**. Não preencher lacunas com valores inferidos ou com projeções.

## Esquema histórico recomendado

Frequência mensal, 1997–último mês disponível, R$ milhões nominais originais e conversão explícita para R$ bilhões. Colunas: mês, receita administrada, receita RGPS, não administrada, receita bruta, transferências, receita líquida, RGPS, pessoal, BPC, abono/seguro, Fundeb, precatórios, demais obrigatórias, discricionárias, despesa total, resultado primário, fonte, vintage, classificação.

Publicar três saídas: **mensal nominal**, **12 meses acumulados** e **% PIB nominal 12 meses**. Somar fluxos, não estoques. Gerar ainda tabela anual e pontes de revisão entre PLOA, IFI e projeção interna.

## Cuidados históricos

1. Classificações de benefícios, despesas obrigatórias e discricionárias mudaram ao longo de 1997–2026; registrar quebras e não criar série homogênea fictícia.
2. A série do Tesouro é **acima da linha**, enquanto o primário consolidado usado nas projeções de dívida é **abaixo da linha** do BCB. Conciliar as diferenças.
3. Separar despesas pagas no exercício e restos a pagar; não confundir empenhado, liquidado e pago.
4. Não duplicar precatórios nem misturar exclusões de meta com despesa efetiva.
5. Manter a projeção IFI e a projeção do PLOA como vintages separadas; atualizar sem sobrescrever a versão histórica.

## Atualização automática — RTN

Script publicado: [update_rtn.py](update_rtn.py). Descobre a versão corrente da planilha histórica no catálogo oficial CKAN, baixa o XLSX e extrai as linhas mensais **preservando o nome da aba, o código e a descrição original da rubrica**, sem classificar automaticamente categorias que mudaram ao longo do tempo.

```bash
python -m pip install -r governo_central/requirements.txt
python governo_central/update_rtn.py
# Alternativa sem acesso ao catálogo, usando arquivo oficial já baixado:
python governo_central/update_rtn.py --input /caminho/seriehistorica.xlsx
```

Arquivos de saída (gerados localmente em `governo_central/data/`): `rtn_source_latest.xlsx`, `rtn_monthly_long.csv` e `manifest.json` com fonte, data de coleta, hash e inventário das abas. **Não faz commit automático**; a atualização do GitHub deve ocorrer após revisão dos resultados.

**Estado de validação:** código implementado, mas **download e extração não foram executados contra o arquivo oficial neste ambiente** (sem conexão de rede do runtime). O parser exige cabeçalhos mensais reconhecíveis e falha explicitamente se nenhum for encontrado. Ainda falta a etapa de harmonização de rubricas, séries 12m e % do PIB, e checagens de identidade do RTN. Não tratar a base longa como pronta para uso analítico antes dessa validação.
