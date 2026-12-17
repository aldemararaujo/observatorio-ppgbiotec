"""Atualização conservadora: mantém a fotografia anterior em caso de perda ou divergência."""
import json, os, subprocess, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from coletar import ROOT,CODE,DAYS
from auditar_series import validar_auditoria, require

BASE=ROOT/'data'
def load(p):return json.loads((BASE/p).read_text())
def pairs(a):return {(p['id'],i) for p in a['projetos'] for i in p['intelectual']+p['conclusoes']}
def project_years(a):return {(p['id'],y) for p in a['projetos'] for y in p['anos']}
def compare(before,old_a,after,new_a):
    require(before['codigo']==after['codigo']==CODE,'Programa divergente')
    for k in ['producoes','projetos','disciplinas']:
        require({x[0] for x in before[k]}<={x[0] for x in after[k]},'Perda de ID: '+k)
    require(pairs(old_a)<=pairs(new_a),'Perda de vínculo previamente validado; revisão humana exigida')
    require(project_years(old_a)<=project_years(new_a),'Perda de ano-base de projeto previamente confirmado')
def run():
    old=load('dados.json');prior=load('validacao.json')
    filepaths=['dados.json','dados.js','validacao.json','validacao.js','duplicidades.json','duplicidades.js']
    backups={p:(BASE/p).read_bytes() for p in filepaths}
    try:
        subprocess.run([sys.executable,str(ROOT/'coletar.py')],check=True,cwd=ROOT)
        subprocess.run([sys.executable,str(ROOT/'auditar_series.py')],check=True,cwd=ROOT,env={**os.environ,'PPG_SKIP_NETWORK_HISTORY':'1'})
        new=load('dados.json');audit=load('validacao.json')
        validar_auditoria(audit,new,(BASE/'dados.json').read_bytes())
        compare(old,prior,new,audit)
        subprocess.run([sys.executable,str(ROOT/'auditar_duplicidades.py')],check=True,cwd=ROOT)
        subprocess.run([sys.executable,str(ROOT/'validar.py')],check=True,cwd=ROOT)
        subprocess.run(['node','testar.mjs'],check=True,cwd=ROOT)
    except Exception:
        for p,b in backups.items():(BASE/p).write_bytes(b)
        raise
    now=datetime.now(ZoneInfo('America/Maceio'));date=DAYS[now.weekday()]+now.strftime(', %d/%m/%Y %H:%M')
    out={'data':date,'status':'validada','execucao':os.getenv('GITHUB_RUN_ID',''),'coleta_anterior':old['coleta'],'coleta_nova':new['coleta'],'contagens':{k:len(new[k]) for k in ['producoes','projetos','disciplinas']},'vinculos':len(pairs(audit))}
    p=BASE/'coletas.json';history=json.loads(p.read_text()) if p.exists() else []
    history.append(out);txt=json.dumps(history,ensure_ascii=False,separators=(',',':'))
    p.write_text(txt,encoding='utf-8');(BASE/'coletas.js').write_text('window.PPGCOLETAS='+txt+';',encoding='utf-8')
    print('ATUALIZAÇÃO VALIDADA:',out['contagens'],out['vinculos'])
if __name__=='__main__':run()
