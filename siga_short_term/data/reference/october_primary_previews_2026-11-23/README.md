# Prévias do primário de outubro de 2026

As duas publicações oficiais consultadas estimam superávit mensal do Governo
Central próximo de R$ 52 bilhões. Este pacote preserva essas referências e os
documentos originais para comparação com o modelo do projeto.

| Publicação | Superávit de outubro | Receita líquida | Despesa primária | Informação temporal |
|---|---:|---:|---:|---|
| Ipea, Carta de Conjuntura | R$ 51,9 bi | R$ 252,9 bi | R$ 201,1 bi | Página datada de 17/11/2026; PDF indica divulgação em 18/11/2026 |
| Conof, Câmara dos Deputados | R$ 52,0 bi | R$ 253,0 bi | R$ 201,1 bi | Documento de novembro; Tesouro Gerencial extraído em 10/11/2026 |

As estimativas correspondem ao resultado primário mensal **acima da linha**,
no perímetro do Governo Central, construído a partir de receitas e despesas.
São prévias associadas ao conceito do RTN/STN. Sua incorporação a cenários para
o primário abaixo da linha do BCB exige uma hipótese explícita de conversão.
O consolidado também exige considerar governos regionais e estatais.

## Fontes e datas

- [Ipea: página da estimativa](https://www.ipea.gov.br/cartadeconjuntura/index.php/2026/11/estimativa-preliminar-do-resultado-primario-do-governo-central-em-outubro-de-2026/).
- [Ipea: texto completo em PDF](https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/11/261117_cc_72_nota_2_siafi.pdf).
- [Conof: prévia em PDF](https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/ST_16694_2026_Previa_Resultado_Primario_Acumulado_outubro2026.pdf).

O Ipea usa execução orçamentária do Siafi. A data exata dessa extração não foi
identificada no texto consultado. A diferença entre a data da página, dia 17,
e a data impressa no PDF, dia 18, foi preservada. A Conof informa extração do
Tesouro Gerencial em 10/11/2026 e adverte que ajustes, atualizações,
classificação e escopo da consulta podem alterar o resultado posterior.

O manifesto distingue a data de referência, a data da publicação quando
identificada, a data de extração declarada pelo autor e a aquisição dos arquivos
por este projeto em 23/11/2026. Os bytes originais ficam em `raw/`, com URLs,
status HTTP, tamanho e SHA-256 no manifesto.

## Preços, acumulados e arredondamentos

O valor de outubro de 2026 em preços desse próprio mês corresponde ao valor
corrente do mês. Isso permite comparar as prévias mensais com uma previsão
mensal em reais, respeitando o conceito de apuração.

O Ipea apresenta seus acumulados a **preços constantes de outubro de 2026**:
déficit de R$ 38,0 bilhões de janeiro a outubro e de R$ 36,0 bilhões em 12 meses.
Esses acumulados não são os fluxos correntes acumulados do SGS. Não devem ser
divididos diretamente pelo PIB corrente SGS4382 para produzir uma suposta
observação oficial de primário/PIB do BCB.

A Conof apresenta déficit acumulado de R$ 41,7 bilhões. Sua nota metodológica
corrige cada mês de 2025 para os preços do correspondente mês de 2026 e soma os
meses, uma convenção distinta de levar todos os meses aos preços de outubro.
Além disso, informa que seu recorte de janeiro a setembro fica R$ 3,5 bilhões
abaixo do RTN publicado por diferenças no tratamento dos fundos constitucionais,
Fies e cédulas e moedas. Esses agregados foram guardados como referência, sem
emenda às séries oficiais do projeto.

Os resultados de R$ 51,9 bilhões e R$ 52,0 bilhões são os valores publicados.
Subtrair receitas e despesas já arredondadas a uma casa pode não reproduzir a
última casa do resultado. Os valores publicados foram preservados separadamente.

## Uso no projeto

`parsed_previews.json` contém a transcrição estruturada, os conceitos e os
limites de comparação. A faixa de R$ 51,9–52,0 bilhões descreve duas prévias;
não é um intervalo de confiança. Ambas se apoiam em execução orçamentária
federal de sistemas administrativos relacionados.

Este pacote não altera observações do SGS nem do RTN. Cenários que o utilizem
devem conservar a referência estatística original e identificar o primário
externo assumido e a correspondência adotada para o alvo do BCB.
