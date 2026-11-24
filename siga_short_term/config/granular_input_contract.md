# Contrato normalizado de execução granular — v1.0

Arquivos reais em diretório imutável por vintage, separados dos exemplos sintéticos. O modelo não infere códigos ausentes.

## Crosswalk
JSON array de registros de evidência. Identificador exato, campos string (zeros à esquerda preservados):
- receita: kind=revenue, exercise, sphere, primary_id, nature, uo, source_code;
- despesa: kind=expense, origin_year, sphere, eof, uo, action, function, subfunction, source_code, gnd, nature, modality, payment_type (pago/rap).
Harmonizar códigos, não descrições; exercício de origem de RAP obrigatório. Se dimensão indisponível, interromper e versionar contrato após demonstrar ausência de colisões.
Cada registro: disposition=include/exclude; evidence_source (ID no manifesto), evidence_locator, reason. Receita incluída exige rubric_id verificado por natureza e perímetro RTN; despesa incluída exige rtn_account (código da hierarquia RTN 1.5, não ação). Excluídos não têm rubrica. EOF0 ou receita financeira incluída exige financial_impact_evidence específico. Chaves conflitantes bloqueiam; não resolver por frequência.
Fonte prevista da classificação por chave: [arquivo oficial Tesouro set/2026](https://www.tesourotransparente.gov.br/ckan/dataset/despesas-e-transferencias-totais/resource/a3e4e64b-3378-4d9c-9ee2-f70e69614e53). A tabela 1.5 fornece hierarquia e totais, não de-para de ações.
Comando: node siga_short_term/scripts/granular_engine.mjs crosswalk siga_short_term/config/rubrics_v1.json RECORDS.json CROSSWALK.json

## Bundle de execução
JSON: month, as_of (YYYY-MM-DD), mode=closed/partial pelo calendário, unit=BRL, unit_confirmed boolean, allow_inferred_unit (opt-in), raw_coverage_reviewed=true após revisar período efetivo, history_kind=revised/real_time, allow_unvalidated_bridges (false por padrão). sources: objeto ID -> {url,captured_on,sha256,local_path}, caminho relativo ao bundle e hash dos bytes arquivados; CLI verifica todos.
rows: array normalizado, uma linha por grão e tipo de pagamento; campos da chave acima, raw_id único, month, source_id. Receita: gross_brl,deduction_signed_brl,net_brl (strings decimais em reais, com sinal e ponto, até 2 casas). Despesa: amount_brl string; Pago (origin_year corrente) e RP Pago (origin_year anterior) separados. Esferas F/S. Flags desconhecidas com valor não zero bloqueiam. Preservar extrato e transformação. Normalização de cabeçalhos XLSX reais ainda pendente.
controls: R_PRIMARY,R_FINANCIAL,E_PRIMARY,E_FINANCIAL -> {amount_brl,source_id}; consultas agregadas independentes, mesmo universo/esfera/período/corte. Não calcular controle pelas linhas detalhadas. Comparação exata em centavos.
zero_rubrics: [{rubric_id,reason,source_id}] certificadas sem execução no recorte. Ausência de linhas sem evidência bloqueia. 
known_adjustments_review: {reason,source_id}; known_adjustments: [{id,rubric_id,amount_brl_mn,basis,reason,source_id}]. Ajuste identificado apenas se não consta do SIGA mapeado; basis=revenue_effective para R, value_paid para T/G. Sinal de aumento/redução do bloco. Lista vazia exige revisão explícita.
history: pares mensais {rubric_id,month,origin_date,available_on,siga_snapshot_on,mapped_plus_known_brl_mn,rtn_brl_mn,basis,siga_source,rtn_source}. Origem posterior ao mês e anterior à divulgação; mesmo conceito e regras de classificação. Histórico revisado não é vintage real. Não usar RTN como proxy de SIGA ausente.
cash_bridge: {sharing_brl_mn,expenditure_brl_mn,method,training_end,source_id}; ajuste efetivo menos valor pago separado T/G; por ora mediana últimos 12 meses divulgados pós-2019, calculada a partir da base RTN. Não somar ajuste de cobertura outra vez.
partial: daily_remainders, saída do estimador diário anterior, status=component_remainders_estimated, mesmo mês/corte e todas as 39 rubricas; observado coincide com fiscal mapeado. Se faltam vintages, falhar e publicar diagnóstico ou benchmark sazonal identificado.
Comando: node siga_short_term/scripts/granular_engine.mjs forecast siga_short_term/config/rubrics_v1.json BUNDLE.json GRANULAR_OUTPUT.json CROSSWALK.json
Saída: granular_provisional, 39 componentes, observado, RAP/reclassificação financeira como memorandos, restante, ajustes conhecidos, resíduo, R/T/G e primário. Chave não mapeada gera blocked_unmapped e auditoria, sem saldo. Não há distribuição proporcional.
