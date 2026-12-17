# Observatório PPG-Biotec

Observatório independente de acompanhamento da produção científica, tecnológica e acadêmica do Programa de Pós-Graduação em Biotecnologia em Saúde Humana e Animal, em rede.

- Painel: https://aldemararaujo.github.io/observatorio-ppgbiotec/
- Versão inicial: 0.1.0 (quarta-feira, 16/12/2026).
- Desenvolvimento: Aldemar Araujo Castro, com auxílio do ChatGPT (OpenAI).

## Escopo e fontes

O recorte proposto usa o ID de programa 205534 e o código CAPES 22003010028P7, identificados no cadastro público consultado pelo UnciData. A documentação da CAPES confirma a faceta id-programa. A primeira coleta deverá confirmar os identificadores e a cobertura nacional, sem restringir a UNCISAL ou a outra instituição. A fonte principal é a [API pública Sucupira](https://apigw-proxy.capes.gov.br/observatorio/documentacao).

O painel é uma iniciativa de acompanhamento, não um portal oficial do programa ou da CAPES. Não publica dados pessoais de autores, discentes ou pesquisadores. Registros e vínculos do INPI requerem verificação própria.

## Execução

- Abra a raiz com `python3 -m http.server 8000` e consulte http://localhost:8000/.
- `python3 validar.py` verifica a estrutura e consistência da base, inclusive o estado sem coleta.
- `python3 atualizar.py` prepara uma coleta com validações de escopo, paginação, vínculos e proteção contra perda de dados.
- GitHub Pages serve a raiz da branch main. A rotina de coleta é inicialmente manual e deve ser testada antes de ativar recorrência.

O arquivo `dados.json` contém uma fotografia independente das fontes. Sem coleta validada não são apresentados totais numéricos. Consulte a área Histórico e o planejamento do site para as próximas etapas.
