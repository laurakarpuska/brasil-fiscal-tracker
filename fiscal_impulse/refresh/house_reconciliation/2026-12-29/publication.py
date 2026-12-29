"""Promote only independently reproduced Excel, HTML and model outputs."""
from pathlib import Path
import json,sys,tempfile,unittest,io,re
from collections import Counter
from zipfile import ZipFile
from lxml import etree as ET
from openpyxl import load_workbook
from audit import validation,negative_tests,sha,numbers
from calibrate import HERE,IN,LEG,js,read,check,eq,POL,share
import test_vintage,books
def save(path,q):path.write_text(json.dumps(q,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
EVID=HERE/'evidence'
def dashboard(p):
    book=load_workbook(p/books.OPS,read_only=True,data_only=True)
    ws=book['Dashboard'];n=0;charts=0
    with ZipFile(p/books.OPS) as z:
        for name in z.namelist():
            if not re.search('/charts/chart[0-9]+.xml$',name):continue
            charts+=1
            for x in ET.fromstring(z.read(name)).findall('.//{*}ser/{*}val/{*}numRef'):
                area=x.findtext('{*}f').split('!')[1].replace('$','')
                cells=[row[0].value for row in ws[area]]
                for pt in x.findall('{*}numCache/{*}pt'):
                    value=pt.findtext('{*}v')
                    if value in ('',None):continue
                    eq(float(value),cells[int(pt.get('idx'))],area);n+=1
    book.close();check(charts==3 and n>=295,'dashboard charts');return n
def inputs():
    base=js(IN/'manifest.json');db=js(HERE/'debt.json')
    pinned={f.relative_to(HERE).as_posix():sha(f) for d in (IN,LEG,EVID) for f in sorted(d.iterdir()) if f.is_file()}
    for name in ['policy.json','debt.json','reader_template.html']:pinned[name]=sha(HERE/name)
    raw=js(EVID/'source_manifest.json')
    check(pinned['legacy/'+books.OPS]==js(IN/'assumptions.json')['workbook_sha256'],'tracker vintage')
    check(next(a['sha256'] for a in raw if a['name']=='rtn_release/rtn.xlsx')==base['workbook_sha256'],'RTN vintage')
    return dict(as_of=POL['as_of'],release=POL['release'],github='https://github.com/laurakarpuska/brasil-fiscal-tracker',
                review=POL['review'],main=POL['main'],release_meta={k:v for k,v in base.items() if k!='source'},
                files_sha256=pinned,reader_original_sha256='43f4cf3e4dced2a85d9a8b2f075d1764413b6a6dd10e70220e5092b1e162124c',
                debt_and_funding=db['sources'],debt_source_sha256=db['source_sha256'],fiscal=js(IN/'revenue_drivers.json')['sources'],
                series_cutoffs=read(IN/'source_coverage.csv'),source_history=raw,
                notes=['The acquisition history includes superseded requests and failed attempts. The validated November workbook is the file named rtn_release/rtn.xlsx.',
                       'PAF original verified separately for this release. The external SPE benchmark discrepancy is excluded from model inputs. The detailed BNDES source takes precedence over the older SGS series.'],
                checked_github_objects=js(EVID/'github_sources.json'))
def legacy_checks():
    tests=js(EVID/'original_checks.json');total=Counter(x['status'] for x in tests)
    check(len(tests)==395 and total['PASS']==388,'legacy check count')
    check({x['test'] for x in tests if x['status']=='FAIL'}=={'Dividend payer-level extraordinary classification','bcb_credit coverage','SPE revised 2024 ledger vs published ratios'},'unknown legacy failure')
    for name,token in [('main','Ran 5 tests'),('refresh','Ran 25 tests'),('verification','1162 failures 0'),('integrated','PASS explicit'),('forecast','PASS: accounting'),('replay','1944 reproduced')]:
        log=(EVID/(name+'.log')).read_text();check(token in log and 'Traceback' not in log,'test log '+name)
    return dict(total)
def report(d,a):
    aa=numbers(d/'annual.csv'); effect=numbers(d/'calibration_effects.csv')[-1]
    tables=''
    for r in aa[1:]:
        tables+='| '+r['scenario']+' | '+' | '.join(f'{x:+.4f}'.replace('.',',') for x in [share(r,'primary'),share(r,'struct'),r['structural_impulse_pp'],share(r,'demand'),r['demand_impulse_pp']])+' |\n'
    return f"""# Brasil | Auditoria da nota fiscal de 29 de dezembro de 2026

**Resultado da validação** — A projeção condicional passou nos controles de publicação e na reprodução integral. A decisão se refere ao cenário de pesquisa. A divulgação do resultado anual de 2026 ainda está pendente.

## Resultado e impulso

Saldos em % do PIB e impulsos em pontos percentuais do PIB. O sinal positivo indica expansão. O impulso corresponde ao saldo do ano anterior menos o do ano corrente no mesmo cenário. Os saldos são do governo central, antes das exclusões da meta. A medida de demanda incorpora os desembolsos adicionais do BNDES.

| Cenário | Primário | Estrutural | Impulso estrutural | Equivalente à demanda | Impulso à demanda |
|---|---:|---:|---:|---:|---:|
{tables}
As oito referências numéricas coincidem a quatro casas. A maior diferença absoluta nas {a['regression_cells']} células comparadas com as duas tabelas aprovadas foi {a['max_abs_regression_delta']:.2g} p.p. A diferença resulta da precisão anterior ao arredondamento dos arquivos do release.

## Da projeção por rubrica à previsão da casa

| R$ bilhões | 2026 | 2027 |
|---|---:|---:|
| PIB nominal | 13.667,1 | 14.533,4 |
| Primário do modelo desagregado | −39,865194 | −47,296630 |
| Receita tributária recorrente menor | −7,803206 | −13,370370 |
| Previdência maior | −6,000000 | −10,000000 |
| BPC maior | −1,000000 | −2,000000 |
| Receita líquida final | 2.596,582978 | 2.720,266988 |
| Despesa final | 2.651,251378 | 2.792,933988 |
| Primário final | −54,668400 | −72,667000 |

A deterioração estrutural de 2027 decorre da queda de {-effect['recurring_revenue_change']:.5f} p.p. da receita recorrente e do aumento de {effect['recurring_spending_change']:.5f} p.p. da despesa recorrente, em bases comparáveis. O modelo desagregado explica {effect['bottom_up_structural_impulse']:.5f} p.p. A variação da calibração entre os dois anos explica {effect['total_calibration_pp']:.5f} p.p., dos quais {effect['revenue']:.5f} vêm dos tributos, {effect['rgps']:.5f} da Previdência e {effect['bpc']:.5f} do BPC. A calibração representa uma hipótese da casa. A queda dos gastos extraordinários melhora o resultado observado e sai do cálculo estrutural dos dois anos.

- O modelo integrado foi reproduzido a partir do RTN original de novembro. As 1.944 linhas mensais e as 162 anuais coincidiram em todas as casas publicadas. As 891 observações de janeiro a novembro não receberam ajustes. Só dezembro foi alterado em 2026. Em 2027, os benefícios seguem o perfil mensal ordinário do modelo, excluídas as sentenças judiciais. O BPC não recebe décimo terceiro.
- O modelo atribui elasticidade unitária à base própria de cada tributo. A distribuição usa 14 tributos identificados e seus perfis de caixa. Os efeitos de medidas específicas saem dos pesos. Mantivemos transferências, rubricas mistas, receitas não tributárias, CIDE, RGPS arrecadado e demais compensações. A transição do PIS/Cofins para CBS e IS segue o perfil projetado. O arquivo weights.csv mostra as bases e os pesos.
- O ciclo econômico preserva as exposições anuais anteriores à calibração, de R$ 2.604,465360 bi e R$ 2.685,057523 bi. A segunda já descontava a reclassificação de R$ 34 bi na base congelada. Essa referência serve apenas ao ajuste cíclico. Para comparar as receitas e despesas da nota retiramos de ambas as rubricas R$ 31,5 bi na casa e R$ 34 bi no Tesouro, sem efeito no primário. A correção de petróleo usa a parcela selecionada de royalties da ANP, líquida do efeito da atividade. O imposto temporário de exportação é separado.
- Em 2026, R$ 54,275146 bi de dividendos menos a referência de R$ 47,272686 bi resultam em R$ 7,002460 bi excluídos do estrutural. Todos os dividendos saem da demanda, inclusive R$ 45,8 bi em 2027. Os R$ 11 bi líquidos da IFI entram uma vez no estrutural. Os R$ 22 bi brutos da Receita servem à limpeza da base de projeção corporativa de 2027, sem soma ao ajuste da IFI. Precatórios cancelados usam R$ 13,6 bi no estrutural e R$ 12,8 bi no caixa. A normalização de R$ 8,54 bi em 2027 só afeta o estrutural.
- A referência anual aprovada implica R$ 226,061039 bi do BNDES em 2026 e R$ 226,064690 bi em 2027. O acumulado observado até setembro foi preservado. O quarto trimestre distribui o restante pelo perfil original. O cenário condicional anterior estimava R$ 226,068341 bi para 2026. A diferença de R$ 0,007302 bi corresponde a cerca de 0,000025 p.p. no impulso. O coeficiente é 0,46.
- A série histórica de primário utiliza o BCB e a medida de demanda retoma o caixa do RTN. A ponte estatística é de −R$ 2,440638 bi em 2024 e +R$ 3,007199 bi em 2025. No Tesouro, os níveis publicados de 2027 implicam R$ 9 bi e o relatório informa R$ 8 bi. A diferença de −R$ 1 bi foi explicitada. A previsão da casa fecha sem rubrica de ajuste. O modelo de origem carrega −R$ 1 mil de arredondamento da despesa de dezembro. A diferença para as âncoras publicadas é inferior a R$ 321 em cada ano.
- No gráfico mensal, novembro usa o caixa do RTN em 12 meses e o PIB nominal acumulado do BCB. As classificações e os ajustes de novembro são condicionais. O PIB projetado segue o número de dias. O cálculo em 12 meses reaplica a fórmula com as médias de hiato e Brent da janela. Para tornar os fluxos mensais aditivos, a decomposição mensal dentro do ano aplica a taxa média anual à base de cada mês.

## Testes e reprodução

- As 25 verificações unitárias da revisão, as cinco da atualização integrada, os testes dos modelos de arrecadação e despesa e as 1.162 conferências dos produtos anteriores passaram. Os arquivos de execução estão em evidence. Os três testes de atualização futura também passaram, inclusive um fechamento anual e uma revisão sintética de R$ 1 bi no mês seguinte.
- A verificação independente cobriu identidades contábeis, soma de rubricas sem itens de memória, pesos, sinais, dupla contagem, comparações entre cenários, decomposições de 2025 a 2027 e reconciliação de dezembro com a janela de 12 meses.
- Foram conferidos {a['excel_values_checked']} valores nos arquivos Excel, {a['tracker_formulas']} fórmulas contadas no tracker, {a['dashboard_points']} pontos dos gráficos do painel e {a['html_values']} observações no HTML. A pasta de gráficos contém quatro gráficos nativos e cinco tabelas. O teste de elevar o RGPS de 2027 em R$ 1 bi aumentou ambos os impulsos em 0,006881 p.p., sem efeito em 2026. A reversão restaurou os níveis originais.
- As {len(a['mutations_rejected'])} alterações indevidas foram bloqueadas. O relatório JSON lista cada erro injetado e o motivo da rejeição. Duas execuções independentes geraram os mesmos bytes em todos os {len(a['sha256'])} produtos verificados, inclusive as duas planilhas e o HTML. As somas de verificação constam do relatório JSON.
- A dívida bruta do governo geral segue as tabelas 26 e 28 do RPF, enquanto o superávit estabilizador do governo central usa a tabela 32. O máximo do cenário de referência é de 92,1% do PIB em 2031. Em 2036 são 88% no cenário de referência e 96% no inicial. A despesa discricionária do Executivo em 2030 é de 1,5% do PIB. A ilustração consolidada de 4,0% tem perímetro distinto. Os vencimentos mensais arredondados somam R$ 0,1 bi a menos que o total do PAF.
- A necessidade adicional de financiamento é de R$ 113,267 bi frente ao orçamento aprovado e de R$ 91,267 bi frente ao plano, usando como aproximação o primário do projeto original. A exposição nominal à Selic sobe R$ 411,4 bi nos pontos médios das faixas. O arquivo debt_notes.md detalha os universos, as tabelas e as fontes.

## Divulgações pendentes e limites da evidência

A auditoria original foi preservada. Dos 395 controles, 388 passaram, quatro dependiam de divulgações e três registraram divergências. A exigência de identificar individualmente todos os dividendos de dezembro continua sem atendimento para um fechamento realizado. O cenário de pesquisa usa a classificação por referência aprovada. Não se atribuiu a nenhuma empresa o resíduo dos lançamentos agrupados.

- O resultado abaixo da linha do BCB estava disponível até outubro. Os dois controles de novembro do BCB e do RTN dependiam da mesma divulgação. O RTN acima da linha está confirmado até novembro.
- Os desembolsos detalhados do BNDES e o agregado por porte coincidiram até setembro. A série auxiliar de crédito do BCB parava em junho. Outubro em diante utiliza estimativas. A quarta pendência é o fechamento anual dos dividendos, com execução preliminar até 23 de dezembro.
- A diferença de R$ 12,008 bi entre a razão divulgada pela SPE para 2024 e sua lista de eventos continua registrada como ressalva de uma referência externa. Nenhum resíduo foi adicionado ao modelo.
- A hipótese de subsídios a combustíveis prevê R$ 55,25 bi pagos em 2026 e R$ 10,65 bi em 2027. O relatório do Tesouro não identifica o pagamento de autorizações anteriores. A projeção de caixa da casa permanece condicionada à execução de dezembro.

O manifesto identifica as fontes, as tentativas de coleta anteriores, os arquivos de entrada, os respectivos hashes e as versões do GitHub. Consulte as séries numéricas em annual.csv, changes.csv, calibration_effects.csv e monthly_scenarios.csv. O código e os arquivos de entrada permitem reproduzir os resultados sem nova consulta a dados públicos.
"""
def certify(p,repeat):
    a=validation(p)
    a.update(books.verify(p,p,LEG))
    a['dashboard_points']=dashboard(p)
    check(validation(repeat)=={k:v for k,v in a.items() if k not in ('excel_values_checked','tracker_formulas','native_exhibits','dashboard_points')},'different rerun')
    for k,v in books.verify(repeat,repeat,LEG).items():check(v==a[k],'second Excel audit')
    proof={'Fiscal_Audit.md','Fiscal_Audit.json','Source_Manifest.json'}
    def hashed(folder):return {f.name:sha(f) for f in sorted(folder.iterdir()) if f.is_file() and f.name not in proof}
    a['sha256']=hashed(p);check(hashed(repeat)==a['sha256'],'nonreproducible products')
    a['legacy']=legacy_checks()
    suite=unittest.defaultTestLoader.loadTestsFromModule(test_vintage)
    res=unittest.TextTestRunner(stream=io.StringIO()).run(suite);check(res.wasSuccessful() and res.testsRun==3,'future releases')
    a['mutations_rejected']=negative_tests(p);check(len(a['mutations_rejected'])==30,'negative tests')
    a['status']='PASS — conditional house forecast. See original source exceptions.'
    a['runs']=2
    save(p/'Source_Manifest.json',inputs());save(p/'Fiscal_Audit.json',a)
    (p/'Fiscal_Audit.md').write_text(report(p,a))
    print(a['status'],len(a['sha256']),'reproduced files',a['excel_values_checked'],'values checked')
if __name__=='__main__':certify(Path(sys.argv[1]),Path(sys.argv[2]))
