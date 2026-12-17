"""Validação de evidências derivadas: estrutura, coerência e proibição de falsa confirmação."""
import json,re
from pathlib import Path
from collections import Counter
from serie_academica import TOTAL
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
CODE='22003010028P7'
def check(ok,msg):
    if not ok:raise ValueError(msg)
def pair(name,var):
    q=DATA/(name+'.json');s=DATA/(name+'.js')
    if not q.exists():return None
    check(s.exists(),'Espelho ausente '+name)
    d=json.loads(q.read_text());check(json.loads(s.read_text().strip().removeprefix('window.'+var+'=').removesuffix(';'))==d,'Espelho divergente '+name)
    return d
def hashok(x):return bool(re.fullmatch(r'[0-9a-f]{64}',str(x)))
def countok(x):return type(x) is int and x>=0
def validate():
    d=json.loads((DATA/'dados.json').read_text());a=json.loads((DATA/'academico.json').read_text());prod={r[0]:r for r in d['producoes']}
    ser=pair('serie_academica','PPGSERIE')
    if ser:
        check(ser['codigo']==CODE,'Série de outro programa')
        for k in ('docentes','discentes'):
            rows=ser[k];check([r['ano'] for r in rows]==list(range(2021,2025)),'Anos acadêmicos incorretos')
            for r in rows:
                check(r['status'] in ('validada','pendente'),'Estado acadêmico inválido')
                if r['status']=='pendente':
                    check('pessoas_distintas' not in r and r.get('motivo'),'Pendência com contagem indevida');continue
                check(r['linhas_nacionais']==TOTAL[k][r['ano']] and hashok(r['sha256']),'Fonte acadêmica incompleta')
                check(0<r['pessoas_distintas']<=r['linhas_programa']<=r['linhas_nacionais'],'Totais acadêmicos inválidos')
                check(all(countok(v) and v<=r['pessoas_distintas'] for v in r['por_ies'].values()) and r['pessoas_distintas']<=sum(r['por_ies'].values()),'Distribuição acadêmica inválida')
                if r['ano']==2024:
                    for field in ('linhas_nacionais','linhas_programa','pessoas_distintas','por_ies'):check(r[field]==a[k][field],'Recorte 2024 divergente')
        check((ser['status']=='validada')==all(r['status']=='validada' for k in ('docentes','discentes') for r in ser[k]),'Estado da série incoerente')
    net=pair('rede_historica','PPGREDE')
    if net:
        check(net['codigo']==CODE and [r['ano'] for r in net['anos']]==list(range(2013,2021)),'Série de rede inválida')
        for r in net['anos']:
            check(r['status'] in ('confirmada','sem_registro','pendente'),'Estado de rede inválido')
            if r['status']!='pendente':check(hashok(r['sha256']) and r['linhas_nacionais']>1000,'Fonte de rede incompleta')
            if r['status']=='confirmada':check(r['principal']=='UECE' and len(set(r['associadas']))==len(r['associadas']),'Composição de rede incoerente')
    ip=pair('inpi','PPGINPI')
    if ip:
        check(ip['codigo']==CODE and hashok(ip['base_sha256']),'Base INPI divergente')
        ids=[x['id'] for x in ip['registros']];check(len(set(ids))==len(ids) and set(ids)<=set(prod),'IDs INPI inválidos')
        if ip['coleta_base']==d['coleta']:check(set(ids)=={i for i,r in prod.items() if r[4]=='PATENTE'},'Cobertura de patentes divergente')
        ct=Counter()
        for r in ip['registros']:
            ct[r['situacao']]+=1
            if ip['coleta_base']==d['coleta']:check(r['referencia']==[prod[r['id']][1],prod[r['id']][2],prod[r['id']][5]],'Referência CAPES divergente')
            ok=[]
            for c in r['candidatos']:
                check(bool(re.fullmatch(r'\d{12}',c['numero'])),'Número INPI inválido')
                if c['coerencia_documental']:
                    check(c['deposito'] and int(c['deposito'][:4])<=r['referencia'][0] and r['referencia'][1] in c['instituicoes_identificadas'],'Critérios INPI não atendidos');ok.append(c['numero'])
                check(all(len(e)==3 and type(e[0]) is int and re.fullmatch(r'[0-9.]+',e[2]) for e in c['despachos_recentes']),'Despacho inválido')
            if r['situacao']=='correspondencia_documental':check(len(ok)==1 and r['numero_correspondente']==ok[0],'Correspondência documental indevida')
            elif r['situacao']=='titulo_nao_localizado':check(not r['candidatos'] and ip['status']=='triagem_documental_concluida','Ausência não comprovada')
            elif r['situacao']=='pendente':check(not r['candidatos'],'Pendência com candidato não validado')
            else:check(r['situacao']=='candidatos_para_revisao' and r['candidatos'],'Estado INPI inválido')
        check(all(ct[k]==v for k,v in ip['totais'].items()) and sum(ip['totais'].values())==len(ids),'Totais INPI divergentes')
    im=pair('impacto','PPGIMPACTO')
    if im:
        check(im['codigo']==CODE and hashok(im['base_sha256']),'Programa bibliométrico divergente')
        regs=im['registros'];check(len(regs)==im['amostra'] and len({r['id'] for r in regs})==len(regs)<=20 and set(r['id'] for r in regs)<=set(prod),'Amostra inválida')
        for r in regs:
            if im['coleta_base']==d['coleta']:check(r['titulo_capes']==prod[r['id']][5] and r['ano_base']==prod[r['id']][1],'Referência bibliométrica divergente')
            if 'doi' in r:check(bool(re.fullmatch(r'10\.\d{4,9}/[^\s<>]+',r['doi'])),'DOI inválido')
            if r['status']=='doi_dupla_fonte':check('doi' in r and re.fullmatch(r'https://openalex.org/W\d+',r['openalex']) and abs(r['ano_publicacao_crossref']-r['ano_base'])<=2,'Correspondência bibliométrica inválida')
        check(dict(Counter(r['status'] for r in regs))==im['totais'],'Totais bibliométricos divergentes')
    co=pair('coletas','PPGCOLETAS')
    if co:
        check(all(r['status']=='validada' for r in co),'Histórico com coleta não validada')
        if co[-1]['coleta_nova']==d['coleta']:check(all(co[-1]['contagens'][k]==len(d[k]) for k in ['producoes','projetos','disciplinas']),'Coleta divergente')
    fin=pair('final','PPGFINAL')
    if fin:check(fin['status']=='validada' and fin['etapas']==11,'Auditoria final inválida')
    print('Evidências adicionais conferidas: série acadêmica, rede, INPI, piloto, coletas e auditoria final conforme disponibilidade.')
if __name__=='__main__':validate()
