"""Triagem reproduzível; nunca funde ou remove IDs CAPES."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
from auditar_series import titlekey, duplicate_groups, require

DATA = Path(__file__).resolve().parent / 'data'
def read(name):
    return json.loads((DATA / name).read_text(encoding='utf-8'))

def construir():
    raw = (DATA / 'dados.json').read_bytes()
    d, audit = json.loads(raw), read('validacao.json')
    digest = sha256(raw).hexdigest()
    require(audit['status']=='validada' and audit['base_sha256']==digest and audit['programa']==d['codigo'], 'Auditoria de origem ausente ou desatualizada')
    by_id = {r[0]:r for r in d['producoes']}
    titles = duplicate_groups(d['producoes'])
    strict = duplicate_groups(d['producoes'], True)
    require(titles==audit['titulos_repetidos'] and strict==audit['coincidencias_estritas'], 'Grupos divergentes da auditoria CAPES')
    strict_by_title = defaultdict(list)
    for ids in strict['ids']:
        strict_by_title[titlekey(by_id[ids[0]][5])].append(ids)
    projects = defaultdict(set)
    for pr in audit['projetos']:
        for i in pr['intelectual']+pr['conclusoes']:
            projects[i].add(pr['id'])
    ip, doi = {}, {}
    for x in read('inpi.json')['registros']:
        r = by_id.get(x['id'])
        if r and r[4]=='PATENTE' and x.get('situacao')=='correspondencia_documental' and x.get('referencia')==[r[1],r[2],r[5]] and x.get('numero_correspondente'):
            ip[r[0]]=x['numero_correspondente']
    for x in read('impacto.json')['registros']:
        r=by_id.get(x['id'])
        if r and x.get('status')=='doi_dupla_fonte' and [x.get('ano_base'),x.get('ies'),x.get('titulo_capes')]==[r[1],r[2],r[5]] and x.get('doi'):
            doi[r[0]]=x['doi'].lower()
    groups=[]
    for ids in titles['ids']:
        records=[by_id[i] for i in ids]
        subgroups=strict_by_title[titlekey(records[0][5])]
        diff=[name for k,name in enumerate(['ano-base','instituição','tipo','subtipo'],1) if len({r[k] for r in records})>1]
        docs=[]
        for typ, mapping in [('INPI',ip),('DOI',doi)]:
            index=defaultdict(list)
            for i in ids:
                if i in mapping: index[mapping[i]].append(i)
            docs.extend({'tipo':typ,'valor':value,'ids':members} for value,members in sorted(index.items()) if len(members)>1)
        priority='alta' if subgroups or docs else 'contexto' if 'tipo' in diff or 'subtipo' in diff else 'media'
        groups.append({'grupo':'T-'+str(ids[0]),'titulo':records[0][5],'ids':ids,'estritos':subgroups,'diferencas':diff,'prioridade':priority,'documentos_repetidos':docs,'registros':[{'id':i,'ano':by_id[i][1],'ies':by_id[i][2],'tipo':by_id[i][3],'subtipo':by_id[i][4],'projetos':sorted(projects[i]),'inpi':ip.get(i),'doi':doi.get(i)} for i in ids]})
    groups.sort(key=lambda g:({'alta':0,'media':1,'contexto':2}[g['prioridade']],g['ids'][0]))
    docs=[x for g in groups for x in g['documentos_repetidos']]
    resumo={'grupos_titulo':titles['grupos'],'registros_titulo':titles['registros'],'subgrupos_estritos':strict['grupos'],'registros_estritos':strict['registros'],'grupos_com_estritos':sum(bool(g['estritos']) for g in groups),'prioridades':dict(Counter(g['prioridade'] for g in groups)),'diferencas':{k:sum(k in g['diferencas'] for g in groups) for k in ['ano-base','instituição','tipo','subtipo']},'com_projeto':sum(any(r['projetos'] for r in g['registros']) for g in groups),'documentos_inpi_repetidos':sum(x['tipo']=='INPI' for x in docs),'doi_repetidos':sum(x['tipo']=='DOI' for x in docs),'estritos_por_subtipo':dict(sorted(Counter(by_id[ids[0]][4] for ids in strict['ids']).items())),'ids_preservados':len(by_id)}
    return {'schema':1,'codigo':d['codigo'],'status':'triagem_validada','coleta_base':d['coleta'],'base_sha256':digest,'metodo':'Títulos normalizados por caixa, acentos e pontuação; igualdade estrita também exige ano-base, IES, tipo e subtipo. Evidências INPI/DOI reutilizadas somente se a referência individual coincide com a fotografia vigente. Nenhum ID removido; não há determinação de obras únicas nem confirmação de erro declaratório.','resumo':resumo,'grupos':groups}

def validar():
    expected=construir()
    actual=read('duplicidades.json')
    require(actual==expected,'Triagem de duplicidades desatualizada ou divergente')
    mirror=(DATA/'duplicidades.js').read_text(encoding='utf-8')
    require(json.loads(mirror.removeprefix('window.PPGDUP=').removesuffix(';'))==actual,'Espelho das duplicidades divergente')
    all_ids=[i for g in actual['grupos'] for i in g['ids']]
    require(len(all_ids)==len(set(all_ids))==actual['resumo']['registros_titulo'],'IDs sobrepostos ou ausentes')
    print('Auditoria de duplicidades: OK',actual['resumo'])

if __name__=='__main__':
    result=construir()
    txt=json.dumps(result,ensure_ascii=False,separators=(',',':'))
    (DATA/'duplicidades.json').write_text(txt,encoding='utf-8')
    (DATA/'duplicidades.js').write_text('window.PPGDUP='+txt+';',encoding='utf-8')
    validar()
