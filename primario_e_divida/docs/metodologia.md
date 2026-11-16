# Metodologia e limites de interpretação

## 1. Identidade da dívida

Todos os exercícios usam:

$$d_t=\frac{1+i_t}{1+g_t}d_{t-1}-s_t+f_t$$

`d` é dívida/PIB; `i`, custo nominal; `g`, crescimento nominal do PIB; `s`, superávit primário/PIB; `f`, outros fluxos de dívida/PIB. O arquivo original mantém `f = 0`. Juros e crescimento são anuais. A razão dívida/PIB inicial é 82,5% em dezembro de 2026, uma **projeção da IFI**, não um estoque observado de fim de ano.

Em 2027, o primário do setor público de −0,7% do PIB recebe uma pressão separada de R$40 bilhões, ou 0,2752% do PIB, produzindo −0,9752%. A partir de 2028, o script usa a trajetória arquivada, sem extrapolar aqueles R$40 bilhões. Isso não pressupõe que as medidas que motivaram o cenário tenham efeito econômico nulo nos demais anos: apenas reproduz a parametrização original.

O R$40 bilhões é um **teste adverso de pressão fiscal**, atribuído no arquivo original à discussão da IFI, e não uma afirmação de que esse montante tenha sido aprovado ou integre a base legal do orçamento. A opção `--without-extra-pressure` o retira. Receitas adicionais estão zeradas; o PLP 299 não entra no cenário.

## 2. Os três exercícios

### Custo constante

Aplica custo nominal de 13,0457604339% em todos os anos. O crescimento nominal varia com a projeção do PIB. É uma conta de sensibilidade ao custo escolhido, sem migração da carteira ou alteração de prêmio de risco.

### Curva e vencimentos

Usa a trajetória de custo efetivo construída na aba original `Curva e custo`, com curva ANBIMA de 4 de novembro de 2026 e composição da dívida de agosto de 2026. O custo passa de 12,7605% em 2027 a 13,9014% em 2030; 2035–2036 repetem o custo calculado para 2034. O Python recebe essa trajetória pronta em `assumptions.csv`; os cálculos de construção da curva permanecem auditáveis na planilha-fonte.

### Estocástico reduzido

O fator anual da dívida do modelo de curva é multiplicado por `exp(choque)`. Os choques históricos foram obtidos de:

$$u_t=\log(1+\text{Selic}_t)-\log(1+\text{crescimento real}_t)-\log(1+\text{deflator}_t)$$

A série 2000–2025 é centrada na média; inclui os anos da pandemia. O sorteio original usou blocos móveis de dois anos e semente `20261109`. A matriz arquivada de **2.000 trajetórias × 10 anos** é reutilizada exatamente, preservando a reprodução dos resultados. O histórico e os choques centrados também estão disponíveis para auditoria; o script não refaz o sorteio.

É um exercício reduzido inspirado na discussão de risco fiscal de Blanchard. **Não reproduz um modelo estrutural completo, não é o exercício anterior de 20.000 trajetórias e não estima default.** Selic é uma aproximação histórica para a variação do diferencial juros-crescimento, não uma observação do custo efetivo de toda a DBGG. O centramento é em logaritmos; a média aritmética dos fatores simulados não é obrigada a coincidir com o fator determinístico.

## 3. Dois testes diferentes de primário

**Estabilização anual.** O primário que mantém a dívida/PIB igual à do início de cada ano é:

$$s_t^*=\left(\frac{1+i_t}{1+g_t}-1\right)d_{t-1}+f_t$$

Usa a dívida de abertura do cenário correspondente. O `additional_primary_gap` dos resultados anuais é `s_t* − s_t` e representa a diferença em relação ao primário assumido naquele ano.

**Primário constante para uma meta final.** O script encontra o mesmo superávit/PIB em todos os anos de 2027 até o horizonte escolhido, suficiente para alcançar dívida final de 82,5%, 80% ou 70% do PIB. Esse superávit **substitui integralmente o primário original**. Não é um acréscimo ao resultado projetado nem implica dívida estável em cada ano intermediário.

Para cada fator `A`, a recursão preserva os coeficientes `G`, `H` e `J` em `d_T = G × d_0 − H × s + J`. Logo, `s = (G × d_0 + J − meta)/H`. O script resolve a conta para cada trajetória e testa o resultado por substituição direta.

Na versão estocástica, P50 e P80 são percentis do superávit requerido entre as trajetórias. Condicionalmente a esses fatores e à linearidade do exercício, usar P80 permite atingir ou superar a meta de dívida em cerca de 80% dos sorteios. **Isso não é uma probabilidade estimada de solvência ou de default.**

## 4. Reprodução e proveniência

Os inputs em CSV foram extraídos dos valores e das fórmulas da planilha arquivada. `reference_results.npz` preserva os resultados calculados no arquivo original para verificar a reprodução independente em Python. O teste padrão compara as duas trajetórias determinísticas, todas as trajetórias estocásticas, os quantis e o primário constante de cada trajetória. Tolerância de comparação: `1e-10`, em razão do PIB.

O arquivo original está preservado sem alterações e identificado por SHA-256 em `sources/provenance.json`. `sources.csv` registra os links e as datas das fontes citadas no exercício original. A organização do repositório não constitui nova coleta ou verificação de todas essas séries oficiais. O `run_summary.json` registra também o hash de cada input efetivamente utilizado.

## 5. Limitações econômicas

- O primário usa uma aproximação de setor público para uma medida de dívida do governo geral. A ponte entre coberturas institucionais não está totalmente calibrada.
- A trajetória combina projeções da IFI de outubro de 2026 para 2027 e de junho de 2026 para 2028–2036. Não constitui uma única previsão oficial contemporânea.
- As taxas não respondem endogenamente a austeridade, credibilidade, dívida ou risco soberano. Também não há multiplicador fiscal, reação monetária ou efeito automático de composição do gasto sobre crescimento.
- Não há modelagem explícita de câmbio, compra de ativos, reconhecimento de passivos, receitas de privatização ou outros ajustes estoque-fluxo. Todos os outros fluxos estão zerados.
- O histórico curto, a inclusão da pandemia e o método de blocos influenciam a dispersão. As faixas não abrangem todos os riscos institucionais ou econômicos.
- Um ganho temporário de caixa não pode ser convertido em superávit permanente sem hipótese adicional. Incluir o PLP exige escolher a cobertura, a adicionalidade e a duração de cada medida; o código não faz essa escolha automaticamente.

Por essas razões, as contas mostram **quanto a dinâmica da dívida é sensível às hipóteses escolhidas**, e não um tamanho de ajuste que valha independentemente das condições financeiras e macroeconômicas.
