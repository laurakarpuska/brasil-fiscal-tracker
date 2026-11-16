# Câmbio e anúncios fiscais — piloto descritivo

Execute `python scripts/update.py` nesta pasta (ou usando o caminho absoluto).
Dependências: Python 3, pandas, numpy, matplotlib.
O script baixa o CSV oficial do FRED, valida colunas, valores positivos e cobertura, registra a data da consulta e recria o gráfico e results.csv. Falhas interrompem a execução; não há preenchimento artificial de dados.

## Fontes
- https://fred.stlouisfed.org/series/DEXBZUS
- https://fred.stlouisfed.org/series/DEXMXUS
- https://fred.stlouisfed.org/series/DEXSFUS
Cotações H.10 do Federal Reserve, ao meio-dia de Nova York, moeda local por USD.

## Método
Somente observações disponíveis simultaneamente nas três séries. Variação = -100 ln(cotação / cotação anterior à data do anúncio). Positivo significa apreciação. Pares = média simples MXN/ZAR, não índice amplo de emergentes. Eixo horizontal conta observações comuns, não dias corridos nem todos os pregões brasileiros. Horizonte 1 corresponde à primeira observação posterior à data do anúncio; a base é a observação anterior à data do anúncio. Não são preços de fechamento.

## Eventos
- 12/01/2023: anúncio inicial do pacote Haddad. https://borainvestir.b3.com.br/noticias/haddad-anuncia-medidas-para-reduzir-rombo-nas-contas-publicas/
- 27/11/2024: pronunciamento noturno de gastos e IR; notícias antecipadas já circulavam. 28/11 sem cotação H.10 (feriado americano), portanto primeira observação posterior em 29/11. https://www.cnnbrasil.com.br/economia/money/macroeconomia/haddad-anuncia-pacote-fiscal-e-isencao-do-ir/
- 22/05/2025: anúncio IOF; revisão em 23/05 dentro da janela. https://www.gov.br/fazenda/pt-br/assuntos/noticias/2025/Maio/equipe-economica-divulga-contingenciamento-bloqueio-e-medida-para-ajuste-fiscal
- 11/11/2026: data do PLP299 adotada na nota; painel incluído automaticamente quando existir observação posterior. Confirmar horário de divulgação antes de interpretação intradiária.

## Limitações
Piloto não identifica causalidade, prêmio fiscal ou credibilidade. Notícias globais, dados macro, política monetária e notícias locais dos pares não foram controlados. As janelas não isolam surpresa e podem conter antecipação e reversões legislativas. Para publicação: ampliar comparação, marcar revisões e implementação, verificar DI e outras notícias. O script não contém dados DI nem supõe acesso à Bloomberg.

## Organização
- scripts/: código de atualização e geração.
- data/raw/: download original e registro de consulta.
- data/processed/: resultados calculados.
- figures/: gráfico gerado.
- sources/: referências e descrição das séries.

Para recriar sem download: `python scripts/plot.py`. Os caminhos são resolvidos em relação ao script, independentemente da pasta de execução. Para instalar dependências: `python -m pip install -r requirements.txt`.
