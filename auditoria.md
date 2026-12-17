# Observatório PPGBIOTEC | Auditoria de viabilidade v0.1

**Data da auditoria:** quarta-feira, 16/12/2026  
**Objeto:** Programa de Pós-Graduação Profissional em Biotecnologia em Saúde Humana e Animal, UECE.  
**Projeto de referência:** UnciData, Observatório de Pesquisa, Pós-Graduação e Inovação da UNCISAL.  
**Conclusão:** viável para desenvolvimento de um observatório independente, com ressalvas para atribuição institucional de indicadores e para completude das bases.

## 1. Identificação oficial

| Campo | Valor confirmado |
|---|---|
| Programa | Biotecnologia em Saúde Humana e Animal (PPGBIOTEC) |
| Código CAPES | 22003010028P7 |
| ID de programa na API Sucupira | 205534 |
| Instituição nucleadora | Universidade Estadual do Ceará (UECE) |
| Unidade | Faculdade de Veterinária (FAVET) |
| Modalidade | Profissional, presencial |
| Níveis | Mestrado Profissional e Doutorado Profissional |
| Área de avaliação | Biotecnologia, código 48 na API |
| Associação em rede | SIM (programaEmRede = 1 na API) |
| Situação na API | Em funcionamento |
| Conceito | 4, confirmado no relatório de avaliação quadrienal 2025 |
| Criação institucional do mestrado | 2013 |
| Ano de início no arquivo CAPES | 2015 |

A criação institucional e o ano de início registrado na CAPES são eventos diferentes. Não devem ser apresentados como divergência não resolvida nem usados indistintamente.

Fontes: [portal PPGBIOTEC](https://ppgbiotec.com/portal/ppg-biotec/ppg-biotec.html), [regimento atualizado de 2019](https://www.uece.br/wp-content/uploads/2019/11/RES-1515-CONSU.pdf), [relatório CAPES de 2025, p. 62](https://www.gov.br/capes/pt-br/acesso-a-informacao/acoes-e-programas/avaliacao/sobre-a-avaliacao/areas-avaliacao/sobre-as-areas-de-avaliacao/colegio-de-ciencias-exatas-tecnologicas-e-multidisciplinar/multidisciplinar/Biotecnologia.pdf#page=62).

Consulta direta efetuada: [cadastro do programa na API](https://apigw-proxy.capes.gov.br/observatorio/data/observatorio/ppg?query=codigo%3A%2822003010028P7%29&page=0&size=20).

## 2. Instituições e composição temporal

Na lista específica de instituições do portal do PPGBIOTEC e no arquivo oficial de programas referente a 2024:

| Instituição | Município/UF | Papel |
|---|---|---|
| UECE | Fortaleza/CE | Nucleadora |
| CESMAC | Maceió/AL | Associada |
| UESPI | Teresina/PI | Associada |
| UNINTA | Sobral/CE | Associada |

A página de instituições do programa relaciona ainda oito colaboradoras: UFPI, COOCIRURGE, Instituto Vital Brazil, Fiocruz Ceará, Clinicardio, Centro de Pesquisas em Doenças Hepato Renais do Ceará, Instituto Nacional de Investigação Agrária e Veterinária de Portugal e SENAR-AR/CE.

A UFPI é mencionada como integrante da associação em textos gerais e históricos, mas a página específica de instituições a classifica como colaboradora. Não consta do campo de associadas da CAPES nos quatro arquivos anuais abaixo. A classificação deverá manter a fonte e o período. A rede acadêmica principal de 2024 é composta por quatro instituições em três estados.

### Composição efetivamente extraída dos CSV da CAPES (filtro CD_PROGRAMA_IES = 22003010028P7)

| Ano-base | Instituição principal | SG_ENTIDADE_ENSINO_REDE | Nota |
|---|---|---|---|
| 2021 | UECE | UNINTA; UNICHRISTUS; UNICATÓLICA; UFF; UESPI; IVB; FIOCRUZ; CESMAC | 4 |
| 2022 | UECE | UNINTA; UNICHRISTUS; UNICATÓLICA; UFF; UESPI; IVB; FIOCRUZ; CESMAC | 4 |
| 2023 | UECE | UNINTA; UNICHRISTUS; UNICATÓLICA; UFF; UESPI; IVB; FIOCRUZ; CESMAC | 4 |
| 2024 | UECE | UNINTA; UESPI; CESMAC | 4 |

A informação dos CSV não estabelece a data jurídica de credenciamento ou descredenciamento nem permite inferir que uma ex-associada deixou de colaborar. Deve manter-se a composição informada em cada ano e investigar mudanças formais. Histórico anterior a 2021 a apurar.

Fontes: [instituições PPGBIOTEC](https://ppgbiotec.com/portal/ppg-biotec/ppg-instituicoes.html), [dados abertos CAPES 2021 a 2024](https://dadosabertos.capes.gov.br/dataset/414275c0-2056-4a12-b1a6-b525b74850d5), [CSV 2021](https://dadosabertos.capes.gov.br/dataset/2021-a-2024-programas-da-pos-graduacao-stricto-sensu-no-brasil/resource/21be9dd6-d4fa-470e-a5b9-b59c20879f10), [CSV 2022](https://dadosabertos.capes.gov.br/dataset/2021-a-2024-programas-da-pos-graduacao-stricto-sensu-no-brasil/resource/ead1fb95-dce7-46da-b253-998dddc3f448), [CSV 2023](https://dadosabertos.capes.gov.br/dataset/2021-a-2024-programas-da-pos-graduacao-stricto-sensu-no-brasil/resource/ddff2931-c0df-4bf8-a0fc-a97ad9cd74a0), [CSV 2024](https://dadosabertos.capes.gov.br/dataset/2021-a-2024-programas-da-pos-graduacao-stricto-sensu-no-brasil/resource/76ccbd76-7f3a-40c3-a4dc-7d6f65858db8).

## 3. Linhas de pesquisa

Área de concentração: Biotecnologia em Saúde. O portal do programa identifica três linhas:

1. Desenvolvimento de bioprodutos: prospecção, identificação e caracterização.
2. Escalonamento na produção, controle de qualidade e regulamentação de bioprodutos.
3. Desenvolvimento e validação de dispositivos e protótipos.

Fonte: [linhas de pesquisa do programa](https://www.ppgbiotec.com/portal/ppg-biotec/ppg-linhas.html). Projetos históricos podem trazer denominações distintas, que devem ser preservadas, com eventual correspondência validada separadamente.

## 4. Teste real da API Sucupira

Foram consultadas as quatro rotas abaixo por HTTPS, utilizando exclusivamente o filtro `id-programa:(205534)`, paginação a partir de zero, tamanho 500, até receber página com quantidade inferior a 500. Os registros das quatro rotas corresponderam ao nome do PPGBIOTEC. Não foram encontradas duplicidades internas de ID. A rota online/ppg não aceitou o filtro id-programa como esperado, por isso não deve ser usada com esse parâmetro; o cadastro foi conferido com observatorio/ppg e o filtro codigo.

| Rota | Registros | Páginas por quantidade |
|---|---:|---|
| observatorio/producao | 2.715 | 500, 500, 500, 500, 500, 215 |
| catalogo/producao | 141 | 141 |
| observatorio/projeto_pesquisa | 197 | 197 |
| observatorio/disciplina | 231 | 231 |

Produções e trabalhos de conclusão: 2.856 IDs distintos, sem interseção de IDs entre as duas rotas. A rota de produção abrange anos-base 2015 a 2024; trabalhos de conclusão, 2016 a 2024. Esses números são registros declarados disponíveis na consulta, não quantidade garantida de obras materialmente únicas, de projetos ativos ou de disciplinas distintas por ementa. Não houve verificação independente por DOI, título ou data de publicação, nem conferência anual da paginação nesta auditoria.

### Produções intelectuais

| Tipo | Registros |
|---|---:|
| Bibliográfica | 1.825 |
| Técnica | 879 |
| Artístico-cultural | 11 |
| Total | 2.715 |

Destaques (subtipos que já integram os totais acima): 889 artigos em periódicos, 61 registros classificados como patente, 44 de desenvolvimento de aplicativo. Classificações CAPES não comprovam concessão de patente, registro de software, vigência, comercialização ou transferência de tecnologia.

### Trabalhos de conclusão

| Tipo | Registros |
|---|---:|
| Dissertação | 136 |
| Tese | 5 |
| Total | 141 |

### Distribuição institucional dos registros

| Instituição (sigla retornada pela API) | Produção intelectual | Trabalhos de conclusão |
|---|---:|---:|
| UECE | 1.660 | 73 |
| UESPI | 568 | 37 |
| CESMAC | 439 | 30 |
| UNINTA | 19 | 1 |
| UFF | 11 | 0 |
| UNICATÓLICA | 10 | 0 |
| FIOCRUZ | 6 | 0 |
| UNICHRISTUS | 2 | 0 |
| Total | 2.715 | 141 |

A sigla da instituição de cada registro é uma atribuição declarada na fonte, não a lista de coautorias nem a prova de que todas as produções pertencem exclusivamente àquela instituição. Zeros na tabela significam ausência de registros na rota consultada, no recorte indicado.

### Série anual retornada

| Ano-base | Produção intelectual | Trabalhos de conclusão |
|---|---:|---:|
| 2015 | 109 | 0 |
| 2016 | 146 | 1 |
| 2017 | 336 | 12 |
| 2018 | 417 | 21 |
| 2019 | 366 | 4 |
| 2020 | 279 | 21 |
| 2021 | 287 | 24 |
| 2022 | 189 | 30 |
| 2023 | 240 | 8 |
| 2024 | 346 | 20 |

A API atribuiu os 197 registros de projetos e os 231 registros de disciplinas à UECE. Essas rotas não informaram ano-base diretamente nos objetos retornados. Não é seguro concluir que todos os projetos e disciplinas são exclusivamente da UECE, nem que correspondem a atividades atuais. Para desagregar esses módulos, serão necessárias consultas anuais e vinculação validada a pessoas, instituições e linhas.

Documentação oficial: [API Sucupira](https://apigw-proxy.capes.gov.br/observatorio/documentacao), [produção](https://apigw-proxy.capes.gov.br/observatorio/documentacao?origem=observatorio&path=producao), [programa](https://apigw-proxy.capes.gov.br/observatorio/documentacao?origem=observatorio&path=ppg). Base das consultas: https://apigw-proxy.capes.gov.br/observatorio/data/. Na próxima etapa, repetir a coleta, validar a consistência por ano e registrar a versão, a data e o hash dos arquivos derivados.

## 5. Auditoria das demais fontes

| Indicador | Fonte | Avaliação de viabilidade |
|---|---|---|
| Perfil do programa, rede e nota | Sucupira API e CSV | Confirmada |
| Produção intelectual e trabalhos de conclusão por ano e IES | Sucupira API | Confirmada no teste, exige validação de completude e deduplicação bibliográfica |
| Produções por linha e projeto | Sucupira e dados abertos | Possível, vínculos a testar |
| Projetos e disciplinas | Sucupira API | Consolidação confirmada; desagregação não confirmada |
| Docentes por IES e categoria | CSV CAPES | Campos e download disponíveis; extração e deduplicação a executar |
| Discentes, situação, nível e tempo de titulação | CSV CAPES | Campos e download disponíveis; extração e deduplicação a executar |
| Patentes, softwares e outros ativos | CAPES e INPI | Triagem viável; correspondências e situação legal dependem de curadoria |
| Citações, coautorias e colaboração | OpenAlex, Crossref, ORCID | Integração a testar |
| Transferência e impacto aplicado | Coordenação da rede e NITs | Pode exigir informação complementar e validação humana |

O teste do serviço de visualização/datastore de dados abertos para 2024 evidenciou indexação parcial: 1.000 registros nacionais de docentes e 103.000 de discentes, enquanto os metadados da CAPES descrevem volumes nacionais superiores. O filtro do programa retornou zero registros docentes e 22 discentes nesse índice. Esses números não representam os totais do PPGBIOTEC e NÃO devem ser usados no painel. Os downloads CSV completos responderam HTTP 200 com tamanhos de 51.812.043 bytes para docentes e 188.022.486 bytes para discentes; os arquivos completos ainda não foram extraídos. Processar em fluxo, selecionar apenas colunas necessárias, gerar agregados e não publicar identificadores pessoais, documentos, datas individuais ou nomes de discentes.

Fontes: [docentes 2021 a 2024](https://dadosabertos.capes.gov.br/dataset/0be9cfba-56e8-4da1-b3cc-0a05412eba3d), [discentes 2021 a 2024](https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333), [produção intelectual](https://dadosabertos.capes.gov.br/dataset/306ce80c-e676-497b-a8c3-42a55a4b7ecd), [metadados CAPES](https://metadados-novo.capes.gov.br/dav/).

## 6. Reaproveitamento do UnciData

O README do [repositório UnciData](https://github.com/aldemararaujo/uncidata) e a rotina [atualizar.py](https://github.com/aldemararaujo/uncidata/blob/main/atualizar.py) foram consultados. O projeto já utiliza a mesma API pública, validação por ID, coleta paginada e publicação via GitHub Pages, com GitHub Actions para atualização.

Reaproveitar: interface responsiva, mecanismos de filtragem, API, exportação, séries temporais, histórico de versões, métodos de validação e de integração INPI, metadados e transparência sobre as fontes.

Adaptar: substituir filtro de IES por filtro do programa; aceitar siglas de diferentes IES e vínculos históricos; modelar a rede por ano e papel; incorporar teses e produções artístico-culturais; não confundir vínculo declarado com afiliação de todos os autores; distinguir os resultados da rede dos resultados por IES; tratar vínculos faltantes e instituições externas sem atribuição artificial.

Arquitetura proposta: repositório independente (nome provisório observatorio-ppgbiotec), GitHub Pages, dados derivados em JSON/CSV, processamento Python e GitHub Actions. Cloudflare ou banco de dados remoto não são necessários para a primeira versão pública estática. Esta decisão é técnica preliminar, sujeita ao volume do acervo final.

## 7. Próximas etapas e critérios de aceite

| Etapa | Situação |
|---|---|
| 01. Identificação do programa e códigos | Concluída |
| 02. Mapeamento da rede institucional | Concluída para 2021 a 2024; histórico anterior e situação formal atual a validar |
| 03. Auditoria das fontes | Concluída para viabilidade inicial, com limitações registradas |
| 04. Primeira base validada | Próxima: repetir e confrontar coleta com recortes anuais, extrair docentes/discentes completos, estabelecer chaves e metodologia |
| 05. Adaptação do UnciData | Arquitetura preliminar avaliada; código ainda não adaptado |
| 06. Repositório independente | Pendente |
| 07. MVP e testes responsivos | Pendente |
| 08. Publicação via GitHub Pages | Pendente |
| 09. INPI e indicadores de inovação | Pendente |
| 10. Integrações adicionais e atualização automática | Pendente |

Critérios para a primeira base: código e programa corretos em todos os registros; cobertura temporal explícita; unicidade por ID dentro da fonte e avaliação de duplicidade entre fontes; vínculo institucional e período preservados; conferência de totais, paginação e anos; dados pessoais excluídos da publicação; documentação do significado, data e fonte de cada indicador; ausência de dado distinguida de zero.

**Parecer:** favorável à continuação para a extração e validação inicial, sem afirmar completude dos dados nem comparar desempenho de instituições antes de estabelecer denominadores e regras de atribuição. Não houve publicação, alteração do UnciData ou criação do repositório novo nesta etapa.
