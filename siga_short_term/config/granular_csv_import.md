# Importação declarativa de exports CSV
O importador transforma arquivos CSV arquivados em JSON normalizado conforme [contrato granular](granular_input_contract.md). Não interpreta a classificação econômica ou inventa campos. A primeira execução requer conferir o leiaute real de cada export (SIGA/STN); a partir daí, reutilizar receitas de importação por versão do universo/ano.

```bash
node siga_short_term/scripts/prepare_granular_inputs.mjs RECIPE.json NOVA_PASTA
```

RECIPE.json contém bundle_template (caminho relativo à receita), exports (lista). Bundle template deve conter campos de identificação do mês, corte, modo, manifesto sources, controles independentes, zero_rubrics, known_adjustments, revisão, cash_bridge e demais metadados do contrato; rows e history vazios. Cada export contém:
- id único; source_id referenciado em sources (local_path relativo ao bundle_template; SHA256 verificado); target=rows, crosswalk_records ou history.
- delimiter vírgula/ponto-e-vírgula/tab; encoding UTF-8 por padrão (TextDecoder, informar explicitamente outro encoding se necessário).
- filters opcionais [{column:"Cabeçalho real",values:["valor exatamente observado"]}]; filtros registram contagem excluída. Manter controles consistentes.
- fields: objeto chave de saída -> {column:"Cabeçalho exato",op:"text|code|month|year|brl_plain|brl_pt|brl_en|mn_number"} ou {literal: valor}. Literal só para campo definido comprovadamente pelo recorte/metadado (e.g. tipo de consulta), nunca para substituir dimensão indisponível. code extrai prefixo antes de " - " se presente e mantém zeros; brl_* exige formato explícito e centavos; não tenta inferir locale. mn_number recebe R$ milhões com ponto decimal. month aceita YYYY-MM, YYYY/MM, MM/YYYY civil. Parser suporta campos entre aspas e delimitadores internos. Falha em cabeçalho ambíguo ou ausente.
- rows recebe raw_id e source_id automaticamente; crosswalk_records recebe evidence_source e evidence_locator pelo ordinal do registro. Para pagamento e RAP, usar consultas/receitas de importação separadas, com exercício de origem verificado. Não dividir dois valores de um subtotal sem a dimensão de origem.
- history: usar CSV de pares previamente reconciliados, não RTN sozinho. O importador não produz pares históricos sem dados SIGA. 
Saídas: bundle.json, crosswalk_records.json e import_diagnostics.json com contagens e hashes. Caminhos das fontes são rebaseados relativamente ao novo bundle; não duplicar microdados. Conferir os originais, filtros, totais e classificação antes do runner. 
O adaptador foi testado em 49 linhas do CSV agregado de receita arquivado: as duas linhas primárias de novembro somam R$35.938.186.320,39, com identidades preservadas. Esse teste comprova leitura de fonte real, não classificação granular. O teste de separador brasileiro, aspas e códigos é sintético. O template está vazio intencionalmente; os cabeçalhos efetivos das consultas granulares devem ser adquiridos e inspecionados.
