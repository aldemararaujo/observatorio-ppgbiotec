# Observatório PPGBIOTEC

Observatório independente do Programa Profissional de Pós-Graduação em Biotecnologia em Saúde Humana e Animal (UECE), código CAPES 22003010028P7, identificador API 205534.

Desenvolvimento: Aldemar Araujo Castro, com auxílio da inteligência artificial ChatGPT, da OpenAI. Projeto inspirado na arquitetura do UnciData, mas independente dele. Não constitui portal oficial da UECE ou da CAPES.

## Versão 0.1.3

Quarta-feira, 16/12/2026. Otimização da interface móvel: registros em cartões com títulos e metadados, filtros adicionais recolhíveis, navegação por toque, paginação e menu aprimorados, mantendo as tabelas para telas maiores e a exportação CSV completa. Sem alterações nas bases.

## Versão 0.1.2

Quarta-feira, 16/12/2026. Identificação do PPGBiotec junto ao nome completo no título principal do observatório. Sem alterações na base científica.

## Versão 0.1.1

Quarta-feira, 16/12/2026. A [publicação independente no GitHub Pages](https://aldemararaujo.github.io/observatorio-ppgbiotec/) foi confirmada e os testes automatizados passaram. Esta revisão alinha os filtros do panorama com a contagem de produção intelectual (sem trabalhos de conclusão) e exibe IDs e anos-base sem separadores de milhares. A base científica permanece inalterada.

## Versão 0.1.0

Quarta-feira, 16/12/2026. Consulte a auditoria inicial em [auditoria.md](auditoria.md). A extração de confirmação produziu 2.715 registros de produção intelectual, 141 trabalhos de conclusão, 197 registros de projetos e 231 registros de disciplinas. Os CSV acadêmicos completos de 2024 resultaram em 48 docentes e 92 discentes distintos (93 registros discentes). A versão inclui apenas agregados acadêmicos: não há nomes, documentos ou IDs individuais de docentes ou discentes. O projeto não contém credenciais.

## Como utilizar

Abra `index.html` diretamente ou execute `python -m http.server 8000` e abra `http://localhost:8000`. A interface inclui panorama, rede, acervo, projetos, docentes e discentes, disciplinas, comparação, NIT, INPI, metodologia, recomendações, sobre, como usar, versões e planejamento. Filtros locais e exportações CSV não requerem serviço externo.

## Publicação

Repositório independente: aldemararaujo/observatorio-ppgbiotec. Em Settings > Pages, escolha Deploy from a branch, main, /(root). Verifique o endereço retornado pelo GitHub e os links de navegação. Não alterar o repositório UnciData.

## Dados e atualização

A base `data/dados.json` é espelhada em `data/dados.js` para permitir conteúdo offline. Registros de produção: ID, ano-base, instituição declarada, tipo, subtipo, título. Projetos: ID, nome, área, linha, natureza, instituição. Disciplinas: ID, nome, área, grau, créditos, tipo, instituição. `data/academico.json` contém exclusivamente contagens agregadas, também espelhadas em JavaScript. O arquivo de metadados registra fontes, rede, histórico e planejamento.

`python coletar.py` gera uma nova coleta das rotas Sucupira, verificando o nome do programa, IDs, limite de paginação e ausência de perda de IDs desde a versão anterior. `python coletar.py --academico` lê os arquivos completos de 2024 em fluxo, seleciona somente o programa e produz contagens; não guarda os registros brutos. Revise os resultados antes de publicar. `python validar.py` verifica a conformidade local e a correspondência JSON/JS. A atualização recorrente deve ser ativada após validação aprofundada, em especial consultas anuais e vínculo entre projetos e produção, preservando a última versão validada em caso de falha.

## Limitações

Não interpretar contagem de registros como obras distintas, produtividade, número de patentes concedidas ou projetos ativos; atribuição da IES declarada não equivale a coautoria. A composição histórica da rede anterior a 2021 e posterior a 2024 permanece a verificar. Os 61 registros classificados como patente não foram confrontados individualmente com o INPI. Docentes e discentes são do ano-base 2024, não a população atual. Não há vínculo automático projeto-produção ou integração bibliométrica confirmados. Ver o planejamento no próprio observatório.

## Auditoria histórica e de vínculos (0.2.0)

A página **Validação dos dados** apresenta contagens por ano-base, IDs distintos, possíveis duplicidades e exportação para curadoria. O workflow `auditoria-series.yml` confronta a fotografia com a API da CAPES, consultando os recortes por ano-base e por ID de projeto, com controle negativo. O script `auditar_series.py` guarda as evidências em `data/validacao.json` e no espelho JavaScript apenas quando a conferência primária é concluída; em caso de falha, a execução guarda o diagnóstico como artefato. Os candidatos a duplicidade não são removidos automaticamente. As contagens anuais de projetos representam os anos retornados, não projetos ativos. A ausência de vínculo retornado não comprova que inexistem relações. A verificação suplementar do histórico da rede anterior a 2021 registra os limites da documentação e da fonte. Não são publicados dados pessoais. Não há atualização recorrente automática configurada pela auditoria.

## Versão 0.3.0: etapas 6 a 11

Série acadêmica anual de 2021 a 2024 com confronto dos volumes nacionais e deduplicação por pessoa sem publicação de identificador. Triagem INPI com títulos normalizados, data e entidade depositante; correspondência documental não prova vigência. Piloto bibliométrico Crossref/OpenAlex sem extrapolação ou publicação de dados de autoria. O painel de revisão oferece roteiro de homologação; nenhum usuário externo foi simulado. A página de auditoria final apresenta resultados e pendências. A atualização semanal conserva dados e vínculos anteriores se qualquer verificação primária falhar. Não são necessários serviços pagos. Veja as evidências e o estado efetivo das fontes nas páginas do observatório.

## Versão 0.4.0: etapas 12 a 21

A etapa 12 introduz a página Curadoria de duplicidades, com prioridade por coincidência estrita e evidências documentais já verificadas. Execute `python3 auditar_duplicidades.py` para atualizar a triagem e `python3 validar.py` para verificar a fotografia, os grupos e o espelho. Os títulos normalizados coincidentes são candidatos à investigação, não obras idênticas confirmadas. Os documentos INPI/DOI são reutilizados apenas se a referência do registro corresponder à base atual. Nenhum ID é removido. Confirmação documental individual e homologação humana permanecem pendentes. A coleta semanal regenera a triagem conservando os arquivos anteriores em caso de falha.

O planejamento registra as etapas 12 a 21: curadoria de duplicidades, indicadores acadêmicos, INPI, Crossref/OpenAlex, redes de colaboração, indicadores estratégicos, avaliação CAPES, relatórios automatizados, homologação e versão 1.0.0.
