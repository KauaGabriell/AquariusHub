# Roadmap de tarefas — Life Manager

| Campo | Valor |
|---|---|
| Estado | Planejamento, não cronograma fechado |
| Atualização | 03/12/2026 |
| Fontes | [PRD.md](PRD.md) e [ARQUITETURA.md](ARQUITETURA.md) |
| Convenção | Tasks principais numeradas; subtasks em checklist; estimativas relativas em story points (SP) |

## 1. Premissas e gaps

- **Confirmado:** MVP web responsivo; até cinco usuários; admin geral único; workspaces com gerente/leitor e seções concedidas; FastAPI, SQLAlchemy, Alembic, PostgreSQL, React e VPS; Telegram e Google Agenda; ordem acesso → tarefas → lembretes → compromissos → hábitos → dashboard. Em cada funcionalidade, terminar backend e depois frontend.
- **Premissa de planejamento:** uma pessoa desenvolve o projeto. Sprints de duas semanas são apenas uma cadência sugerida, sem datas. Capacidade real em SP é `TBD`; os grupos de sprint abaixo são *cargas indicativas*, não compromissos. Validar após os primeiros ciclos. A [Scrum Guide](https://scrumguides.org/scrum-guide.html) admite sprints de até um mês; duas semanas aqui são escolha de planejamento, não requisito do produto.
- **Estimativas:** escala relativa de Fibonacci `1, 2, 3, 5, 8`. Incluem implementação, testes e revisão da task. Não são horas nem prazo. Reestimar depois de descobrir detalhes e medir velocidade real.
- **Gates de decisão:** horários/antecedência dos avisos; política de retry do Telegram quando o resultado é incerto; repetição no dia 31; exclusão/retenção; mudanças de participantes de hábitos; destino do backup externo e recursos da VPS; escopo detalhado das fases futuras. Cada gate deve ser fechado **antes** da task dependente, sem bloquear trabalho independente.
- **Integrações externas:** conta Google Cloud/OAuth, bot Telegram e HTTPS precisam estar disponíveis antes dos testes reais. Na configuração OAuth, escolher escopo mínimo necessário conforme [Google Calendar API](https://developers.google.com/workspace/calendar/api/auth).
- **MVP versus futuro:** tarefas 0–7 cobrem MVP e piloto. Tarefas 8–12 cobrem pós-MVP. O app móvel é condicional; só há task de descoberta até sua confirmação.
- **JSON:** não gerado; não há automação ou importação solicitada. IDs das tasks permitem conversão posterior.

### Definition of Done comum

Uma task termina quando comportamento e permissão estão testados, migração necessária aplica em banco limpo, contrato de API foi documentado, erros e estados vazios foram tratados quando houver UI, e não há segredo em código/logs. Para fases 1–6, o frontend da funcionalidade só começa após o backend correspondente estar testado e com contrato estável. QA integrada pode identificar correções sem criar uma nova feature.

## 2. Mapa de fases

| Fase | Objetivo | Principais entregas | Entrada | Saída |
|---|---|---|---|---|
| 0. Base | Preparar projeto e decisões transversais | Repo, API, React, PostgreSQL/Alembic, CI, jobs persistentes | PRD e arquitetura | Ambiente e testes básicos executáveis |
| 1. Acesso | Criar fronteira de segurança | Convite, TOTP, sessão, avatar, workspaces, grants, auditoria, UI | Base | Dois usuários acessam só dados permitidos |
| 2. Tarefas | Planejar ações e avisar | CRUD, recorrência, responsáveis, Telegram, UI | Acesso | Tarefas únicas/recorrentes funcionando ponta a ponta |
| 3. Lembretes | Avisar sem tarefa | CRUD, recorrência, destinatários, UI | Tarefas/aviso | Lembretes independentes enviados e consultáveis |
| 4. Compromissos | Centralizar agenda | Eventos, OAuth, sync Google, avisos, calendário/lista | Lembretes e acesso | Dois calendários testados; revogação visível |
| 5. Hábitos | Acompanhar rotina conjunta | Frequência, check-in, sequências, avisos, UI | Acesso e avisos | Dois participantes mostram `2/2` e histórico correto |
| 6. Visão diária | Compor dia | Consulta autorizada, lista/kanban/checklist/calendário | Módulos MVP | Visão móvel e desktop validada |
| 7. Operação/piloto | Liberar com segurança | Deploy, backup, observabilidade, teste real e piloto | MVP integrado | Quatro semanas avaliadas e decisão de release |
| 8. Anotações | Organizar conhecimento | Pastas, notas formatadas | Piloto e escopo detalhado | Fluxo de notas validado |
| 9. Metas | Medir progresso | Tipos, hábitos vinculados, marcos | Hábitos e escopo detalhado | Progresso verificado |
| 10. Finanças | Unificar registros financeiros | Contas, lançamentos, orçamento, relatórios | Especificação/risco próprio | Fluxos financeiros testados |
| 11. Voz | Transcrever áudio | Texto editável, sem ação automática | Provedor e privacidade definidos | Transcrição revisável |
| 12. Assistente | Propor ações com controle humano | Consulta, prévia, confirmação, avaliação | Dados/módulos e avaliação | Nenhuma gravação sem confirmação |
| 13. App móvel opcional | Decidir se web responsivo basta | Discovery e plano próprio | Piloto | Decisão de construir ou não |

## 3. Backlog cronológico

### Fase 0 — Base e decisões

#### 0.1 — Fechar decisões que bloqueiam a base (3 SP)

- **Disciplina:** Produto, engenharia. **Depende de:** —. **Risco:** escolhas operacionais prematuras. **Saída:** registro curto de decisões e pendências por feature.
- [x] Definir duração/revogação da sessão e validade do convite.
- [x] Definir formato, tamanho, armazenamento e retenção do avatar.
- [x] Definir política inicial de backup e restauração para banco e arquivos.
- [x] Registrar quais decisões de avisos, recorrência e Telegram ficam para as fases 2–5.
- **Registro:** decisões fechadas e pendências por feature em [PRD.md, seção 8](PRD.md#8-requisitos-nao-funcionais).

#### 0.2 — Inicializar backend e limites de módulos (5 SP)

- **Disciplina:** Engenharia, docs. **Depende de:** 0.1. **Risco:** estrutura abstrata demais. **Saída:** API inicial executável com módulos identificáveis.
- [x] Criar projeto Python com dependências FastAPI, SQLAlchemy, Alembic e ferramentas de teste/lint escolhidas.
- [x] Configurar carregamento de ambiente sem segredos versionados.
- [x] Criar entrada da API, tratamento uniforme de erros e endpoint de saúde básico.
- [x] Delimitar módulos do MVP e regra de dependência interna conforme arquitetura.
- [x] Registrar comandos locais de execução e teste no README.

#### 0.3 — Inicializar frontend React (3 SP)

- **Disciplina:** Engenharia. **Depende de:** 0.2. **Risco:** acoplar UI ao banco/implementação interna. **Saída:** app web inicia e consome resposta simples da API.
- [x] Criar aplicação React com roteamento.
- [x] Configurar ambiente do cliente API.
- [x] Criar cliente HTTP com tratamento consistente de erro e sessão expirada.
- [x] Definir base de layout responsivo e navegação.
- [x] Definir estados de carregamento.
- [x] Confirmar consumo do contrato OpenAPI sem duplicar regras de permissão na UI.

#### 0.4 — Configurar PostgreSQL, migrações e transações (5 SP)

- **Disciplina:** Engenharia, DevOps. **Depende de:** 0.2. **Risco:** migração divergente do modelo. **Saída:** banco local reproduzível.
- [x] Configurar conexão SQLAlchemy e ciclo de sessão por operação.
- [x] Configurar Alembic e primeira migração de infraestrutura mínima.
- [x] Documentar criação, aplicação e revisão manual de migrações.
- [x] Testar migração em banco limpo e transação com rollback de erro.
- [x] Preparar banco isolado para testes de integração.

#### 0.5 — Configurar verificações automatizadas (5 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 0.2, 0.3, 0.4. **Risco:** pipeline verde sem testar banco. **Saída:** checks repetíveis localmente e na integração contínua.
- [x] Configurar lint/formatação e teste do backend.
- [x] Configurar lint/build e teste do frontend.
- [x] Adicionar execução de migrações e testes de integração em banco efêmero.
- [x] Fazer pipeline falhar em erro de teste, build ou migração.

#### 0.6 — Criar base de jobs persistentes (8 SP)

- **Disciplina:** Engenharia, DevOps. **Depende de:** 0.4. **Risco:** aviso perdido ou duplicado após reinício. **Saída:** worker recupera trabalho pendente e expõe estado.
- [ ] Modelar job, instante devido, chave lógica, estado e tentativas em migração.
- [ ] Criar registro transacional da intenção de trabalho junto da mutação de domínio.
- [ ] Criar worker que reivindica jobs devidos sem dois consumidores executarem o mesmo job simultaneamente.
- [ ] Definir lease/recuperação de job interrompido e retry limitado.
- [ ] Testar reinício entre criação, reivindicação e conclusão do job.
- [ ] Expor métricas/consulta operacional de jobs atrasados e falhos.

### Fase 1 — Acesso, workspaces e auditoria

#### 1.1 — Criar contas por convite no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 0.4. **Risco:** cadastro não autorizado. **Saída:** conta criada apenas com convite válido.
- [ ] Modelar usuário com username e e-mail únicos, além de convite com expiração, uso único e emissor admin.
- [ ] Criar fluxo de bootstrap seguro do único administrador geral.
- [ ] Criar operação para admin emitir e revogar convite.
- [ ] Criar aceite de convite com senha protegida e validação de username e e-mail duplicados.
- [ ] Bloquear cadastro público e reutilização de convite.
- [ ] Cobrir convite inválido, expirado, revogado e duplicado em teste de integração.

#### 1.2 — Implementar TOTP, recuperação e sessão no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 1.1, 0.1. **Risco:** bypass de segundo fator/recuperação fraca. **Saída:** login e sessão revogáveis com MFA obrigatório.
- [ ] Criar cadastro e confirmação de TOTP antes de liberar acesso.
- [ ] Gerar códigos de recuperação de uso único e guardar apenas verificadores.
- [ ] Criar autenticação senha + TOTP ou código de recuperação.
- [ ] Persistir sessões com expiração e revogação no servidor.
- [ ] Limitar tentativas de senha e TOTP e registrar falhas sem segredos.
- [ ] Testar sessão válida, expirada, revogada e recuperação reutilizada.

#### 1.3 — Criar workspaces, membros e grants no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 1.1, 1.2. **Risco:** acesso cruzado entre workspaces. **Saída:** admin configura papéis e seções; API bloqueia acesso indevido.
- [ ] Modelar workspace, participação, papel e seções concedidas.
- [ ] Criar operações exclusivas do admin para criar workspace, adicionar membro, alterar papel/grants e revogar acesso.
- [ ] Criar verificação reutilizável de usuário + workspace + seção + operação.
- [ ] Filtrar coleções e consultas por ID no servidor antes de devolver dados.
- [ ] Testar admin, gerente, leitor e usuário sem acesso em workspaces distintos.

#### 1.4 — Registrar e consultar auditoria (5 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 1.3. **Risco:** logar tokens ou perder ator. **Saída:** histórico de mutações visível ao admin.
- [ ] Modelar entrada com ator, recurso, operação, data/hora e mudanças permitidas.
- [ ] Gravar auditoria na mesma transação das mutações de grants e workspaces.
- [ ] Criar consulta paginada de auditoria restrita ao admin.
- [ ] Excluir senhas, TOTP, tokens e outros segredos do registro.
- [ ] Testar criação, alteração, revogação e ausência de dados secretos.

#### 1.5 — Criar avatar de perfil no backend (3 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 1.2, 0.1. **Risco:** arquivo malicioso ou armazenamento sem backup. **Saída:** avatar validado e recuperável.
- [ ] Validar tipo, tamanho e conteúdo conforme política definida.
- [ ] Armazenar arquivo sob identificador controlado e associar ao perfil.
- [ ] Criar substituição e leitura protegida de avatar.
- [ ] Testar arquivo inválido e substituição sem arquivo órfão.

#### 1.6 — Criar UI de convite, login e TOTP (8 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 1.1, 1.2, 1.3, 1.4, 1.5. **Risco:** sessão parecer válida quando servidor negou. **Saída:** usuário entra e sai pelo web.
- [ ] Criar tela de aceite de convite e definição de senha.
- [ ] Criar fluxo de ativação TOTP com QR e confirmação.
- [ ] Criar login por username ou e-mail, entrada de código, recuperação e logout.
- [ ] Tratar sessão expirada e erros sem expor se uma conta existe.
- [ ] Testar navegação por teclado e viewport móvel.

#### 1.7 — Criar UI administrativa de workspaces e grants (8 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 1.3, 1.4, 1.6. **Risco:** UI sugerir acesso maior que a API. **Saída:** admin gerencia membros e permissões.
- [ ] Criar lista e seleção de workspaces.
- [ ] Criar formulário de convite e vínculo de membro.
- [ ] Criar edição de papel e seções concedidas com confirmação de revogação.
- [ ] Criar consulta de auditoria com filtros básicos.
- [ ] Testar leitor/gerente sem controles administrativos e revogação em sessão ativa.

#### 1.8 — Criar UI de perfil e avatar (3 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 1.5, 1.6. **Risco:** upload falhar sem feedback. **Saída:** usuário vê e altera avatar.
- [ ] Criar visualização de perfil e avatar padrão.
- [ ] Criar seleção, prévia, envio e substituição de imagem.
- [ ] Exibir validação de formato/tamanho e falha de upload.

#### 1.9 — Validar acesso ponta a ponta (5 SP)

- **Disciplina:** QA, segurança, docs. **Depende de:** 1.6, 1.7, 1.8. **Risco:** vazamento por endpoint não coberto. **Saída:** fluxo de duas contas aprovado.
- [ ] Executar cenário admin convida gerente e leitor em workspaces distintos.
- [ ] Tentar ler e alterar recurso de outro workspace por ID direto.
- [ ] Revogar seção e validar API, UI e sessão já aberta.
- [ ] Verificar auditoria e ausência de segredos em resposta/log.
- [ ] Atualizar documentação de autenticação e permissões.

### Fase 2 — Tarefas e primeiro canal de aviso

#### 2.1 — Fechar regras de tarefas e avisos (3 SP)

- **Disciplina:** Produto, engenharia. **Depende de:** 1.9. **Risco:** recorrência indefinida gerar histórico errado. **Saída:** regras de estado, prazo e notificação aceitas.
- [ ] Definir horário/antecedência padrão, substituição por item e horários silenciosos.
- [ ] Definir prioridade/status e comportamento do dia 31.
- [ ] Definir edição de série versus ocorrência e alteração de responsáveis.
- [ ] Escolher política de Telegram para resultado incerto: retry com risco raro de duplicação ou não retry com risco de perda.
- [ ] Atualizar PRD/critério de aceite de aviso único conforme limite escolhido.

#### 2.2 — Criar tarefas e responsáveis no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 1.9, 2.1. **Risco:** responsável sem acesso receber dados. **Saída:** tarefas únicas operam com permissão e auditoria.
- [ ] Modelar tarefa, criador, prazo, prioridade, descrição e responsáveis opcionais.
- [ ] Criar operações de criar, listar, obter, editar, concluir e excluir.
- [ ] Validar responsável membro do workspace e regra de permissão aplicável.
- [ ] Criar filtros por workspace, usuário, prazo e estado necessários à UI.
- [ ] Registrar mutações e conclusão na auditoria.
- [ ] Testar gerente/leitor, múltiplos responsáveis e fallback para criador.

#### 2.3 — Criar recorrência e ocorrências de tarefas (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 2.2. **Risco:** duplicar/omitir ocorrência após reinício. **Saída:** histórico independente por data.
- [ ] Modelar regra diária, semanal e mensal e ocorrência datada.
- [ ] Gerar ocorrências futuras de forma limitada e recuperável.
- [ ] Manter ocorrência vencida pendente ao criar a próxima.
- [ ] Aplicar regra definida para editar série/ocorrência sem reescrever histórico.
- [ ] Testar fuso Brasília, virada de mês, dia 31, atraso e execução repetida.

#### 2.4 — Vincular Telegram e entregar avisos de tarefas (8 SP)

- **Disciplina:** Engenharia, DevOps, QA. **Depende de:** 0.6, 2.2, 2.3, 2.1. **Risco:** envio indevido/duplicado. **Saída:** destinatário conectado recebe aviso verificável.
- [ ] Criar vínculo verificável entre usuário e chat Telegram.
- [ ] Criar adaptador de envio com timeout e classificação de falhas.
- [ ] Agendar job por ocorrência e destinatário, com chave lógica única.
- [ ] Revalidar seção, responsável e conexão no instante do envio.
- [ ] Registrar aceite, falha, retry e resultado incerto segundo política definida.
- [ ] Testar duas contas, revogação, falha temporária e reinício do worker.

#### 2.5 — Criar UI de tarefas em lista e kanban (8 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 2.2, 2.3, 2.4. **Risco:** estados inconsistentes entre visões. **Saída:** tarefas operam no web e no celular.
- [ ] Criar formulário com nome, descrição, prazo, prioridade e responsáveis.
- [ ] Criar lista com filtros de prazo e estado.
- [ ] Criar kanban por estados definidos e ação de conclusão.
- [ ] Exibir erros de permissão, vazio e carregamento.
- [ ] Verificar navegação por teclado e layout móvel.

#### 2.6 — Exibir recorrência e avisos na UI de tarefas (5 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 2.5. **Risco:** usuário confundir série e ocorrência. **Saída:** repetição e estado de aviso claros.
- [ ] Criar controles para repetição diária, semanal e mensal.
- [ ] Exibir ocorrência atual, histórico e vencidas ainda pendentes.
- [ ] Permitir editar série/ocorrência conforme regra fechada.
- [ ] Mostrar conexão Telegram e falha de aviso sem revelar detalhes sensíveis.

#### 2.7 — Validar tarefas ponta a ponta (5 SP)

- **Disciplina:** QA, docs. **Depende de:** 2.5, 2.6. **Risco:** divergência entre UI, job e estado. **Saída:** tarefa recorrente e aviso aprovados.
- [ ] Testar tarefa única sem responsável, com dois responsáveis e leitor sem edição.
- [ ] Testar série diária, semanal e mensal com ocorrência vencida.
- [ ] Simular falha/retry de Telegram e verificar política escolhida.
- [ ] Registrar contrato e limitações de entrega na documentação.

### Fase 3 — Lembretes independentes

#### 3.1 — Criar lembretes no backend (5 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 2.7. **Risco:** tratar lembrete como tarefa disfarçada. **Saída:** recurso independente com destinatários.
- [ ] Modelar título, descrição opcional, data/hora, criador e destinatários opcionais.
- [ ] Criar operações de criar, listar, obter, editar e excluir.
- [ ] Aplicar autorização por workspace/seção e fallback de destinatário para criador.
- [ ] Registrar mudanças na auditoria e testar acesso por ID.

#### 3.2 — Criar repetição e aviso de lembretes (5 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 3.1, 2.4. **Risco:** duplicar aviso ao editar regra. **Saída:** ocorrência de lembrete gera aviso próprio.
- [ ] Definir frequências suportadas conforme decisão de produto.
- [ ] Gerar e recuperar ocorrências sem apagar histórico.
- [ ] Agendar aviso único por ocorrência/destinatário lógico.
- [ ] Testar edição, exclusão, atraso, retry e destinatário revogado.

#### 3.3 — Criar UI de lembretes (5 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 3.1, 3.2. **Risco:** confusão com tarefa. **Saída:** lembrete criado sem tarefa vinculada.
- [ ] Criar formulário de título, texto, data/hora, repetição e destinatários.
- [ ] Criar lista de próximos e passados com estado de aviso.
- [ ] Exibir falha de Telegram e ações permitidas por papel.
- [ ] Verificar uso por teclado e em celular.

#### 3.4 — Validar lembretes ponta a ponta (3 SP)

- **Disciplina:** QA, docs. **Depende de:** 3.3. **Risco:** aviso sem destinatário. **Saída:** lembrete avulso/recorrente aprovado.
- [ ] Testar lembrete sem tarefa e sem destinatário explícito.
- [ ] Testar repetição, edição e revogação de seção.
- [ ] Atualizar documentação e exemplos do contrato de API.

### Fase 4 — Compromissos e Google Agenda

#### 4.1 — Fechar regras de compromisso e compartilhamento (3 SP)

- **Disciplina:** Produto, engenharia. **Depende de:** 3.4. **Risco:** agenda externa receber pessoa indevida. **Saída:** regras de destinatário, aviso e revogação aceitas.
- [ ] Confirmar campos de compromisso, aviso e comportamento em edição/exclusão.
- [ ] Especificar seleção de destinatários Google separada da visibilidade interna.
- [ ] Definir o que mostrar quando Google está desconectado ou evento externo não pode ser removido.
- [ ] Definir reconciliação de compromissos futuros após conexão tardia.

#### 4.2 — Criar compromissos no backend (5 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 4.1. **Risco:** intervalo inválido ou vazamento por seção. **Saída:** compromisso consultável sem Google.
- [ ] Modelar título, início/fim com hora, criador e destinatários escolhidos.
- [ ] Validar fim posterior ao início e destinatário membro com acesso à seção.
- [ ] Criar operações de criar, listar por intervalo, obter, editar e excluir.
- [ ] Registrar auditoria e testar gerente, leitor e acesso de outro workspace.

#### 4.3 — Conectar conta Google por usuário no backend (8 SP)

- **Disciplina:** Engenharia, DevOps, QA. **Depende de:** 4.2, 0.1. **Risco:** token exposto ou consentimento excessivo. **Saída:** conexão/desconexão segura e estado consultável.
- [ ] Configurar projeto OAuth e escolher menor escopo que permita o fluxo.
- [ ] Criar início e callback OAuth com verificação de estado.
- [ ] Persistir token externo protegido e metadados mínimos da conexão.
- [ ] Criar revogação/desconexão e estado de erro recuperável.
- [ ] Testar callback inválido, token expirado/revogado e duas contas distintas.

#### 4.4 — Sincronizar compromissos no Google (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 4.2, 4.3, 0.6. **Risco:** duplicar evento ou deixar cópia após revogação. **Saída:** estado desejado e externo reconciliáveis.
- [ ] Modelar mapeamento compromisso/usuário/evento Google e estado de sync.
- [ ] Registrar job transacional para criar, atualizar ou excluir cópia externa.
- [ ] Criar adaptador Google com timeout, retry e classificação de erro.
- [ ] Usar ID/mapeamento estável para recuperar resultado incerto sem nova cópia.
- [ ] Reconciliar compromissos futuros ao conectar a conta depois.
- [ ] Revogar acesso interno imediatamente e marcar exclusão externa pendente se token indisponível.
- [ ] Testar duas agendas, edição, exclusão, reconexão e token revogado.

#### 4.5 — Agendar avisos de compromissos (3 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 4.2, 2.4, 4.1. **Risco:** avisar quem não tem mais acesso. **Saída:** Telegram avisa compromisso conforme destinatários definidos.
- [ ] Calcular instante de aviso no fuso configurado.
- [ ] Criar jobs por compromisso/destinatário sem duplicar chave lógica.
- [ ] Revalidar acesso e estado do compromisso antes do envio.
- [ ] Testar alteração de horário e revogação antes do aviso.

#### 4.6 — Criar calendário e lista de compromissos no frontend (8 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 4.2, 4.3, 4.4, 4.5. **Risco:** calendário esconder evento acessível. **Saída:** consulta/criação/edição em dois formatos.
- [ ] Criar formulário com título, início e fim com hora e validação visual.
- [ ] Criar calendário navegável e lista por intervalo.
- [ ] Exibir detalhe, edição e exclusão conforme papel.
- [ ] Testar teclado, leitor de tela básico e viewport móvel.

#### 4.7 — Criar UI de conexão e seleção Google (5 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 4.6. **Risco:** usuário confundir visibilidade com envio ao Google. **Saída:** seleção explícita e estado de sync claros.
- [ ] Criar conexão/desconexão Google no perfil.
- [ ] Iniciar opção “enviar para outros” desmarcada.
- [ ] Permitir escolher apenas membros com acesso à seção.
- [ ] Mostrar destinatários sem conexão, sync pendente/erro e orientação de reconexão.

#### 4.8 — Validar integração de agenda ponta a ponta (8 SP)

- **Disciplina:** QA, segurança, docs. **Depende de:** 4.6, 4.7. **Risco:** evento externo remanescente ou dado exposto. **Saída:** fluxo com duas contas Google aprovado.
- [ ] Executar criação, edição e exclusão em duas agendas de teste.
- [ ] Confirmar que não selecionado vê no sistema mas não recebe cópia externa.
- [ ] Revogar seção e verificar API, avisos e exclusão/pendência externa.
- [ ] Desconectar/reconectar e verificar backfill só de compromissos futuros.
- [ ] Documentar limites da sincronização unidirecional e recuperação de falha.

### Fase 5 — Hábitos individuais e conjuntos

#### 5.1 — Fechar calendário e histórico de hábitos (3 SP)

- **Disciplina:** Produto, engenharia. **Depende de:** 4.8. **Risco:** alterar participantes quebrar sequência passada. **Saída:** regra de frequência, entrada/saída de participante e aviso definida.
- [ ] Definir dia previsto, horário de aviso e tratamento de ausência.
- [ ] Definir vigência ao adicionar/remover participante de hábito conjunto.
- [ ] Definir edição de frequência sem reescrever histórico.
- [ ] Confirmar que leitor apenas visualiza e participante precisa poder editar a seção.

#### 5.2 — Criar definição e participantes de hábitos no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 5.1, 1.3. **Risco:** participante sem permissão de edição. **Saída:** hábito com frequência e membros válidos.
- [ ] Modelar hábito, frequência diária/dias da semana e vigência de participantes.
- [ ] Criar operações de criar, listar, obter, editar e excluir.
- [ ] Validar participantes contra workspace e grant de edição.
- [ ] Calcular dias previstos no fuso Brasília.
- [ ] Auditar alterações e testar filtros por seção/workspace.

#### 5.3 — Criar check-ins e sequências no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 5.2. **Risco:** marcação duplicada ou sequência coletiva incorreta. **Saída:** histórico individual e conjunto verificável.
- [ ] Modelar uma marcação por participante e dia previsto com unicidade no banco.
- [ ] Criar operação para participante marcar/desmarcar o próprio dia conforme regra definida.
- [ ] Calcular `n/N` por dia previsto e sequência individual.
- [ ] Calcular sequência conjunta somente quando todos participantes previstos concluíram.
- [ ] Testar dias não previstos, dois usuários em ordem diferente e mudança de participantes.

#### 5.4 — Agendar avisos de hábitos (3 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 5.2, 5.3, 2.4. **Risco:** avisar quem já cumpriu ou foi removido. **Saída:** aviso por participante elegível.
- [ ] Criar job por hábito/dia/participante previsto.
- [ ] Revalidar grant, participação e cumprimento antes do envio.
- [ ] Cancelar/ignorar avisos futuros após edição ou revogação.
- [ ] Testar hábito individual e conjunto com conexão Telegram ausente.

#### 5.5 — Criar UI de hábitos e checklist (8 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 5.2, 5.3, 5.4. **Risco:** leitor tentar marcar ou progresso induzir erro. **Saída:** hábito individual/conjunto utilizável.
- [ ] Criar formulário de nome, frequência, participantes e horário de aviso.
- [ ] Criar checklist por dia previsto com ação de marcar apenas o próprio cumprimento.
- [ ] Exibir marcações de cada pessoa, total `n/N` e sequências.
- [ ] Exibir histórico e estados vazios/erro.
- [ ] Verificar responsividade, teclado e permissão de leitor.

#### 5.6 — Validar hábitos ponta a ponta (5 SP)

- **Disciplina:** QA, docs. **Depende de:** 5.5. **Risco:** divergência de sequência após mudança de regra. **Saída:** cenário do casal aprovado.
- [ ] Testar um hábito com dois participantes marcando em horários diferentes.
- [ ] Testar dia perdido, dia não previsto e sequência coletiva.
- [ ] Testar remoção de participante e histórico preservado.
- [ ] Testar aviso, leitor e usuário revogado.
- [ ] Documentar regra de sequência com exemplos.

### Fase 6 — Dashboard e qualidade de interface

#### 6.1 — Criar agregação diária autorizada no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 2.7, 3.4, 4.8, 5.6. **Risco:** juntar dados de seções sem filtro de acesso. **Saída:** contrato diário para “meus”/workspace.
- [ ] Definir consulta por data e fuso com tarefas, lembretes, hábitos e compromissos.
- [ ] Aplicar filtro “meus” conforme autoria, responsáveis, participantes e destinatários Google do PRD.
- [ ] Aplicar filtro workspace por seções concedidas e impedir acesso por ID direto.
- [ ] Retornar dados suficientes para lista, kanban, checklist e calendário sem N+1 relevante.
- [ ] Testar admin, gerente, leitor e usuário sem seção.

#### 6.2 — Criar dashboard responsivo no frontend (8 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 6.1. **Risco:** excesso de informação comprometer simplicidade. **Saída:** dia consultável em celular/desktop.
- [ ] Criar filtro “meus”/workspace e seletor de data.
- [ ] Exibir tarefas em lista e kanban.
- [ ] Exibir hábitos em checklist e compromissos em calendário e lista.
- [ ] Incluir lembretes do dia e estados vazios/falha.
- [ ] Preservar ação permitida sem sugerir edição ao leitor.

#### 6.3 — Verificar acessibilidade e usabilidade dos fluxos MVP (5 SP)

- **Disciplina:** Frontend, QA, produto. **Depende de:** 6.2. **Risco:** calendário/kanban inacessível. **Saída:** principais fluxos navegáveis por teclado e em viewport móvel.
- [ ] Verificar foco, rótulos, contraste e mensagens de erro.
- [ ] Verificar alternativa em lista para calendário/kanban.
- [ ] Observar admin e convidado criando itens comuns; registrar tempo e obstáculos.
- [ ] Corrigir barreiras encontradas antes do piloto.

#### 6.4 — Executar regressão e teste de segurança do MVP (8 SP)

- **Disciplina:** QA, segurança, engenharia. **Depende de:** 6.3. **Risco:** integração cruzada quebrar permissões/avisos. **Saída:** suíte e roteiros de release aprovados.
- [ ] Executar matriz de papéis × seções × workspaces em API e dashboard.
- [ ] Executar fluxo de dois usuários com tarefa, lembrete, compromisso e hábito.
- [ ] Simular reinício do worker, falha Telegram e token Google revogado.
- [ ] Verificar logs e respostas sem segredos nem dados de outra seção.
- [ ] Medir p95 inicial e atraso de jobs com carga compatível com cinco usuários.

### Fase 7 — Deploy, operação e piloto MVP

#### 7.1 — Implantar aplicação na VPS com HTTPS (8 SP)

- **Disciplina:** DevOps, engenharia. **Depende de:** 6.4, 0.1. **Risco:** credenciais ou banco expostos. **Saída:** React, API, worker e banco operam na VPS.
- [ ] Preparar domínio, certificado HTTPS e proxy para web/API.
- [ ] Configurar processos supervisionados da API e do worker.
- [ ] Configurar PostgreSQL com acesso restrito e variáveis/segredos fora do repositório.
- [ ] Aplicar migrações e verificar saúde após deploy/reinício.
- [ ] Documentar rollback do deploy e da aplicação sem presumir rollback automático de schema.

#### 7.2 — Instrumentar observabilidade e backup/restauração (8 SP)

- **Disciplina:** DevOps, QA. **Depende de:** 7.1. **Risco:** falha silenciosa ou perda de dados. **Saída:** operação monitorável e restaurável.
- [ ] Registrar logs estruturados com correlação entre requisição e job.
- [ ] Medir erros/p95 da API, atraso/falha de jobs e sync Google pendente.
- [ ] Configurar alerta para worker parado e backup falho.
- [ ] Automatizar backup do banco e arquivos de avatar conforme política definida.
- [ ] Restaurar backup em ambiente isolado e registrar resultado.

#### 7.3 — Preparar documentação e checklist de release (3 SP)

- **Disciplina:** Docs, produto, QA. **Depende de:** 7.1, 7.2. **Risco:** operação depender de conhecimento tácito. **Saída:** instruções de uso e operação prontas.
- [ ] Atualizar README com setup, testes, migrações e deploy.
- [ ] Documentar convite, TOTP/recuperação e conexão Google/Telegram.
- [ ] Documentar falhas conhecidas: sync pendente e resultado incerto de aviso.
- [ ] Revisar critérios de release e metas propostas do PRD com medição inicial.

#### 7.4 — Pilotar com admin e namorada: semanas 1–2 (3 SP)

- **Disciplina:** Produto, QA. **Depende de:** 7.3. **Risco:** uso real revelar lacunas. **Saída:** incidentes e medidas iniciais registrados.
- [ ] Convidar segundo usuário e configurar seções/conexões reais.
- [ ] Acompanhar uso diário, criação de itens e avisos aceitos/atrasados.
- [ ] Registrar impedimentos de usabilidade e falhas de integração.
- [ ] Corrigir defeitos críticos antes de ampliar o piloto.

#### 7.5 — Concluir piloto: semanas 3–4 e decidir release (3 SP)

- **Disciplina:** Produto, QA, DevOps. **Depende de:** 7.4. **Risco:** liberar sem evidência. **Saída:** decisão registrada de liberar, ajustar ou adiar.
- [ ] Repetir acompanhamento de uso e incidentes nas semanas 3–4.
- [ ] Comparar métricas observadas com as metas propostas do PRD.
- [ ] Revalidar restauração, revogação e integração com duas contas.
- [ ] Registrar decisão, riscos aceitos e próximos ajustes.

### Fase 8 — Anotações em pastas (pós-MVP)

#### 8.1 — Detalhar escopo de notas formatadas (3 SP)

- **Disciplina:** Produto, engenharia, UX. **Depende de:** 7.5. **Risco:** anexos/busca ampliarem escopo sem decisão. **Saída:** critérios de aceite da fase.
- [ ] Definir formatações permitidas, organização de pastas e comportamento de exclusão/movimentação.
- [ ] Decidir anexos, imagens, busca e vínculo com outras seções como inclusão ou fase posterior.
- [ ] Definir sanitização/renderização do conteúdo formatado e regra de acesso por seção.
- [ ] Atualizar PRD com casos de uso e dados de exemplo.

#### 8.2 — Criar pastas e notas no backend (5 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 8.1. **Risco:** conteúdo formatado inseguro. **Saída:** notas persistidas com isolamento por workspace.
- [ ] Modelar pasta, nota, autor e conteúdo em formato escolhido.
- [ ] Criar operações de organizar pastas e criar/editar/mover/excluir notas.
- [ ] Validar e sanitizar conteúdo conforme formato definido.
- [ ] Aplicar grants, auditoria e consultas por workspace/pasta.
- [ ] Testar tentativa de conteúdo malicioso e acesso cruzado.

#### 8.3 — Criar UI de pastas e editor (5 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 8.2. **Risco:** perda de edição ou formatação divergente. **Saída:** notas editáveis no web responsivo.
- [ ] Criar navegação entre pastas e lista de notas.
- [ ] Criar editor com formatações aprovadas e prévia/renderização segura.
- [ ] Criar mover/excluir conforme permissão e aviso de alterações não salvas.
- [ ] Verificar teclado e viewport móvel.

#### 8.4 — Validar notas ponta a ponta (3 SP)

- **Disciplina:** QA, docs. **Depende de:** 8.3. **Risco:** conteúdo inesperado em outro workspace. **Saída:** fluxo aprovado.
- [ ] Testar criação, edição, formatação, movimentação e exclusão.
- [ ] Testar papel leitor e acesso por ID de outra seção/workspace.
- [ ] Documentar formato, limites e backup de notas/anexos, se houver.

### Fase 9 — Metas (pós-MVP)

#### 9.1 — Definir medição e marcos de metas (3 SP)

- **Disciplina:** Produto, engenharia. **Depende de:** 8.4, 5.6. **Risco:** progresso de valor/contagem ambíguo. **Saída:** regra de cálculo por tipo documentada.
- [ ] Definir tipos contagem e valor, unidade/moeda e prazo opcional/obrigatório.
- [ ] Definir progresso manual versus derivado de hábitos e marcos.
- [ ] Definir alterações de meta sem apagar histórico.
- [ ] Atualizar critérios de aceite do PRD.

#### 9.2 — Criar metas e vínculos no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 9.1. **Risco:** contagem dupla de hábito/marco. **Saída:** progresso calculado de modo reproduzível.
- [ ] Modelar meta, tipo, alvo, unidade e marcos.
- [ ] Modelar vínculo com hábitos autorizados do mesmo workspace.
- [ ] Criar operações de meta e atualização de progresso manual onde permitido.
- [ ] Calcular progresso derivado e total segundo regra definida.
- [ ] Aplicar grants, auditoria e testes de contagem, valor e vínculo.

#### 9.3 — Criar UI de metas (5 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 9.2. **Risco:** usuário não entender origem do progresso. **Saída:** meta acompanhável.
- [ ] Criar formulário por tipo de meta e marcos.
- [ ] Criar seleção de hábitos vinculáveis com acesso permitido.
- [ ] Exibir alvo, progresso, origem do cálculo e histórico.
- [ ] Verificar layout móvel e estado de leitura.

#### 9.4 — Validar metas ponta a ponta (3 SP)

- **Disciplina:** QA, docs. **Depende de:** 9.3. **Risco:** progresso incorreto após editar hábito. **Saída:** casos por tipo aprovados.
- [ ] Testar meta por contagem, valor e marcos.
- [ ] Testar hábito vinculado, alteração e revogação de acesso.
- [ ] Documentar fórmulas e decisões de arredondamento/unidade.

### Fase 10 — Finanças (futuro, exige especificação própria)

#### 10.1 — Especificar domínio financeiro e proteção de dados (5 SP)

- **Disciplina:** Produto, engenharia, segurança. **Depende de:** 7.5. **Risco:** valores e relatórios incorretos ou exposição de dados. **Saída:** PRD da fase com exemplos e critérios de aceite.
- [ ] Definir contas, categorias, receitas/despesas, transferências, recorrência, orçamento e relatórios necessários.
- [ ] Definir moeda, precisão, datas, cancelamento, edição e trilha de auditoria.
- [ ] Confirmar grants da seção e política de não envio de valores ao Telegram/IA sem nova decisão.
- [ ] Definir regras de saldo, fechamento e reconciliação manual, se necessárias.
- [ ] Registrar requisitos de backup, retenção e verificação de cálculo antes de construir.

#### 10.2 — Criar contas e categorias financeiras no backend (5 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 10.1. **Risco:** referenciar conta de outro workspace. **Saída:** base de organização financeira autorizada.
- [ ] Modelar contas e categorias com escopo de workspace.
- [ ] Criar operações de criar, listar, alterar e desativar conforme regra definida.
- [ ] Aplicar grants e auditoria a cada operação.
- [ ] Testar acesso cruzado e referências inválidas.

#### 10.3 — Criar lançamentos e recorrência no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 10.2. **Risco:** saldo duplicado por ocorrência repetida. **Saída:** receitas/despesas verificáveis.
- [ ] Modelar lançamento monetário com precisão decimal e identidade estável.
- [ ] Criar operações de registrar, editar e cancelar conforme política financeira aprovada.
- [ ] Criar regra e ocorrências recorrentes com deduplicação.
- [ ] Calcular saldo a partir de lançamentos válidos sem ponto flutuante binário para dinheiro.
- [ ] Testar soma, cancelamento, virada de mês e concorrência.

#### 10.4 — Criar orçamento e relatórios no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 10.3. **Risco:** relatório discordar do saldo. **Saída:** agregações por período/categoria auditáveis.
- [ ] Modelar limites de orçamento segundo especificação da fase.
- [ ] Calcular realizado versus planejado por período.
- [ ] Criar consultas de receitas, despesas e categorias com filtros autorizados.
- [ ] Testar reconciliação entre lançamentos, saldo e relatórios.

#### 10.5 — Criar UI financeira responsiva (8 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 10.2, 10.3, 10.4. **Risco:** valor ou período exibido de modo ambíguo. **Saída:** usuário registra e acompanha finanças.
- [ ] Criar telas de contas e categorias.
- [ ] Criar formulário de receita/despesa e repetição conforme especificação.
- [ ] Exibir saldo, orçamento e relatórios com período/valor claros.
- [ ] Tratar papel leitor, erros e estados vazios.
- [ ] Verificar uso móvel e acessibilidade de tabelas/gráficos, se houver.

#### 10.6 — Validar finanças ponta a ponta (8 SP)

- **Disciplina:** QA, segurança, docs. **Depende de:** 10.5. **Risco:** decisão financeira baseada em número errado. **Saída:** casos de cálculo e privacidade aprovados.
- [ ] Comparar saldo/relatórios com conjunto de lançamentos calculado manualmente.
- [ ] Testar recorrência, cancelamento, edição e limites de período.
- [ ] Testar acesso por papel/workspace e ausência de dados em Telegram/IA.
- [ ] Exercitar backup/restauração incluindo dados financeiros.
- [ ] Documentar regras de cálculo e limites conhecidos.

### Fase 11 — Transcrição de voz (futuro)

#### 11.1 — Escolher provedor e regras de privacidade (5 SP)

- **Disciplina:** Produto, engenharia, segurança. **Depende de:** 7.5. **Risco:** custo/retensão de áudio inesperados. **Saída:** fornecedor, fluxo e critérios de qualidade definidos.
- [ ] Comparar opções de transcrição por custo, idioma português e retenção.
- [ ] Definir duração/tamanho de áudio, consentimento e exclusão.
- [ ] Definir conjunto de áudios de teste e taxa mínima aceitável de transcrição.
- [ ] Documentar fallback de entrada manual.

#### 11.2 — Criar transcrição no backend (5 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 11.1. **Risco:** áudio exposto ou job preso. **Saída:** texto retornado sem criar registros.
- [ ] Criar upload validado conforme limites aprovados.
- [ ] Criar adaptador do provedor e timeout/falha controlada.
- [ ] Processar e descartar/reter áudio conforme política definida.
- [ ] Retornar texto e estado sem executar ação de domínio.
- [ ] Testar áudio inválido, falha externa e isolamento de usuário.

#### 11.3 — Criar UI de voz e revisão (5 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 11.2. **Risco:** usuário acreditar que texto virou tarefa. **Saída:** transcrição editável.
- [ ] Criar gravação/seleção de áudio compatível com dispositivos alvo.
- [ ] Mostrar progresso, erro e texto transcrito editável.
- [ ] Explicar que a fase não cria nem altera registros automaticamente.
- [ ] Verificar permissões do navegador e alternativa manual.

#### 11.4 — Avaliar qualidade da transcrição (5 SP)

- **Disciplina:** QA, produto, docs. **Depende de:** 11.3. **Risco:** erro de reconhecimento não percebido. **Saída:** benchmark e fallback validados.
- [ ] Executar conjunto de áudios reais/representativos em português.
- [ ] Medir qualidade, falhas e custo conforme critério aprovado.
- [ ] Confirmar revisão humana e ausência de criação automática.
- [ ] Documentar privacidade e limites da função.

### Fase 12 — Assistente com ações confirmadas (futuro)

#### 12.1 — Definir capacidades, avaliação e limites do assistente (8 SP)

- **Disciplina:** Produto, engenharia, segurança. **Depende de:** 11.4 e módulos alvo prontos. **Risco:** ação indevida em dados pessoais. **Saída:** especificação e benchmark offline aprovados.
- [ ] Enumerar consultas e ações permitidas por seção; excluir permissões, exclusão, envio de mensagens e dinheiro.
- [ ] Definir esquema estruturado de proposta e confirmação.
- [ ] Criar conjunto de pedidos corretos, ambíguos e maliciosos para avaliação.
- [ ] Definir taxa mínima de interpretação correta e de rejeição segura.
- [ ] Definir provedor, dados enviados, retenção, custo e fallback sem IA.

#### 12.2 — Criar proposição segura de ações no backend (8 SP)

- **Disciplina:** Engenharia, QA. **Depende de:** 12.1. **Risco:** modelo contornar autorização. **Saída:** proposta sem mutação até confirmação explícita.
- [ ] Criar adaptador de IA com entrada mínima e saída estruturada validada.
- [ ] Resolver contexto apenas das seções que o usuário pode consultar.
- [ ] Validar proposta contra schema e permissões atuais antes de exibir.
- [ ] Separar endpoint/fluxo de proposta do fluxo de confirmação.
- [ ] Revalidar autorização e dados no instante da confirmação, então chamar casos de uso existentes.
- [ ] Testar saída inválida, falha do provedor, revogação e tentativa de alterar permissão.

#### 12.3 — Criar UI de prévia e confirmação (5 SP)

- **Disciplina:** Frontend, QA. **Depende de:** 12.2. **Risco:** confirmação pouco clara. **Saída:** usuário vê exatamente a alteração proposta.
- [ ] Criar entrada de pedido e exibir proposta estruturada com campos afetados.
- [ ] Exigir confirmação explícita antes de persistir.
- [ ] Permitir cancelar e usar formulário comum quando IA falhar.
- [ ] Exibir resultado e auditoria da ação confirmada.

#### 12.4 — Avaliar assistente e liberar de forma controlada (8 SP)

- **Disciplina:** QA, segurança, produto. **Depende de:** 12.3. **Risco:** avaliação insuficiente permitir mutação incorreta. **Saída:** decisão baseada em benchmark e piloto.
- [ ] Rodar benchmark offline de intenções, permissões e saídas ambíguas.
- [ ] Testar adversarialmente vazamento entre workspaces e instrução maliciosa.
- [ ] Medir propostas rejeitadas, correções humanas e falhas em piloto fechado.
- [ ] Confirmar que não há escrita sem confirmação nem ação proibida.
- [ ] Documentar modelo, limites, custo e fallback.

### Fase 13 — Aplicativo móvel opcional

#### 13.1 — Decidir necessidade e escopo móvel (3 SP)

- **Disciplina:** Produto, engenharia. **Depende de:** 7.5. **Risco:** construir segundo cliente sem benefício real. **Saída:** decisão e, se positiva, PRD/roadmap próprio.
- [ ] Medir lacunas do web responsivo no piloto, inclusive avisos e uso fora de casa.
- [ ] Definir plataformas, recursos nativos necessários e tecnologia candidata.
- [ ] Definir sessão, armazenamento seguro e OAuth no cliente móvel mantendo mesma API.
- [ ] Estimar implementação móvel somente após escopo confirmado.

## 4. Sprints sugeridas

**Cadência hipotética:** duas semanas por sprint; semanas do piloto são tempo de observação, não trabalho de 3 SP ocupando toda a capacidade. **Capacidade:** `TBD` em todas as sprints. Os SP abaixo são soma das tasks selecionadas para cada objetivo, **não compromisso de entrega**. Replanejar ao fim de cada sprint; não antecipar frontend de uma feature se o backend correspondente não atingiu seu critério de pronto. Reservar espaço para imprevistos, sobretudo OAuth, Telegram, migrações e VPS.

| Sprint | Objetivo | Tasks principais | SP selecionados | Dependência/risco dominante | Pronto quando |
|---|---|---|---:|---|---|
| S1 | Preparar projetos e banco | 0.1–0.4 | 16 | Decisões operacionais e conexão PostgreSQL | API/React iniciam; migração aplica em banco limpo |
| S2 | Criar checks, worker e convite | 0.5–0.6, 1.1 | 21 | Worker persistente e bootstrap admin | CI roda testes; convite válido cria conta |
| S3 | Fechar backend de acesso | 1.2–1.4 | 21 | MFA, grants e auditoria | Sessão e autorização testadas por papel/seção |
| S4 | Concluir backend de avatar e UI principal de acesso | 1.5–1.7 | 19 | Contrato de acesso deve estar estável antes da UI | Login/TOTP e administração funcionam no web |
| S5 | Validar acesso e iniciar tarefas | 1.8–1.9, 2.1–2.2 | 19 | Tasks 2.1–2.2 dependem da validação 1.9 | Fluxo de acesso aprovado; tarefa única criada via API |
| S6 | Completar backend de tarefas e Telegram | 2.3–2.4 | 16 | Regra do dia 31 e resultado incerto Telegram | Recorrência e aviso testados na API/worker |
| S7 | Entregar tarefas no web | 2.5–2.7 | 18 | Backend de tarefas deve estar pronto | Lista, kanban, recorrência e QA aprovados |
| S8 | Entregar lembretes | 3.1–3.4 | 18 | Reusar base de avisos sem acoplar a tarefa | Lembrete independente funciona ponta a ponta |
| S9 | Definir agenda, criar evento e conectar Google | 4.1–4.3 | 16 | Configuração OAuth externa | Evento interno e conexão Google testados |
| S10 | Sincronizar e mostrar compromissos | 4.4–4.6 | 19 | Sync/retry e duas agendas | Backend completo; calendário/lista web utilizáveis |
| S11 | Validar Google e fechar regras de hábitos | 4.7–4.8, 5.1 | 16 | Revogação Google pode ficar pendente | Agenda aprovada; regras de hábitos aceitas |
| S12 | Completar backend de hábitos | 5.2–5.4 | 19 | Histórico de participantes e sequências | `n/N`, sequência e aviso corretos na API |
| S13 | Entregar hábitos e iniciar dashboard | 5.5–5.6, 6.1 | 21 | Consulta agregada não pode vazar seções | Hábito aprovado; contrato diário autorizado |
| S14 | Entregar dashboard e regressão | 6.2–6.4 | 21 | Calendário/kanban móvel e acesso cruzado | MVP integrado passa QA e medições iniciais |
| S15 | Implantar e preparar operação | 7.1–7.3 | 19 | VPS/HTTPS, backup e worker supervisionado | Deploy, restauração e runbook verificados |
| S16 | Observar piloto, semanas 1–2 | 7.4 | 3 | Falhas reais e ajuste de uso | Incidentes e métricas iniciais registrados |
| S17 | Observar piloto, semanas 3–4 | 7.5 | 3 | Dados suficientes para decisão | Release/ajuste/adiamento decidido com evidência |
| S18 opcional | Decidir aplicativo móvel | 13.1 | 3 | Só existe se piloto indicar necessidade | Escopo próprio aprovado ou hipótese descartada |
| S19 | Entregar anotações e definir metas | 8.1–8.4, 9.1 | 19 | Editor seguro e decisões de progresso | Notas aprovadas; regras de metas fechadas |
| S20 | Entregar metas e especificar finanças | 9.2–9.4, 10.1 | 21 | Progresso e regras financeiras ainda não fechados | Metas aprovadas; PRD financeiro verificável |
| S21 | Criar base financeira | 10.2–10.3 | 13 | Precisão e recorrência monetária | Contas e lançamentos coerentes na API |
| S22 | Criar orçamento e UI financeira | 10.4–10.5 | 16 | Relatórios devem conciliar com lançamentos | Fluxos financeiros web disponíveis |
| S23 | Validar finanças e iniciar voz | 10.6, 11.1–11.2 | 18 | Provedor e retenção de áudio | Finanças aprovadas; transcrição no backend |
| S24 | Entregar voz e definir assistente | 11.3–11.4, 12.1 | 18 | Qualidade da transcrição e benchmark IA | Voz aprovada; limites/avaliação do assistente definidos |
| S25 | Construir e avaliar assistente | 12.2–12.4 | 21 | Ação indevida e dados sensíveis | Nenhuma escrita sem confirmação; benchmark aprovado |

**Dependências dentro da mesma sprint:** executar na ordem dos IDs indicada; se uma task bloqueadora atrasar, mover a dependente para a sprint seguinte. S18 é opcional e pode ocorrer em outra janela após S17. Sprints S19–S25 são previsão distante: reestimar após o MVP e os gates das respectivas fases.

## 5. Cobertura do PRD

| Requisito | Tasks responsáveis |
|---|---|
| RF-01 convite/conta | 1.1, 1.6, 1.9 |
| RF-02 TOTP/sessão/recuperação | 1.2, 1.6, 1.9 |
| RF-03 avatar | 1.5, 1.8, 7.2 |
| RF-04 workspaces/papéis | 1.3, 1.7, 1.9 |
| RF-05 grants/auditoria | 1.3–1.4, 1.7, 6.4 |
| RF-06 tarefas/responsáveis | 2.2, 2.5, 2.7 |
| RF-07 recorrência de tarefas | 2.1, 2.3, 2.6–2.7 |
| RF-08 lembretes | 3.1–3.4 |
| RF-09 compromissos | 4.1–4.2, 4.6, 4.8 |
| RF-10 Google Agenda | 4.3–4.4, 4.7–4.8 |
| RF-11 frequência de hábitos | 5.1–5.2, 5.5–5.6 |
| RF-12 histórico e sequências | 5.3, 5.5–5.6 |
| RF-13 Telegram | 0.6, 2.1, 2.4, 3.2, 4.5, 5.4, 7.2 |
| RF-14 dashboard | 6.1–6.4 |
| RF-15 notas | 8.1–8.4 |
| RF-16 metas | 9.1–9.4 |
| RF-17 finanças | 10.1–10.6 |
| RF-18 voz | 11.1–11.4 |
| RF-19 assistente | 12.1–12.4 |
| Segurança, privacidade, acessibilidade, desempenho | 0.1–0.5, 1.2–1.4, 6.3–6.4, 7.1–7.2, QA das fases futuras |
| Deploy, backup, observabilidade, piloto | 7.1–7.5 |
| Possível app móvel | 13.1; implementação não estimada sem decisão de produto |

## 6. Revisão final do plano

- [x] RF-01–RF-19 mapeados a entregas e QA.
- [x] Backend antecede frontend dentro de cada funcionalidade do MVP.
- [x] Integrações, segurança, auditoria, acessibilidade, deploy, backup, piloto e documentação têm tasks próprias.
- [x] Cada task principal tem objetivo, disciplina, SP, dependências, risco, saída e checklist acionável.
- [x] Sprints seguem dependências e têm objetivo, carga indicativa, risco e critério de pronto.
- [x] Escopo futuro incompleto começa por especificação/avaliação, sem inventar requisitos.
- [ ] Capacidade de sprint e metas de release devem ser calibradas após as primeiras entregas.
- [ ] Gates `TBD` devem ser fechados antes das tasks que dependem deles.
