"""Valida o acervo público derivado, sem consultar serviços externos."""
import json,re
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/'data/dados.json').read_text());a=json.loads((p/'data/academico.json').read_text())
assert d['codigo']=='22003010028P7' and d['idPrograma']==205534
for key,length in [('producoes',6),('projetos',6),('disciplinas',7)]:
    rows=d[key];assert rows and len({r[0] for r in rows})==len(rows)
    assert all(len(r)==length and isinstance(r[0],int) for r in rows)
    assert all(not re.search(r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b|[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',str(v)) for r in rows for v in r[1:] if isinstance(v,str))
assert all(2015<=r[1]<=2100 and r[2] and r[3] in ['BIBLIOGRÁFICA','TÉCNICA','ARTÍSTICO-CULTURAL','TRABALHO DE CONCLUSÃO'] for r in d['producoes'])
assert a['docentes']['pessoas_distintas']<=a['docentes']['linhas_programa']
assert a['discentes']['pessoas_distintas']<=a['discentes']['linhas_programa']
assert 'grupos' not in a['discentes']
assert set(a['discentes']['por_ies'])<=set(['UECE','UESPI','CESMAC','UNINTA'])
assert json.loads((p/'data/dados.js').read_text().removeprefix('window.PPGDATA=').removesuffix(';'))==d
assert json.loads((p/'data/academico.js').read_text().removeprefix('window.PPGACAD=').removesuffix(';'))==a
print('Validação OK:',len(d['producoes']),'produções/trabalhos;',len(d['projetos']),'projetos;',len(d['disciplinas']),'disciplinas; docentes e discentes agregados.')

# A auditoria só pode acompanhar a mesma fotografia. Arquivos ausentes significam etapa pendente.
validation=p/'data/validacao.json';mirror=p/'data/validacao.js'
if validation.exists():
    from auditar_series import validar_auditoria
    audit=json.loads(validation.read_text())
    assert mirror.exists() and json.loads(mirror.read_text().removeprefix('window.PPGAUDIT=').strip().removesuffix(';'))==audit
    validar_auditoria(audit,d,(p/'data/dados.json').read_bytes())
    print('Auditoria de séries e vínculos: OK')

from validar_etapas import validate
validate()

from auditar_duplicidades import validar as validar_duplicidades
validar_duplicidades()
