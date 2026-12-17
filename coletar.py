"""Extrai registros públicos do PPGBIOTEC. Nunca grava autoria ou dados pessoais."""
import collections as C, concurrent.futures as F, csv, json, re, subprocess, io, sys, os
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parent
BASE='https://apigw-proxy.capes.gov.br/observatorio/data/'
CODE='22003010028P7'
PID=205534
NAME='Biotecnologia em Saúde Humana e Animal'
ROUTES=['observatorio/producao','catalogo/producao','observatorio/projeto_pesquisa','observatorio/disciplina']
DAYS='segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo'.split()
SOURCE_BASE='https://dadosabertos.capes.gov.br/dataset/'
DOC='0be9cfba-56e8-4da1-b3cc-0a05412eba3d/resource/4b256d1c-9448-4598-bf1d-9d8d8df633de/download/br-capes-colsucup-docente-2024-2025-12-01.csv'
DISC='c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/8afca354-18d5-4b6c-9158-2695fb26ad86/download/br-capes-colsucup-discentes-2024-2025-12-01.csv'
def safe(s):
    if not isinstance(s,str): return ''
    if re.search(r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b|[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',s):return '[Campo suprimido para revisão de privacidade]'
    return s.strip()
def get(path,q):
    res=[]; ids=set(); pages=[]
    for page in range(60):
        url=BASE+path+'?'+urlencode({'query':q,'page':page,'size':500})
        data=json.loads(subprocess.check_output(['curl','-4','-fsS','--retry','2','--connect-timeout','15','--max-time','100',url]))['content']
        if not isinstance(data,list):raise ValueError('Resposta inválida')
        pages.append(len(data))
        for r in data:
            name=r.get('nomePrograma',r.get('nomPrograma'))
            if name!=NAME or not isinstance(r.get('id'),int) or r['id'] in ids:raise ValueError(f'Programa ou ID divergente: {path}')
            ids.add(r['id']);res.append(r)
        if len(data)<500:
            print(path,pages,flush=True);return res
    raise ValueError('Limite de paginação atingido')
def prod(r):
    return [r['id'],r['anoBase'],safe(r['siglaIes']),safe(r['nomeTipoProducao']),safe(r['nomeSubTipoProducao']),safe(r['nomeProducao'])]
def project(r):
    return [r['id'],safe(r['nomeProjeto']),safe(r['nomeAreaConcentracao']),safe(r['nomeLinhaPesquisa']),safe(r['nomeNaturezaProjeto']),safe(r['siglaIes'])]
def discipline(r):
    return [r['id'],safe(r['nomeDisciplina']),safe(r['nomeAreaConcentracao']),safe(r['graus']),safe(r['creditoDisciplina']),safe(r['tipoDisciplina']),safe(r['siglaIes'])]
def demographic(kind,resource):
    url=SOURCE_BASE+resource
    # Arquivo completo, leitura em fluxo. Somente os campos de contagem ficam em memória.
    p=subprocess.Popen(['curl','-4','-fsS','--connect-timeout','15','--max-time','240',url],stdout=subprocess.PIPE)
    rd=csv.DictReader(io.TextIOWrapper(p.stdout,encoding='latin1',newline=''),delimiter=';')
    selected=[]; total=0
    required={'CD_PROGRAMA_IES','ID_PESSOA','SG_ENTIDADE_ENSINO'}
    if not required.issubset(set(rd.fieldnames or [])):raise ValueError('Colunas ausentes')
    for r in rd:
        total+=1
        if r.get('CD_PROGRAMA_IES') != CODE:continue
        i=r['ID_PESSOA']
        if not i or i=='0': raise ValueError('Identificador ausente')
        if kind=='docentes':selected.append((i,r['SG_ENTIDADE_ENSINO'],safe(r['DS_CATEGORIA_DOCENTE'])))
        else:selected.append((i,r['SG_ENTIDADE_ENSINO'],safe(r['DS_GRAU_ACADEMICO_DISCENTE']),safe(r['NM_SITUACAO_DISCENTE'])))
    if p.wait()!=0 or total<100000 or not selected:raise ValueError(f'Arquivo {kind} incompleto, {total} linhas')
    distinct=set(selected)
    groups=C.defaultdict(set)
    for i,*fields in distinct:groups[tuple(fields)].add(i)
    result={'ano':2024,'linhas_nacionais':total,'linhas_programa':len(selected),'pessoas_distintas':len({r[0] for r in selected}),'grupos':[list(k)+[len(v)] for k,v in sorted(groups.items())],'por_ies':dict(sorted((i,len({r[0] for r in selected if r[1]==i})) for i in {r[1] for r in selected})),'fonte':url}
    if kind=='discentes':
        r=result.pop('grupos')
        result['por_nivel']={n:sum(x[3] for x in r if x[1]==n) for n in sorted({x[1] for x in r})}
        result['por_situacao']={n:sum(x[3] for x in r if x[2]==n) for n in sorted({x[2] for x in r})}
    print(kind,{k:v for k,v in result.items() if k not in ['fonte','grupos']},flush=True)
    return result
def write(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
def main():
    base=ROOT/'data'; old=json.loads((base/'dados.json').read_text()) if (base/'dados.json').exists() else None
    with F.ThreadPoolExecutor(4) as pool:
        fs={r:pool.submit(get,r,f'id-programa:({PID})') for r in ROUTES}
        d={}
        for r,f in fs.items():d[r]=f.result()
    a,b=d[ROUTES[0]],d[ROUTES[1]]
    if {r['id'] for r in a}&{r['id'] for r in b}:raise ValueError('Sobreposição de IDs, revisar')
    now=datetime.now(ZoneInfo('America/Maceio'))
    out={'coleta':DAYS[now.weekday()]+now.strftime(', %d/%m/%Y %H:%M'),'codigo':CODE,'idPrograma':PID,'producoes':sorted([prod(r) for r in a+b],key=lambda x:(-x[1],x[0])),'projetos':sorted([project(r) for r in d[ROUTES[2]]],key=lambda x:x[1]),'disciplinas':sorted([discipline(r) for r in d[ROUTES[3]]],key=lambda x:x[1])}
    if old:
        for key in ('producoes','projetos','disciplinas'):
            if not {r[0] for r in old[key]}<={r[0] for r in out[key]}:raise ValueError('Perda de IDs em '+key)
    assert len(out['producoes'])>=2856 and len(out['projetos'])>=197 and len(out['disciplinas'])>=231, 'Queda de volume desde a auditoria'
    write(base/'dados.json',out)
    (base/'dados.js').write_text('window.PPGDATA='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';',encoding='utf-8')
    print('Dados Sucupira gravados',flush=True)
def demo():
    base=ROOT/'data'; out={}
    with F.ThreadPoolExecutor(2) as p:
        jobs={k:p.submit(demographic,k,r) for k,r in [('docentes',DOC),('discentes',DISC)]}
        for k,f in jobs.items():
            try:out[k]=f.result()
            except Exception as e:out[k]={'erro':'Fonte incompleta ou inacessível; apuração pendente'};print(k,repr(e),flush=True)
    write(base/'academico.json',out)
    (base/'academico.js').write_text('window.PPGACAD='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';',encoding='utf-8')
if __name__=='__main__':
    if '--academico' in sys.argv:demo()
    else:main()
