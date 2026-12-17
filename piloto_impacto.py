"""Piloto bibliométrico determinístico, sem dados de autoria individual, sem credenciais."""
import hashlib, json, os, re, subprocess, time, unicodedata
from collections import Counter
from datetime import datetime
from urllib.parse import urlencode,quote
from zoneinfo import ZoneInfo
from coletar import ROOT,CODE,DAYS
def norm(s):
    return ' '.join(re.findall(r'[^\W_]+',''.join(c for c in unicodedata.normalize('NFKD',str(s).casefold()) if not unicodedata.combining(c))))
def get(url):
    try:
        p=subprocess.run(['curl','-4','-fLsS','--connect-timeout','10','--max-time','22','-H','User-Agent: PPGBiotecObservatorio/0.3 (public academic metadata pilot)',url],capture_output=True,check=True)
        return json.loads(p.stdout)
    except Exception:return None
def yr(item):
    for k in ('published','published-print','published-online','issued'):
        try:return int(item[k]['date-parts'][0][0])
        except (KeyError,IndexError,ValueError,TypeError):pass
    return None
def main():
    raw=(ROOT/'data/dados.json').read_bytes();d=json.loads(raw)
    pool=[r for r in d['producoes'] if r[4]=='ARTIGO EM PERIÓDICO' and len(norm(r[5]))>25 and not r[5].startswith('[Campo suprimido')]
    sample=[];seen=set()
    for y in range(2021,2025):
        for row in sorted((r for r in pool if r[1]==y),key=lambda r:hashlib.sha256(str(r[0]).encode()).hexdigest()):
            t=norm(row[5])
            if t in seen:continue
            seen.add(t);sample.append(row)
            if sum(r[1]==y for r in sample)>=5:break
    results=[]
    for r in sample:
        i,y,ies,_,_,title=r
        a={'id':i,'ano_base':y,'ies':ies,'titulo_capes':title,'status':'pendente'}
        url='https://api.crossref.org/works?'+urlencode({'query.bibliographic':title,'rows':5,'select':'DOI,title,published,published-print,published-online,issued,type,is-referenced-by-count'})
        cr=get(url);time.sleep(1.1)
        if cr is None:a['status']='crossref_indisponivel'
        else:
            candidates={}
            for w in cr.get('message',{}).get('items',[]):
                doi=w.get('DOI','').lower();titles=w.get('title',[]);year=yr(w)
                if re.fullmatch(r'10\.\d{4,9}/[^\s<>]+',doi) and any(norm(t)==norm(title) for t in titles) and year is not None and abs(year-y)<=2:
                    candidates[doi]=(w,year)
            if not candidates:a['status']='sem_correspondencia_estrita'
            elif len(candidates)>1:a['status']='doi_ambiguo'
            else:
                doi,(w,year)=next(iter(candidates.items()))
                a.update(doi=doi,ano_publicacao_crossref=year,crossref='https://doi.org/'+doi,status='doi_candidato_crossref')
                oa=get('https://api.openalex.org/works/https://doi.org/'+quote(doi,safe='/')+'?select=id,doi,title,publication_year,cited_by_count,open_access')
                time.sleep(1.1)
                if oa is not None and isinstance(oa.get('doi'),str) and oa['doi'].lower().removeprefix('https://doi.org/')==doi and norm(oa.get('title',''))==norm(title) and oa.get('publication_year')==year and re.fullmatch(r'https://openalex.org/W\d+',oa.get('id','')):
                    a.update(status='doi_dupla_fonte',openalex=oa['id'],citacoes_openalex=oa.get('cited_by_count') if type(oa.get('cited_by_count')) is int and oa['cited_by_count']>=0 else None,acesso_aberto_openalex=oa.get('open_access',{}).get('is_oa') if type(oa.get('open_access',{}).get('is_oa')) is bool else None)
                else:a['nota_openalex']='Sem confirmação independente desta consulta.'
        results.append(a);print(i,y,a['status'],flush=True)
    now=datetime.now(ZoneInfo('America/Maceio'))
    out={'schema':1,'codigo':CODE,'data':DAYS[now.weekday()]+now.strftime(', %d/%m/%Y %H:%M'),'execucao':os.getenv('GITHUB_RUN_ID',''),'coleta_base':d['coleta'],'base_sha256':hashlib.sha256(raw).hexdigest(),'universo_artigos':len(pool),'amostra':len(sample),'totais':dict(Counter(x['status'] for x in results)),'registros':results,'metodo':'Cinco artigos por ano-base 2021-2024, ordem hash do ID, títulos distintos, comparação textual exata e diferença de ano até 2; DOI e ano confirmados nas duas fontes quando possível.'}
    txt=json.dumps(out,ensure_ascii=False,separators=(',',':'))
    (ROOT/'data/impacto.json').write_text(txt,encoding='utf-8');(ROOT/'data/impacto.js').write_text('window.PPGIMPACTO='+txt+';',encoding='utf-8')
    print('PILOTO',out['totais'],flush=True)
if __name__=='__main__':main()
