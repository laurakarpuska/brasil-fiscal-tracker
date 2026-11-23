# Siga Brasil: projeção fiscal de curto prazo

**Início: 23/11/2026.** Alvo: resultado primário mensal do Governo Central, acima da linha, na definição do Resultado do Tesouro Nacional (RTN). Horizonte inicial: mês corrente, dois meses seguintes e fechamento do ano. Proposta de pesquisa para incorporar execução orçamentária parcial à projeção por componentes.

**Estado atual:** fontes e consultas mapeadas, metodologia documentada, referência quantitativa da IFI transcrita e ferramentas iniciais de ingestão implementadas. **Ainda não temos extração tabular própria do Siga, histórico conciliado nem previsão numérica validada.** O acesso direto ao painel falhou neste ambiente e os downloads do Tesouro retornaram HTTP 503. Isso descreve o acesso desta sessão; não demonstra indisponibilidade geral dos serviços.

## Modelo de partida

`Primário = receita primária bruta − transferências por repartição − despesa primária`.

O Siga entra como indicador de execução por componente. A ponte proposta é **Siga → Tesouro no critério valor pago → RTN no critério pagamento efetivo**. A documentação do Tesouro distingue emissão da ordem bancária de saída da Conta Única. Por isso, `pago do exercício + RAP pago` é o ponto de partida da despesa observada, sujeito a classificação e conciliação.

Começaremos com um benchmark sazonal simples por rubrica e verificaremos se a execução do Siga melhora as previsões fora da amostra. A [metodologia](docs/metodologia.md) define o alvo, a ponte, os cortes de informação e os critérios de validação.

## O que já está disponível

| Arquivo | Uso |
| --- | --- |
| [Metodologia](docs/metodologia.md) | Modelo, componentes, conciliação, validação e diagnóstico de postergação |
| [Roteiro de extração](docs/extracao.md) | Consultas iniciais, universo, métricas e preservação das versões |
| [Piloto de combustíveis](docs/piloto_combustiveis.md) | Caso concreto, valores de referência e interpretação |
| [Agenda](AGENDA.md) | Próximos passos e condições para primeira projeção |
| [Catálogo de fontes](sources/catalogo.json) | Links oficiais e estado de verificação |
| [Contrato do CSV normalizado](config/export_contract.json) | Esquema interno de entrada, ainda sujeito à exportação real |
| [Registro de acesso](sources/access_status_2026-11-23.json) | Resultado efetivo da tentativa de coleta dos catálogos |

A referência do piloto está em [JSON](data/reference/ifi_raf118_combustiveis_2026-11-17.json), com origem, página, data de extração reportada pela IFI e identificação de mês parcial. A [conferência reproduzível](data/reference/ifi_reference_checks.json) verifica somas e agrupa as ações. Esses arquivos não são microdados extraídos diretamente do Siga.

## Primeira janela de trabalho

- **2023–2025:** histórico para sazonalidade, calendários e comparação da execução.
- **2026:** meses fechados e posição mais recente disponível, cada um com seu corte efetivo.
- **Primeiro piloto:** ações `00QU`, `00Y4`, `00Y3`, `00YN` e `00YO`, relativas a subvenções a combustíveis.
- **Primeira expansão:** pessoal, RGPS, BPC, benefícios/transferências de renda, demais obrigatórias e discricionárias. Precatórios e emendas são marcações que devem preservar uma partição sem dupla contagem.

Os fluxos mensais serão agregados para acumulado no ano e 12 meses. A apresentação em % do PIB depende da série nominal adequada. O objeto mensal deste projeto é distinto do modelo de juros em 12 meses de `modelos_fiscais/`.

## Como executar a parte implementada

Executar da raiz do repositório, com Python 3.9+ e base de fusos horários do sistema. Os scripts usam apenas a biblioteca padrão.

```bash
# Conferir a referência numérica transcrita da IFI.
python siga_short_term/scripts/check_reference.py

# Executar os testes da ingestão.
python -m unittest discover -s siga_short_term/tests -v

# Descobrir recursos atuais dos dois catálogos oficiais.
# Usar uma pasta nova a cada execução para preservar versões.
python siga_short_term/scripts/discover_tesouro.py --out siga_short_term/data/raw/tesouro_2026-11-23

# Depois de obter e normalizar explicitamente uma exportação real do Siga:
python siga_short_term/scripts/validate_siga_export.py caminho/export_normalizado.csv --out siga_short_term/data/processed/primeira_validacao
```

O primeiro script faz apenas a conferência da transcrição. O segundo script de coleta descobre **metadados do Tesouro**, não uma API do Siga. O validador recebe um **CSV já normalizado**: não interpreta universalmente arquivos XLSX/CSV nativos do portal e não produz primário ou previsão. Só calcula pago + RAP por linha, preservando a periodicidade.

O contrato v0 exige quatro medidas numéricas na mesma periodicidade. Se a exportação de pagamentos não trouxer empenhado ou liquidado, não preencher com zero: preservar o original e adaptar o contrato com indicadores explícitos de disponibilidade. A origem dos RAP e classificações mais finas devem permanecer na extração bruta; o esquema agregado v0 não basta para a conciliação detalhada.

## Integração com o repositório

- [Governo Central](../governo_central/README.md): histórico RTN e comparações orçamentárias. O script existente ainda precisa ser validado contra a planilha corrente.
- [Tracker fiscal](../tracker/index.md): incorporar os eventos com efeito de caixa, sem transformar propostas em execução.
- [Primário e dívida](../primario_e_divida/README.md): integração futura após compatibilizar Governo Central/acima da linha com o conceito utilizado na dívida.
- [Registro da discussão](../research_log/2026-11-23.md).

As premissas anuais existentes permanecem como cenários separados até haver conciliação documentada. Nenhuma previsão foi substituída por este módulo. Não há atualização agendada.

**Crédito de origem dos dados Siga:** SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen).
