"""Curadoria documental INPI para os IDs CAPES classificados como patente. Nenhum dado pessoal gravado."""
import csv, hashlib, json, re, subprocess, tempfile, unicodedata, os
from collections import defaultdict
from datetime import datetime,date
from pathlib import Path
from zoneinfo import ZoneInfo
from coletar import ROOT,CODE,DAYS

BASE='https://dadosabertos.inpi.gov.br/download/patentes/'
FILES={'titulos':'PATENTES_CONTEUDO.csv','bibliografia':'PATENTES_DADOS_BIBLIOGRAFICOS.csv','depositantes':'PATENTES_DEPOSITANTES.csv','despachos':'PATENTES_DESPACHOS.csv'}
ALIASES={'UECE':('universidade estadual do ceara','funece','uece'),
 'CESMAC':('centro universitario cesmac','fundacao educacional jayme de altavila','fejal','cesmac'),
 'UESPI':('universidade estadual do piaui','fuespi','uespi'),
 'UNINTA':('centro universitario inta','uninta')}
MIN_ROWS={'titulos':100000,'bibliografia':100000,'depositantes':100000,'despachos':100000}
csv.field_size_limit(30*1024*1024)
def norm(s):
    return ' '.join(re.findall(r'[^\W_]+',''.join(c for c in unicodedata.normalize('NFKD',str(s).casefold()) if not unicodedata.combining(c))))
def require(ok,msg):
    if not ok:raise ValueError(msg)
def field(cols,options,label):
    keys={norm(c).replace(' ','_'):c for c in cols}
    for k in options:
        if k in keys:return keys[k]
    raise ValueError('Campo '+label+' não encontrado; colunas: '+', '.join(keys))
def num(s):
    n=re.sub(r'\D','',str(s))
    return n[:12] if len(n) in (12,13) else ''
def scan(kind,callback):
    path=FILES[kind];url=BASE+path;h=hashlib.sha256()
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/path
        subprocess.run(['curl','-4','-fLsS','--retry','1','--connect-timeout','20','--max-time','480','-o',str(f),url],check=True,stderr=subprocess.DEVNULL)
        with f.open('rb') as r:
            head=r.read(65536)
            while head:
                h.update(head);head=r.read(4*1024*1024)
        with f.open('rb') as r:
            sample=r.read(65536)
            try:sample.decode('utf-8-sig');enc='utf-8-sig'
            except UnicodeDecodeError:enc='latin1'
        with f.open(encoding=enc,newline='') as r:
            line=r.readline();r.seek(0)
            delim=',' if line.count(',')>=line.count(';') else ';'
            reader=csv.DictReader(r,delimiter=delim)
            count=callback(reader)
        require(count>=MIN_ROWS[kind],kind+' incompleto: '+str(count))
        return {'fonte':url,'sha256':h.hexdigest(),'linhas':count,'bytes':f.stat().st_size}
def dateval(x):
    x=str(x).strip()
    for fmt in ('%Y-%m-%d','%d/%m/%Y'):
        try:return datetime.strptime(x,fmt).date().isoformat()
        except ValueError:pass
    return ''
def main():
    source=(ROOT/'data/dados.json').read_bytes();base=json.loads(source)
    rows=[r for r in base['producoes'] if r[4]=='PATENTE'];keys=defaultdict(list)
    for r in rows:keys[norm(r[5])].append(r[0])
    records={r[0]:{'id':r[0],'situacao':'pendente','candidatos':[]} for r in rows}
    matches=defaultdict(dict);meta={};deposit=defaultdict(set);events=defaultdict(set);bib={}
    def titles(rd):
        fields=rd.fieldnames or []
        number=field(fields,['numero_inpi','numero_pedido','numero_processo'],'número INPI')
        title=field(fields,['titulo','titulo_patente','titulo_invento','titulo_pedido','nome_titulo'],'título')
        count=0
        for row in rd:
            count+=1; t=norm(row[title])
            if t not in keys:continue
            n=num(row[number])
            if n:
                # Somente títulos de patentes já declarados pelo programa.
                for i in keys[t]:matches[i][n]={'numero':n,'titulo':row[title].strip()}
        return count
    def bibliografia(rd):
        fields=rd.fieldnames or []
        number=field(fields,['numero_inpi','numero_pedido','numero_processo'],'número INPI')
        dt=field(fields,['data_deposito','dt_deposito','data_do_deposito'],'data de depósito')
        count=0
        for row in rd:
            count+=1;n=num(row[number])
            if n in allnums:
                d=dateval(row[dt])
                if d: bib.setdefault(n,set()).add(d)
        return count
    def depositantes(rd):
        fields=rd.fieldnames or []
        number=field(fields,['numero_inpi','numero_pedido','numero_processo'],'número INPI')
        dep=field(fields,['nome_depositante','nome','nome_titular','depositante','nome_pessoa'],'depositante')
        count=0
        for row in rd:
            count+=1;n=num(row[number])
            if n not in allnums:continue
            s=norm(row[dep])
            for ies,aliases in ALIASES.items():
                if any(re.search(r'(?<!\w)'+re.escape(a)+r'(?!\w)',s) for a in aliases):deposit[n].add(ies)
        return count
    def despachos(rd):
        fields=rd.fieldnames or []
        number=field(fields,['numero_inpi','numero_pedido','numero_processo'],'número INPI')
        rev=field(fields,['numero_rpi','numero_revista','rpi','revista'],'número da RPI')
        dt=field(fields,['data_rpi','data_publicacao','data_revista','data'],'data de publicação')
        cod=field(fields,['codigo_despacho','codigo','despacho'],'código do despacho')
        count=0
        for row in rd:
            count+=1;n=num(row[number])
            if n not in allnums:continue
            d=dateval(row[dt]);r=str(row[rev]).strip();c=str(row[cod]).strip()
            if d and r.isdigit() and re.fullmatch(r'[0-9.]+',c):events[n].add((int(r),d,c))
        return count
    reason=None
    try:
        meta['titulos']=scan('titulos',titles)
        allnums={n for v in matches.values() for n in v}
        print('Títulos com candidatos',len(matches),'processos candidatos',len(allnums),flush=True)
        if allnums:
            meta['bibliografia']=scan('bibliografia',bibliografia)
            meta['depositantes']=scan('depositantes',depositantes)
            meta['despachos']=scan('despachos',despachos)
        for r in rows:
            i,y,ies=r[:3]
            cs=[]
            for n,m in sorted(matches[i].items()):
                dates=sorted(bib.get(n,set()))
                es=sorted(events.get(n,set()),key=lambda e:(e[1],e[0],e[2]),reverse=True)
                ok=len(dates)==1 and int(dates[0][:4])<=y and ies in deposit[n]
                cs.append({**m,'deposito':dates[0] if len(dates)==1 else None,'instituicoes_identificadas':sorted(deposit[n]),'coerencia_documental':ok,'despachos_total':len(es),'despachos_recentes':[list(e) for e in es[:5]]})
            ok=[c for c in cs if c['coerencia_documental']]
            records[i]={'id':i,'situacao':'correspondencia_documental' if len(ok)==1 else 'candidatos_para_revisao' if cs else 'titulo_nao_localizado','candidatos':cs}
            if len(ok)==1:records[i]['numero_correspondente']=ok[0]['numero']
    except Exception as ex:
        reason=str(ex) if isinstance(ex,ValueError) else 'Fonte incompleta ou inacessível ('+type(ex).__name__+')'
        print('CURADORIA PENDENTE:',reason,flush=True)
        # Não apresentar ausência nem candidato como confirmado em execução incompleta.
        records={r[0]:{'id':r[0],'situacao':'pendente','candidatos':[]} for r in rows}
    now=datetime.now(ZoneInfo('America/Maceio'))
    for r in rows:
        records[r[0]]['referencia']=[r[1],r[2],r[5]]
    out={'schema':1,'codigo':CODE,'coleta_base':base['coleta'],'data':DAYS[now.weekday()]+now.strftime(', %d/%m/%Y %H:%M'),'execucao':os.getenv('GITHUB_RUN_ID',''),'base_sha256':hashlib.sha256(source).hexdigest(),'status':'parcial' if reason else 'triagem_documental_concluida','motivo':reason,'fontes':meta,'registros':list(records.values())}
    out['totais']={s:sum(r['situacao']==s for r in records.values()) for s in ['correspondencia_documental','candidatos_para_revisao','titulo_nao_localizado','pendente']}
    (ROOT/'resultado-inpi.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
    old=ROOT/'data/inpi.json'
    if old.exists() and json.loads(old.read_text())['status']=='triagem_documental_concluida' and reason:return
    txt=json.dumps(out,ensure_ascii=False,separators=(',',':'))
    old.write_text(txt,encoding='utf-8')
    (ROOT/'data/inpi.js').write_text('window.PPGINPI='+txt+';',encoding='utf-8')
    print('RESULTADO',out['totais'],flush=True)
if __name__=='__main__':main()
