"""Série acadêmica validada por arquivo anual e total nacional oficial. Sem dados pessoais no resultado."""
import csv, hashlib, io, json, re, subprocess, tempfile, os
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict, Counter
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from coletar import ROOT,CODE,PID,DAYS

ACS=json.loads(r'''{"docentes":{"2021":"https://dadosabertos.capes.gov.br/dataset/0be9cfba-56e8-4da1-b3cc-0a05412eba3d/resource/cb95cea4-e4a8-4249-a58c-bc14d57f9889/download/br-capes-colsucup-docente-2021-2025-03-31.csv","2022":"https://dadosabertos.capes.gov.br/dataset/0be9cfba-56e8-4da1-b3cc-0a05412eba3d/resource/644b4e6a-f158-4bb7-9287-a5cd786989d7/download/br-capes-colsucup-docente-2022-2025-03-31.csv","2023":"https://dadosabertos.capes.gov.br/dataset/0be9cfba-56e8-4da1-b3cc-0a05412eba3d/resource/c4481fda-3e65-4dcc-9222-6b0c3d64daa7/download/br-capes-colsucup-docente-2023-2025-03-31.csv","2024":"https://dadosabertos.capes.gov.br/dataset/0be9cfba-56e8-4da1-b3cc-0a05412eba3d/resource/4b256d1c-9448-4598-bf1d-9d8d8df633de/download/br-capes-colsucup-docente-2024-2025-12-01.csv"},"discentes":{"2021":"https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/fda8010e-d5db-4f00-a159-7940b3197d50/download/br-capes-colsucup-discentes-2021-2025-03-31.csv","2022":"https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/a633b62f-bff1-479e-b546-9d961151bf59/download/br-capes-colsucup-discentes-2022-2025-03-31.csv","2023":"https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/9834def9-859e-4f6f-b41e-dd84829e585f/download/br-capes-colsucup-discentes-2023-2025-03-31.csv","2024":"https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/8afca354-18d5-4b6c-9158-2695fb26ad86/download/br-capes-colsucup-discentes-2024-2025-12-01.csv"}}''')
NET=json.loads(r'''{"2013":"https://dadosabertos.capes.gov.br/dataset/122620f6-47dc-4363-9d63-130c8a386af6/resource/62f82787-3f45-4b9e-8457-3366f60c264b/download/br-capes-colsucup-prog-2013a2016-2020-06-12_2013.csv","2014":"https://dadosabertos.capes.gov.br/dataset/122620f6-47dc-4363-9d63-130c8a386af6/resource/338666fe-c9ad-4c3b-9c44-d347c8426920/download/br-capes-colsucup-prog-2013a2016-2020-06-12_2014.csv","2015":"https://dadosabertos.capes.gov.br/dataset/122620f6-47dc-4363-9d63-130c8a386af6/resource/4f9372b5-72f6-48e0-9e7c-64bd30563955/download/br-capes-colsucup-prog-2013a2016-2020-06-12_2015.csv","2016":"https://dadosabertos.capes.gov.br/dataset/122620f6-47dc-4363-9d63-130c8a386af6/resource/4af2ed1b-5822-4d2d-acdd-c460d70a06b9/download/br-capes-colsucup-prog-2013a2016-2020-06-12_2016.csv","2017":"https://dadosabertos.capes.gov.br/dataset/903b4215-ea91-4927-8975-d1484891374f/resource/9835dd45-d4e7-4b1f-b550-eb9b049bacac/download/br-capes-colsucup-prog-2017-2021-11-10.csv","2018":"https://dadosabertos.capes.gov.br/dataset/903b4215-ea91-4927-8975-d1484891374f/resource/f21e8124-d246-4ba3-abfb-cb74fc23ccb5/download/br-capes-colsucup-prog-2018-2021-11-10.csv","2019":"https://dadosabertos.capes.gov.br/dataset/903b4215-ea91-4927-8975-d1484891374f/resource/62f615b8-66d1-4f9b-9014-6ec27687e2d1/download/br-capes-colsucup-prog-2019-2021-11-10.csv","2020":"https://dadosabertos.capes.gov.br/dataset/903b4215-ea91-4927-8975-d1484891374f/resource/ee284b2d-0c33-459d-856b-0a2c055d327c/download/br-capes-colsucup-prog-2020-2021-11-10.csv"}''')
TOTAL={'docentes':{2021:109904,2022:109533,2023:111541,2024:111699},'discentes':{2021:419905,2022:424354,2023:428598,2024:432888}}
META={'docentes':'https://dadosabertos.capes.gov.br/dataset/0be9cfba-56e8-4da1-b3cc-0a05412eba3d/resource/ab445355-4a47-49be-995f-52c377f48225/download/metadados_docentes_pos_graduacao_2021_2024.pdf','discentes':'https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/70633e5c-5294-4cd4-abea-79341c63e406/download/metadados_discentes_pos_graduacao_2021_2024.pdf'}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read_file(url,fn):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'primary.csv'
        subprocess.run(['curl','-4','-fLsS','--retry','1','--connect-timeout','20','--max-time','350','-o',str(p),url],check=True,stderr=subprocess.DEVNULL)
        digest=hashlib.sha256()
        with p.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''):digest.update(chunk)
        # Metadados CAPES: os arquivos antigos podem estar em ISO-8859-1.
        enc='utf-8-sig'
        try:
            with p.open(encoding=enc) as f:
                while f.read(1024*1024):pass
        except UnicodeDecodeError:enc='latin1'
        with p.open(encoding=enc,newline='') as f:
            dialect=csv.Sniffer().sniff(f.readline(),delimiters=';,');f.seek(0)
            return fn(csv.DictReader(f,dialect=dialect)),digest.hexdigest()
def aggregate(kind,y,url,baseline):
    def scan(rd):
        fields={'AN_BASE','CD_PROGRAMA_IES','ID_PESSOA','SG_ENTIDADE_ENSINO'}
        fields|={'DS_CATEGORIA_DOCENTE'} if kind=='docentes' else {'DS_GRAU_ACADEMICO_DISCENTE','NM_SITUACAO_DISCENTE'}
        require(fields<=set(rd.fieldnames or []),'Esquema acadêmico divergente')
        num=0; selected=[]
        for row in rd:
            num+=1
            require(row['AN_BASE'].strip()==str(y),'Ano nacional divergente')
            if row['CD_PROGRAMA_IES'].strip()!=CODE:continue
            i=row['ID_PESSOA'].strip();ies=row['SG_ENTIDADE_ENSINO'].strip()
            require(i and i!='0' and bool(re.fullmatch(r'[\wÀ-ÿ. /()-]{1,100}',ies)),'Identificador ou instituição inválida')
            fields2=[row['DS_CATEGORIA_DOCENTE'].strip()] if kind=='docentes' else [row['DS_GRAU_ACADEMICO_DISCENTE'].strip(),row['NM_SITUACAO_DISCENTE'].strip()]
            require(all(re.fullmatch(r'[\wÀ-ÿ. /()-]{1,100}',x) for x in fields2),'Categoria inesperada')
            selected.append((i,ies,*fields2))
        require(num==TOTAL[kind][y],'Volume nacional difere dos metadados: '+str(num))
        require(selected,'Programa não localizado no arquivo')
        ids=set(x[0] for x in selected)
        groups=defaultdict(set)
        for x in selected:groups[x[1]].add(x[0])
        out={'ano':y,'linhas_nacionais':num,'linhas_programa':len(selected),'pessoas_distintas':len(ids),'por_ies':{k:len(v) for k,v in sorted(groups.items())}}
        if kind=='docentes':
            cat=defaultdict(set)
            for i,ies,c in selected:cat[c].add(i)
            out['por_categoria']={k:len(v) for k,v in sorted(cat.items())}
        else:
            unique=set(selected)
            out['por_nivel']=dict(sorted(Counter(x[2] for x in unique).items()))
            out['por_situacao']=dict(sorted(Counter(x[3] for x in unique).items()))
        if y==2024:
            for k in ('linhas_nacionais','linhas_programa','pessoas_distintas','por_ies'):require(out[k]==baseline[k],'Divergência em 2024: '+k)
        return out
    out,sha=read_file(url,scan);out.update(status='validada',fonte=url,sha256=sha,metadados=META[kind])
    return out
def network(y,url):
    def scan(rd):
        fields={'AN_BASE','CD_PROGRAMA_IES','SG_ENTIDADE_ENSINO','SG_ENTIDADE_ENSINO_REDE'}
        require(fields<=set(rd.fieldnames or []),'Colunas de rede ausentes')
        n=0;found=set()
        for r in rd:
            n+=1
            require(r['AN_BASE'].strip()==str(y),'Ano divergente do arquivo anual')
            if r['CD_PROGRAMA_IES'].strip()!=CODE:continue
            principal=r['SG_ENTIDADE_ENSINO'].strip()
            require(principal=='UECE','Instituição principal divergente')
            names=tuple(sorted({s.strip() for s in re.split(r'[;,|]',r['SG_ENTIDADE_ENSINO_REDE'] or '') if s.strip() and s.strip() not in (principal,'NA','N/A','NULO','NULL','-')}))
            require(all(re.fullmatch(r'[\wÀ-ÿ. /()-]{1,100}',s) for s in names),'Campo de rede não normalizado')
            found.add((principal,names))
        require(n>1000,'Volume nacional insuficiente')
        require(len(found)<=1,'Composições múltiplas no mesmo ano-base')
        if not found:return {'ano':y,'status':'sem_registro','linhas_nacionais':n,'motivo':'Código não localizado no arquivo nacional integral'}
        sede,names=next(iter(found));return {'ano':y,'status':'confirmada','linhas_nacionais':n,'principal':sede,'associadas':list(names)}
    out,sha=read_file(url,scan);out.update(fonte=url,sha256=sha);return out
def task(kind,y,url,baseline):
    try:return aggregate(kind,y,url,baseline) if kind!='rede' else network(y,url)
    except Exception as exc:return {'ano':y,'status':'pendente','fonte':url,'motivo':str(exc) if isinstance(exc,ValueError) else 'A fonte não retornou arquivo completo ('+type(exc).__name__+')'}
def write_pair(path,data,var):
    txt=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    (ROOT/'data'/f'{path}.json').write_text(txt,encoding='utf-8')
    (ROOT/'data'/f'{path}.js').write_text('window.'+var+'='+txt+';',encoding='utf-8')
def main():
    base=json.loads((ROOT/'data/academico.json').read_text());now=datetime.now(ZoneInfo('America/Maceio'))
    date=DAYS[now.weekday()]+now.strftime(', %d/%m/%Y %H:%M')
    a={'schema':1,'codigo':CODE,'data':date,'execucao':os.getenv('GITHUB_RUN_ID',''),'docentes':[],'discentes':[]}
    n={'schema':1,'codigo':CODE,'data':date,'execucao':os.getenv('GITHUB_RUN_ID',''),'anos':[]}
    tasks=[(k,int(y),u,base[k]) for k,years in ACS.items() for y,u in years.items()]+[('rede',int(y),u,None) for y,u in NET.items()]
    with ThreadPoolExecutor(max_workers=4) as p:
        for (kind,y,_,_),out in zip(tasks,p.map(lambda t:task(*t),tasks)):
            print(kind,y,out['status'],out.get('pessoas_distintas'),out.get('linhas_nacionais'),flush=True)
            (n['anos'] if kind=='rede' else a[kind]).append(out)
    a['status']='validada' if all(x['status']=='validada' for k in ('docentes','discentes') for x in a[k]) else 'parcial'
    n['status']='validada' if all(x['status']!='pendente' for x in n['anos']) else 'parcial'
    # Preserve evidências anteriores se nova execução não tiver as mesmas validações.
    for name,data,var in [('serie_academica',a,'PPGSERIE'),('rede_historica',n,'PPGREDE')]:
        (ROOT/(name+'-resultado.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2))
        old=ROOT/'data'/f'{name}.json'
        if old.exists():
            prev=json.loads(old.read_text())
            if prev['status']=='validada' and data['status']!='validada':continue
        write_pair(name,data,var)
if __name__=='__main__':main()
