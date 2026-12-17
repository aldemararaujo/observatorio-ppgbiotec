"""Auditoria reproduzível por ID do PPGBiotec. Não altera o acervo nem publica dados pessoais."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode, urlparse
from zoneinfo import ZoneInfo
import csv, hashlib, io, json, os, re, subprocess, unicodedata
from coletar import ROOT, BASE, CODE, PID, NAME, DAYS, prod, project

DATA=ROOT/'data'
INT='observatorio/producao'
CAT='catalogo/producao'
PRJ='observatorio/projeto_pesquisa'
ROUTES=(INT,CAT,PRJ)
Q=f'id-programa:({PID})'
CKAN='https://dadosabertos.capes.gov.br/api/3/action/package_show?'
YEARS=range(2013,datetime.now(ZoneInfo('America/Maceio')).year+1)
OUT=DATA/'validacao.json'

def require(ok, message):
    if not ok: raise ValueError(message)

def curl(url, limit=75):
    return subprocess.check_output(['curl','-4','-fLsS','--retry','1','--connect-timeout','12','--max-time',str(limit),url],stderr=subprocess.DEVNULL)

def fetch(task):
    route,query=task
    result={}
    for page in range(100):
        url=BASE+route+'?'+urlencode({'query':query,'page':page,'size':500})
        payload=json.loads(curl(url))
        batch=payload.get('content')
        require(isinstance(batch,list) and len(batch)<=500,'Resposta/paginação inválida')
        for row in batch:
            name=row.get('nomePrograma',row.get('nomPrograma'))
            i=row.get('id')
            require(name==NAME and type(i) is int and i>0 and i not in result,'Programa ou ID divergente em '+route)
            if row.get('idPrograma') is not None: require(str(row['idPrograma'])==str(PID),'ID de programa divergente')
            if row.get('codigoPrograma') is not None: require(str(row['codigoPrograma'])==CODE,'Código CAPES divergente')
            result[i]=project(row) if route==PRJ else prod(row)
        if len(batch)<500: return result
    raise ValueError('Limite de paginação atingido: '+route)

def parallel(tasks, label):
    tasks=list(tasks); out={}
    with ThreadPoolExecutor(max_workers=5) as pool:
        for idx,(task,result) in enumerate(zip(tasks,pool.map(fetch,tasks)),1):
            out[task]=result
            if idx==len(tasks) or idx%25==0: print(label,idx,'/',len(tasks),flush=True)
    return out

def titlekey(x):
    plain=''.join(c for c in unicodedata.normalize('NFKD',x.casefold()) if not unicodedata.combining(c))
    return ' '.join(re.findall(r'[^\W_]+',plain,re.UNICODE))

def duplicate_groups(rows, strict=False):
    groups=defaultdict(list)
    for r in rows:
        t=titlekey(r[5])
        if not t or r[5].startswith('[Campo suprimido'):continue
        k=(*r[1:5],t) if strict else t
        groups[k].append(r[0])
    g=sorted([sorted(v) for v in groups.values() if len(v)>1])
    return {'grupos':len(g),'registros':sum(map(len,g)),'ids':g}

def annual(y):return Q+f';ano-base:({y})'
def linked(i):return Q+f';id-projeto-pesquisa:({i})'

def ids_by_route(d):
    return {
      INT:{r[0]:r for r in d['producoes'] if r[3]!='TRABALHO DE CONCLUSÃO'},
      CAT:{r[0]:r for r in d['producoes'] if r[3]=='TRABALHO DE CONCLUSÃO'},
      PRJ:{r[0]:r for r in d['projetos']}
    }

def network_history():
    """CSV oficial completo, somente código do programa, siglas e ano. Falha não vira ausência."""
    datasets={
      '122620f6-47dc-4363-9d63-130c8a386af6':range(2013,2017),
      '903b4215-ea91-4927-8975-d1484891374f':range(2017,2021)
    }
    result=[]
    for package,years in datasets.items():
        try:
            doc=json.loads(curl(CKAN+urlencode({'id':package})))
            require(doc.get('success') is True,'Catálogo CKAN indisponível')
            resources=doc['result']['resources']
        except Exception:
            result.extend({'ano':y,'status':'pendente','motivo':'catálogo de recursos indisponível'} for y in years);continue
        for y in years:
            try:
                options=[]
                for r in resources:
                    url=r.get('url','')
                    if str(r.get('format','')).upper()!='CSV' or not url:continue
                    desc=str(r.get('name',''))+' '+str(r.get('description',''))+' '+url
                    if re.search(r'PROG[-_](?:2013A2016[-_].*?[_-])?'+str(y)+r'(?:\D|$)',desc,re.I) or re.search(r'(?:ano(?:\s+base)?\s*[-:]?\s*|[_-])'+str(y)+r'(?:\.csv|\s*$)',desc,re.I):
                        options.append(url)
                options=sorted(set(options))
                require(len(options)==1,'CSV anual não identificado univocamente')
                url=options[0]
                require(urlparse(url).scheme=='https' and urlparse(url).hostname=='dadosabertos.capes.gov.br','URL de recurso não reconhecida')
                raw=curl(url,120)
                try: data=raw.decode('utf-8-sig')
                except UnicodeDecodeError: data=raw.decode('latin1')
                dialect=csv.Sniffer().sniff(data.splitlines()[0],delimiters=';,')
                rd=csv.DictReader(io.StringIO(data),dialect=dialect)
                cols={'AN_BASE','CD_PROGRAMA_IES','SG_ENTIDADE_ENSINO','SG_ENTIDADE_ENSINO_REDE'}
                require(cols<=set(rd.fieldnames or []),'Colunas de rede ausentes')
                total=0; found=set()
                for row in rd:
                    total+=1
                    if row.get('CD_PROGRAMA_IES','').strip()!=CODE:continue
                    require(row['AN_BASE'].strip()==str(y),'Ano divergente no CSV')
                    sede=row['SG_ENTIDADE_ENSINO'].strip()
                    names=tuple(sorted({s.strip() for s in re.split(r'[;|,]',row['SG_ENTIDADE_ENSINO_REDE'] or '') if s.strip()}))
                    require(sede=='UECE','IES principal divergente')
                    require(all(re.fullmatch(r'[\wÀ-ÿ. /()-]{1,100}',s) for s in names),'Sigla de rede inesperada')
                    found.add((sede,names))
                require(total>1000,'CSV completo não confirmado')
                require(len(found)<=1,'Composição divergente no mesmo ano')
                entry={'ano':y,'fonte':url,'linhas_nacionais':total,'sha256':hashlib.sha256(raw).hexdigest()}
                if found:
                    sede,assoc=next(iter(found));entry.update(status='confirmada',principal=sede,associadas=list(assoc))
                else:entry.update(status='sem_registro',motivo='Código não localizado no CSV anual integral')
                result.append(entry)
            except Exception as exc:
                result.append({'ano':y,'status':'pendente','motivo':str(exc) if isinstance(exc,ValueError) else 'consulta do CSV não concluída'})
            print('Rede histórica',y,result[-1]['status'],flush=True)
    return sorted(result,key=lambda x:x['ano'])

def audit():
    raw=(DATA/'dados.json').read_bytes();d=json.loads(raw)
    require(d['codigo']==CODE and d['idPrograma']==PID,'Base de outro programa')
    expected=ids_by_route(d)
    require(len(expected[INT])+len(expected[CAT])==len(d['producoes']) and not set(expected[INT])&set(expected[CAT]),'IDs de produções duplicados')
    require(len(expected[PRJ])==len(d['projetos']),'IDs de projetos duplicados')
    now=datetime.now(ZoneInfo('America/Maceio'))
    out={'schema':1,'programa':CODE,'idPrograma':PID,'data':DAYS[now.weekday()]+now.strftime(', %d/%m/%Y %H:%M'),
      'coleta_base':d['coleta'],'base_sha256':hashlib.sha256(raw).hexdigest(),'execucao':os.getenv('GITHUB_RUN_ID',''),
      'fontes':list(ROUTES),'status':'em_validacao','series':[],'projetos':[],'rede_historica':[],
      'titulos_repetidos':duplicate_groups(d['producoes']),'coincidencias_estritas':duplicate_groups(d['producoes'],True)}
    try:
        general=parallel([(r,Q) for r in ROUTES],'Coleta geral')
        diffs=[]
        for route in ROUTES:
            got=general[route,Q]
            old=expected[route]
            diff={'rota':route,'novos':sorted(got.keys()-old.keys()),'ausentes':sorted(old.keys()-got.keys()),'alterados':sorted(i for i in got.keys()&old.keys() if got[i]!=old[i])}
            if any(diff[k] for k in ('novos','ausentes','alterados')):diffs.append(diff)
        out['divergencias_gerais']=diffs
        require(not diffs,'Coleta geral diverge da fotografia publicada; revisão antes de vincular')
        yearly=parallel([(route,annual(y)) for y in YEARS for route in ROUTES],'Auditoria anual')
        project_years=defaultdict(set);project_metadata_diffs=[]
        for y in YEARS:
            counts={'ano':y}
            for route,label in [(INT,'intelectual'),(CAT,'conclusoes')]:
                got=yearly[route,annual(y)]
                snapshot={i:r for i,r in expected[route].items() if r[1]==y}
                require(got==snapshot,'Divergência anual de produção: '+str(y)+' '+route)
                counts[label]=len(got)
            got=yearly[PRJ,annual(y)]
            require(set(got)<=set(expected[PRJ]),'Projeto anual fora da fotografia: '+str(y))
            for i,r in got.items():
                project_years[i].add(y)
                if r!=expected[PRJ][i]:project_metadata_diffs.append([i,y])
            counts['projetos']=len(got);out['series'].append(counts)
        require(set(project_years)==set(expected[PRJ]),'Há projeto(s) sem ano confirmado pela API')
        require(len({tuple(sorted(yearly[PRJ,annual(y)])) for y in YEARS})>1,'Filtro de ano de projetos sem discriminação')
        out['variacoes_metadados_projeto']=project_metadata_diffs
        # Projeto de outro programa do catálogo auditado do UnciData, não pertence ao PPGBiotec.
        foreign=832377
        require(foreign not in expected[PRJ], 'Controle negativo coincide com projeto do programa')
        neg=parallel([(r,linked(foreign)) for r in (INT,CAT)],'Controle negativo de vínculo')
        require(not any(neg.values()),'Filtro de projeto não respeitou controle negativo')
        out['controle_negativo']={'id_projeto':foreign,'resultado':'zero em ambas as rotas'}
        queries=parallel([(r,linked(i)) for i in sorted(expected[PRJ]) for r in (INT,CAT)],'Vínculos por ID')
        linked_ids=set();year_mismatch=[];relationships=0
        for i in sorted(expected[PRJ]):
            intellectual=queries[INT,linked(i)]
            conclusions=queries[CAT,linked(i)]
            for route,rs in [(INT,intellectual),(CAT,conclusions)]:
                for id_,row in rs.items():
                    require(id_ in expected[route] and row==expected[route][id_],'Vínculo retorna registro fora da fotografia: '+str(id_))
                    if row[1] not in project_years[i]:year_mismatch.append([i,id_,row[1]])
            combined=set(intellectual)|set(conclusions);linked_ids.update(combined);relationships+=len(combined)
            out['projetos'].append({'id':i,'anos':sorted(project_years[i]),'intelectual':sorted(intellectual),'conclusoes':sorted(conclusions)})
        out['vinculos_fora_ano_declarado']=year_mismatch
        all_ids=set(expected[INT])|set(expected[CAT])
        out['resumo']={'producoes':len(all_ids),'projetos':len(expected[PRJ]),'vinculos':relationships,'producoes_com_vinculo':len(linked_ids),
         'producoes_sem_vinculo_retornado':len(all_ids-linked_ids),'projetos_com_producao':sum(bool(p['intelectual'] or p['conclusoes']) for p in out['projetos']),
         'projetos_sem_producao_retornada':sum(not p['intelectual'] and not p['conclusoes'] for p in out['projetos']),
         'intelectual_com_vinculo':len(linked_ids&set(expected[INT])),'conclusoes_com_vinculo':len(linked_ids&set(expected[CAT])),
         'consultas_anuais':len(YEARS)*len(ROUTES),'consultas_vinculos':2*len(expected[PRJ])}
        out['status']='validada'
        print('RESULTADO',json.dumps(out['resumo'],ensure_ascii=False),flush=True)
    except Exception as exc:
        out['status']='pendente';out['motivo']=str(exc) if isinstance(exc,ValueError) else 'Consulta oficial interrompida: '+type(exc).__name__
        print('AUDITORIA NÃO VALIDADA:',out['motivo'],flush=True)
    if os.getenv('PPG_SKIP_NETWORK_HISTORY')=='1':
        historic=DATA/'rede_historica.json'
        previous=DATA/'validacao.json'
        if historic.exists():out['rede_historica']=json.loads(historic.read_text())['anos']
        elif previous.exists():out['rede_historica']=json.loads(previous.read_text())['rede_historica']
        else:out['rede_historica']=[{'ano':y,'status':'pendente','motivo':'Consulta suplementar não executada nesta coleta'} for y in range(2013,2021)]
    else:out['rede_historica']=network_history()
    return out,d

def validar_auditoria(a,d,raw):
    expected=ids_by_route(d)
    require(a['base_sha256']==hashlib.sha256(raw).hexdigest(),'Auditoria de fotografia diferente')
    require(a['programa']==CODE and a['idPrograma']==PID and a['status']=='validada','Auditoria não concluída')
    ps=a['projetos'];require(len(ps)==len(expected[PRJ]) and {p['id'] for p in ps}==set(expected[PRJ]),'Projetos auditados divergentes')
    years=Counter();linked_ids=set();pairs=0
    for p in ps:
        require(p['anos'] and len(p['anos'])==len(set(p['anos'])),'Anos do projeto inválidos')
        years.update(p['anos'])
        for k,route in [('intelectual',INT),('conclusoes',CAT)]:
            require(len(set(p[k]))==len(p[k]) and set(p[k])<=set(expected[route]),'Vínculo inválido')
            linked_ids.update(p[k]);pairs+=len(p[k])
    for row in a['series']:
        y=row['ano']
        require(row['projetos']==years[y],'Série de projetos divergente')
        for route,k in [(INT,'intelectual'),(CAT,'conclusoes')]:
            require(row[k]==sum(r[1]==y for r in expected[route].values()),'Série de produção divergente')
    require({r['ano'] for r in a['series']}>=set(r[1] for r in d['producoes']),'Ano de produção não validado')
    require(a['resumo']['vinculos']==pairs and a['resumo']['producoes_com_vinculo']==len(linked_ids),'Totais de vínculo divergentes')
    require(a['resumo']['producoes_sem_vinculo_retornado']==len(d['producoes'])-len(linked_ids),'Totais de ausência divergentes')
    return True

def main():
    a,d=audit()
    # A fotografia científica não é reescrita; evidências de falha ficam apenas no artefato.
    temp=ROOT/'resultado-auditoria.json'
    temp.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if a['status']!='validada': raise SystemExit(2)
    validar_auditoria(a,d,(DATA/'dados.json').read_bytes())
    OUT.write_text(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    (DATA/'validacao.js').write_text('window.PPGAUDIT='+json.dumps(a,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')

if __name__=='__main__':main()
