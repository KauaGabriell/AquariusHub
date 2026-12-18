# PRD — Life Manager

## 1. Metadados

| Campo | Valor |
|---|---|
| Produto | Life Manager (nome provisório mostrado no diagrama) |
| Versão do documento | 0.1 |
| Status | Planejamento; decisões-base da task 0.1 fechadas; decisões por feature pendentes |
| Atualização | 03/12/2026 |
| Responsável | Criador do projeto e administrador geral |
| Stakeholders | Administrador; namorada; até três colaboradores convidados |
| Estágio | Conceito → MVP |
| Risco | Médio: dados pessoais, permissões, notificações e integrações externas |
| Criticidade de IA | Nenhuma no MVP; suporte em fase futura |
| Audiência | Produto, engenharia e QA |

**Fontes:** diagramas Excalidraw fornecidos pelo criador e decisões registradas na conversa de planejamento. Requisitos identificados como **proposta** ainda dependem de validação. `TBD` indica decisão aberta.

## 2. Resumo executivo

**Problema.** Tarefas, compromissos, hábitos, metas, anotações e finanças ficam em ferramentas separadas. Isso dificulta acompanhar a rotina e aumenta o risco de esquecer atividades.

**Solução.** Aplicação web para uso pessoal e colaboração com convidados, organizada em workspaces. Cada seção tem acesso definido pelo administrador geral. O MVP reúne tarefas, lembretes, compromissos, hábitos e visão diária, com avisos pelo Telegram e exportação de compromissos para o Google Agenda dos usuários conectados.

**Resultado esperado.** Concentrar planejamento cotidiano; lembrar os usuários de eventos no horário configurado; permitir acompanhamento individual e conjunto de hábitos; consultar o dia em celular e computador; reduzir dependência de outras ferramentas. Metas quantitativas propostas constam na seção 10.

## 3. Contexto e estratégia

- Uso inicial: criador e namorada; limite previsto de cinco pessoas no sistema.
- Acesso: apenas administrador geral e pessoas convidadas por ele; sem cadastro público.
- Hospedagem: VPS e domínio já disponíveis; banco PostgreSQL na VPS.
- Stack definida: Python, FastAPI, SQLAlchemy, Alembic e frontend React.
- Entrega: completar backend de uma funcionalidade antes de implementar o frontend correspondente.
- Uso: celular e computador desde o MVP, com interface responsiva.
- Um aplicativo móvel poderá ser criado após o MVP e consumirá a mesma API do frontend web; tecnologia e prazo ainda não definidos.
- Fuso padrão: horário de Brasília, `America/Sao_Paulo`. Outros fusos por usuário: `TBD`.
- Objetivo secundário: projeto pessoal de portfólio, com documentação e testes capazes de demonstrar decisões técnicas.

### Definições

- **Workspace:** espaço que agrupa dados e membros. O administrador geral acessa todos; colaboradores recebem acesso por workspace e seção.
- **Seção:** área funcional, como tarefas ou hábitos. A concessão de seção determina visibilidade dentro do sistema.
- **Gerente:** pode criar, editar, concluir e excluir registros das seções concedidas em seu workspace; suas ações são auditadas.
- **Leitor:** visualiza registros das seções concedidas; não modifica nem marca cumprimento.
- **Participante de hábito:** pessoa autorizada a registrar o próprio cumprimento; precisa ter permissão de edição na seção. Outros membros com leitura podem observar o progresso.
- **Destinatário de calendário:** membro escolhido para receber uma cópia do compromisso em seu Google Agenda. Essa escolha não altera a visibilidade do compromisso dentro do sistema.
- **Ocorrência:** instância datada de uma tarefa, lembrete ou hábito recorrente. Seu estado não se mistura ao de outras datas.

## 4. Usuários e necessidades

| Persona | Objetivo e uso | Dor atual | Resultado esperado |
|---|---|---|---|
| Administrador geral | Organizar vida própria e colaboração diária | Informações dispersas; esquecimentos; controle de acesso manual | Visão central, avisos e controle de todos os workspaces |
| Gerente convidado | Organizar itens e hábitos conjuntos nas seções liberadas | Falta de coordenação e histórico compartilhado | Editar itens autorizados e acompanhar contribuições de cada pessoa |
| Leitor convidado | Consultar informações autorizadas | Falta de visibilidade do planejamento conjunto | Ver dados atuais sem poder alterá-los |

**Job principal:** quando planejo meu dia, quero ver compromissos, tarefas e hábitos num lugar e receber avisos para não esquecê-los.

## 5. Escopo e fluxos

### MVP

1. Acesso por convite, login com username ou e-mail e senha, segundo fator TOTP, sessão, recuperação com códigos de uso único e perfil com avatar.
2. Administração geral de workspaces, membros, papéis e seções concedidas; auditoria.
3. Tarefas avulsas ou recorrentes, com responsáveis opcionais.
4. Lembretes independentes, avulsos ou recorrentes.
5. Compromissos com data/hora de início e fim; opção de enviar a destinatários escolhidos no Google Agenda.
6. Hábitos individuais ou conjuntos, com frequência, marcações individuais, histórico e sequências.
7. Avisos únicos pelo Telegram para tarefas, lembretes, hábitos e compromissos.
8. Dashboard diário com filtro “meus”/workspace; tarefas em lista e kanban, hábitos em checklist, compromissos em calendário e lista.

### Fluxos de ponta a ponta e critérios de aceite

| Fluxo | Critério de aceite verificável |
|---|---|
| Convite e acesso | Apenas administrador cria workspace/convite e concede papel + seções. Convidado aceita convite válido, define credenciais e TOTP antes de entrar. Convite inválido ou reutilizado não concede acesso. Sessão válida mantém login; após expiração, novo login exige senha e TOTP ou código de recuperação. |
| Permissões | Admin vê todos os workspaces e registros. Gerente altera somente seções concedidas no workspace correspondente. Leitor apenas consulta. Usuário sem seção não recebe dados nem por API nem pelo dashboard. Revogação tem efeito no próximo acesso à API e encerra avisos futuros daquele conteúdo. |
| Tarefa | Criador informa nome, prazo com data/hora, prioridade e descrição; pode selecionar vários responsáveis. Sem responsáveis, o criador recebe o aviso. Uma tarefa recorrente diária, semanal ou mensal gera ocorrências independentes; a anterior vencida permanece pendente. Cada conclusão fica no histórico e na auditoria. |
| Lembrete | Criador registra título, data/hora, descrição opcional e repetição opcional. O lembrete não depende de tarefa ou compromisso. Um aviso é enviado por ocorrência e destinatário; se não houver destinatário, vai ao criador. |
| Compromisso | Título, início e fim com hora são registrados; fim deve ser posterior ao início. Todos com acesso à seção o veem no sistema. Opção “enviar para outros” começa desmarcada; quando marcada, permite escolher membros com acesso. O compromisso é enviado ao calendário do criador e dos escolhidos que conectaram Google. Alterações e exclusões são refletidas nessas cópias. |
| Google desconectado | Compromisso continua disponível no sistema. Quando a pessoa conecta Google, compromissos futuros destinados a ela são enviados. Mudanças feitas diretamente no Google não retornam ao sistema. Revogação remove a cópia externa quando a autorização permite; falha fica registrada como sincronização pendente. |
| Hábito individual | Criador define frequência diária ou dias da semana e participantes. Cada participante marca apenas o próprio cumprimento em cada dia previsto. Histórico e sequência individual usam apenas dias previstos. |
| Hábito conjunto | Tela mostra cumprimento por participante e total, por exemplo `1/2`. Dia conjunto é concluído quando todos os participantes previstos cumprem. Sequência conjunta avança apenas em dias previstos concluídos por todos. Leitor observa, sem marcar. |
| Telegram | Cada usuário conecta seu próprio Telegram. Aviso é enviado uma vez por ocorrência/destinatário, no horário configurado; erro transitório é registrado e pode ser tentado novamente sem duplicar aviso. Nenhuma pessoa sem acesso recebe novo aviso. |
| Dashboard | Filtro “meus” mostra tarefas/lembretes atribuídos ao usuário ou criados por ele sem destinatário, hábitos dos quais participa e compromissos que criou ou recebeu no calendário. Filtro workspace mostra itens das seções concedidas naquele workspace. Lista diária respeita o fuso e as permissões. Visões previstas: lista/kanban de tarefas, checklist de hábitos, lista/calendário de compromissos. Lembretes do dia também aparecem na lista diária. |
| Auditoria | Criação, alteração, exclusão e conclusão registram ator, data/hora e campos modificados, sem armazenar senhas, códigos TOTP ou tokens. Admin pode consultar histórico de mudanças dos registros. |

### Histórias de usuário

- Como administrador, quero criar workspaces e convites, para separar minha área pessoal da compartilhada.
- Como administrador, quero conceder seções por workspace, para limitar o que colaboradores podem ver e alterar.
- Como gerente, quero registrar tarefas e responsáveis, para acompanhar o trabalho conjunto.
- Como usuário, quero registrar um lembrete isolado, para lembrar de algo sem criar tarefa fictícia.
- Como usuário, quero um compromisso no meu Google Agenda, para consultá-lo junto dos eventos existentes.
- Como participante, quero marcar meu hábito e ver a marcação da outra pessoa, para acompanhar a rotina conjunta.
- Como usuário, quero consultar meu dia e o workspace, para planejar a rotina com poucos passos.

### Fora do MVP

- Anotações, metas, finanças e IA.
- Sincronização bidirecional ou importação do Google Agenda.
- Compartilhamento com público geral; cadastro livre; aplicativo móvel nativo.
- Exportação manual de dados por JSON/CSV.
- Envio de alertas repetidos para a mesma ocorrência vencida.
- Agenda de tarefas ou hábitos no Google; apenas compromissos são sincronizados.

## 6. Requisitos funcionais

Prioridade **Must** significa requisito do MVP; **Future** significa fase posterior. IDs servem para rastreio, não definem endpoints.

| ID | Requisito | Prioridade | Aceite principal |
|---|---|---|---|
| RF-01 | Convite restrito ao admin; criação e autenticação de contas | Must | Cadastro público rejeitado; convite válido usado uma vez; username e e-mail únicos; login aceita username ou e-mail |
| RF-02 | TOTP obrigatório para todos, sessão e códigos de recuperação | Must | Sessão expirada exige novo login com segundo fator; código de recuperação não reutilizável |
| RF-03 | Perfil e avatar | Must | Usuário envia, substitui e visualiza avatar; arquivo inválido é rejeitado |
| RF-04 | Workspaces, membros e papéis por workspace | Must | Admin cria e configura; convidado só acessa workspaces aos quais pertence |
| RF-05 | Permissões por seção e auditoria | Must | API e interface aplicam mesmas regras; alterações deixam trilha consultável pelo admin |
| RF-06 | Tarefas com nome, prazo, prioridade, descrição e responsáveis opcionais | Must | Criar, consultar, alterar, concluir e excluir conforme permissão |
| RF-07 | Recorrência diária, semanal e mensal de tarefas | Must | Ocorrências e estados independentes; atraso não elimina ocorrência seguinte |
| RF-08 | Lembretes independentes e recorrentes | Must | Criar, consultar, alterar e excluir; aviso único por ocorrência/destinatário |
| RF-09 | Compromissos com início e fim | Must | Intervalo válido; consulta em lista e calendário |
| RF-10 | Envio unidirecional de compromissos ao Google | Must | Cópias criadas/atualizadas/removidas por destinatário conectado; falhas visíveis |
| RF-11 | Hábitos com frequência diária ou dias da semana | Must | Dias previstos identificáveis e marcação individual por participante |
| RF-12 | Histórico, sequência individual e conjunta dos hábitos | Must | Histórico preservado; `n/N` visível; sequência calculada só em dias previstos |
| RF-13 | Telegram por usuário para avisos | Must | Um aviso por destinatário/ocorrência; falhas registradas, sem duplicidade |
| RF-14 | Dashboard diário responsivo | Must | Filtros “meus” e workspace; lista e kanban de tarefas, checklist de hábitos, calendário e lista de compromissos, lembretes do dia |
| RF-15 | Pastas e notas com editor de texto formatado | Future | Criar pastas/notas e aplicar formatações comuns; detalhes de anexos/busca `TBD` |
| RF-16 | Metas por contagem, valor, hábitos vinculados e marcos | Future | Registrar tipo, progresso e marcos; cálculo do progresso `TBD` |
| RF-17 | Finanças: receitas, despesas, contas, categorias, orçamento, recorrência e relatórios | Future | Fluxos e regras financeiras detalhados em especificação da fase |
| RF-18 | Transcrição de voz para texto | Future | Usuário recebe texto para revisar; nada é criado automaticamente |
| RF-19 | Assistente que cria/altera registros | Future | Toda ação é mostrada para confirmação humana antes de persistir |

## 7. Arquitetura, integrações e dados

### Direção técnica

**Proposta:** monólito modular em FastAPI, com módulos de identidade/acesso, workspaces, tarefas, lembretes, compromissos, hábitos, notificações, integrações, dashboard e auditoria. A API autenticada atende o frontend React e poderá atender um futuro aplicativo móvel, com as mesmas regras de domínio e autorização. A forma de manter credenciais e sessão em cada cliente será definida na implementação sem duplicar o backend. PostgreSQL é a fonte de verdade; SQLAlchemy mapeia persistência; Alembic versiona mudanças de esquema. Processamento de avisos e sincronização externa roda fora da requisição HTTP, com estado persistente e tentativas controladas. Para até cinco usuários, evitar serviços separados sem necessidade medida. Tecnologia concreta do executor/agendador: `TBD` após validação do ambiente da VPS.

| Módulo | Responsabilidade | Entrada/saída esperada | Fronteira testável |
|---|---|---|---|
| Identidade e acesso | Convites, sessões, TOTP, perfil, permissões | Credenciais, convite, contexto de usuário → sessão/permissão | Acesso negado/permitido por papel, workspace e seção |
| Planejamento | Tarefas, ocorrências, lembretes e compromissos | Dados validados → registros e estados | Regras de recorrência e intervalos |
| Hábitos | Frequências, participantes e check-ins | Dia previsto + participante → cumprimento/sequência | Progresso individual e conjunto |
| Notificações | Calcular destinatários, agendar, registrar envio | Ocorrência + preferências → tentativa/resultado | Aviso único, falha e retry |
| Google Agenda | Consentimento e cópias de compromissos | Compromisso + destinatários → evento/estado de sync | Criação, atualização, revogação e reconciliação |
| Dashboard | Agregar dados autorizados do dia | Usuário + filtro + data → visão diária | Isolamento de workspace/seção |
| Auditoria | Registrar alterações relevantes | Ator + ação + diferenças → evento auditável | Histórico completo sem segredos |

### Integrações

- **E-mail transacional — Resend:** enviar links de convite ao destinatário pela API. O plano Free inclui 3.000 e-mails por mês, com limite de 100 por dia. A escolha atende ao volume previsto do MVP e oferece SDK Python. O envio em produção exige domínio próprio verificado via DNS. Guardar a chave da API em variável de ambiente e evitar tokens de convite nos logs. Falhas de envio devem ser registradas sem expor o link. [Preços](https://resend.com/pricing) e [domínios verificados](https://resend.com/docs/dashboard/domains/introduction).
- **Google Agenda:** cada usuário concede autorização à própria conta; pedir apenas permissões necessárias. O sistema cria cópias dos compromissos por destinatário e registra o vínculo com os eventos externos. O sistema é a fonte de verdade. Desconexão ou revogação externa pode impedir remoção de cópias já criadas; a UI deve mostrar pendência e orientar reconexão. Escopos e fluxo OAuth devem seguir a [documentação oficial do Google](https://developers.google.com/workspace/calendar/api/auth).
- **Telegram:** cada usuário vincula seu chat ao sistema; o bot envia avisos destinados a essa pessoa. Identidade do chat e autorização de vínculo devem ser verificadas antes de ativar envio. Texto do aviso deve evitar exposição desnecessária de dados pessoais.
- **Hospedagem:** VPS existente com HTTPS e processo de backup/restauração. Provedor, método de deploy e monitoramento: `TBD`.

### Entidades conceituais

| Entidade | Dados/relações essenciais |
|---|---|
| Usuário | Username e e-mail únicos, credenciais protegidas, estado de TOTP, avatar, fuso, vínculos Google/Telegram |
| Workspace e participação | Workspace, membro, papel, seções liberadas e estado de acesso |
| Tarefa | Workspace, criador, nome, descrição, prioridade, prazo, regra de repetição, responsáveis, ocorrências e estado |
| Lembrete | Workspace, criador, título, descrição, horário, regra de repetição, destinatários e ocorrências |
| Compromisso | Workspace, criador, título, início, fim, destinatários de calendário, estado de sincronização por usuário |
| Hábito | Workspace, criador, nome, frequência, participantes, marcação por pessoa e dia previsto |
| Notificação | Tipo/origem, ocorrência, destinatário, horário, canal, estado e tentativas |
| Auditoria | Ator, workspace, recurso, operação, data/hora e mudanças permitidas |

O esquema exato, chaves, índices e endpoints serão definidos na implementação. Restringir duplicidade de marcação ao par participante/dia previsto. Persistir instantes com fuso e calcular dias de hábito em `America/Sao_Paulo` por padrão; o [PostgreSQL documenta tipos com fuso e nomes IANA](https://www.postgresql.org/docs/current/datatype-datetime.html). Dados históricos de conclusões e auditoria não devem desaparecer ao editar uma regra de recorrência; política de exclusão e retenção: `TBD`.

## 8. Requisitos não funcionais

### Decisões transversais fechadas — task 0.1

| Tema | Decisão |
|---|---|
| Sessão | Sessão expira após 7 dias sem uso, com limite absoluto de 30 dias. Logout revoga a sessão atual; troca de senha ou revogação administrativa encerra as sessões afetadas imediatamente. |
| Convite | Uso único e validade de 7 dias. Admin pode revogar. Novo convite para o mesmo destinatário e workspace invalida o anterior. |
| Avatar | Aceitar JPEG, PNG e WebP, até 5 MB por envio; reprocessar para WebP 512×512. Guardar somente a versão atual em volume persistente da VPS, fora da área pública. Remoção/troca exclui o arquivo ativo; cópias de backup seguem a retenção de backup. |
| Backup e restauração | Backup automático diário, criptografado e fora da VPS, incluindo PostgreSQL e avatares. Reter 7 cópias diárias e 4 semanais. RPO inicial: até 24 horas. RTO inicial: até 12 horas. Testar restauração completa antes da produção e mensalmente para validar a capacidade operacional. |
| Decisões adiadas por feature | F2: horário/antecedência e silêncio dos avisos, prioridade/status, recorrência no dia 31, edição de série/ocorrência, responsáveis e retry do Telegram em resultado incerto. F3: frequências e semântica de edição/exclusão da recorrência de lembretes, com deduplicação/retry. F4: horário de avisos de compromissos, efeitos de edição/exclusão, falhas de remoção no Google e reconciliação após conexão tardia. F5: dias/horários previstos, ausência, vigência de participantes e edição da frequência sem reescrever histórico. |

| Área | Requisito e verificação |
|---|---|
| Segurança | HTTPS; senhas com hash adequado; segredos TOTP e tokens externos protegidos; limitação de tentativas de login e TOTP; autorização no servidor em toda leitura e escrita; sem segredos nos logs. Recuperação deve ser tão protegida quanto login, conforme orientação da [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html). |
| Privacidade | Isolar workspaces e seções em API, buscas, dashboard, mensagens e integrações. Não enviar dados financeiros ao Telegram ou IA sem decisão explícita na fase correspondente. |
| Confiabilidade | Proposta: ao menos 99% das tentativas de aviso elegíveis aceitas pela API do Telegram em até 2 minutos do horário programado, excluindo indisponibilidade externa documentada. Persistir estado para retry sem duplicação. Entrega ao dispositivo não pode ser garantida pela aplicação. |
| Desempenho | Proposta: p95 de consultas e gravações comuns abaixo de 500 ms na VPS para até cinco usuários, excluindo chamadas externas; medir antes do release. |
| Disponibilidade | Proposta: aplicação acessível em 99% do mês, excluindo manutenção anunciada; monitorar e registrar falhas. Meta final `TBD` conforme VPS. |
| Backup | Aplicar frequência, retenção, criptografia, RPO e RTO definidos nas decisões da task 0.1; testar restauração antes da produção e mensalmente. Exportação manual pelo usuário fica fora do MVP. |
| Acessibilidade | Operável por teclado; rótulos de campos; contraste e estados de foco verificáveis; visualizações de calendário/kanban com alternativa em lista. Referência de conformidade: WCAG 2.2 AA como proposta. |
| Responsividade | Fluxos principais usáveis em largura móvel e desktop, sem perda de ações essenciais. |
| Observabilidade | Logs estruturados sem segredos; contadores de avisos aceitos/falhos, sincronizações pendentes, erros de API e falhas de login; correlação por evento sem expor conteúdo sensível. |
| Localização | Interface em português do Brasil; datas e horas em horário de Brasília por padrão; armazenamento de instantes com fuso. |

## 9. IA e voz — fases futuras

**Transcrição inicial.** Usuário envia áudio e recebe texto editável. Não há criação automática de tarefa, lembrete ou compromisso. Provedor, retenção de áudio, custo e avaliação de qualidade: `TBD` antes da fase.

**Assistente posterior.** Poderá consultar e propor criação/alteração de registros apenas dentro das permissões do usuário. Toda mudança deve exibir prévia estruturada e exigir confirmação explícita. Nunca altera permissões, apaga dados, envia mensagens ou movimenta dinheiro autonomamente. Saída inválida, baixa confiança ou provedor indisponível → nenhuma gravação; usuário continua usando formulários normais. Antes de liberar, definir conjunto de casos de avaliação, taxa mínima de interpretação correta, taxa de ações rejeitadas, monitoramento e política de envio/retenção de dados pessoais. IA não é dependência do MVP.

## 10. Sucesso e release

As metas numéricas abaixo são **propostas para validar no piloto**, não compromissos confirmados pelo criador.

| Tipo | Medida proposta | Como medir |
|---|---|---|
| Produto | Admin consulta dashboard em pelo menos 5 dias por semana durante 4 semanas | Eventos de uso agregados, sem conteúdo pessoal |
| Produto | Admin e namorada conseguem planejar e consultar rotina no sistema por 4 semanas sem recorrer a outra ferramenta para os fluxos cobertos pelo MVP | Relato semanal dos dois usuários; registrar lacunas |
| Produto | Nenhum compromisso perdido por falta de registro/aviso no piloto de 4 semanas | Registro manual de incidentes, distinguindo falha de sistema e item não cadastrado |
| Usabilidade | Criar tarefa, lembrete, compromisso ou hábito em até 60 segundos nos fluxos comuns | Sessão observada com os dois usuários |
| Técnica | Entrega de avisos e p95 dentro das metas da seção 8 | Métricas de serviço e testes na VPS |
| Qualidade | Zero acesso indevido entre workspaces/seções e zero duplicação de aviso em cenários testados | Testes automatizados e verificação manual |

**Critérios de release do MVP:** todos os fluxos Must testados; autenticação e permissões revisadas; restauração de backup exercitada; sincronização Google/Telegram testada com pelo menos duas contas; fluxo de revogação testado; dashboard móvel e desktop verificados; falhas externas visíveis e sem perda silenciosa de dados; métricas propostas revisadas antes de liberar a outros convidados.

## 11. Estratégia de testes

- **Regras de domínio:** recorrência diária/semanal/mensal, fim de mês, fuso, atraso, aviso único, cálculo de sequência individual/conjunta, mudança de participantes e validação de intervalos.
- **Integração com banco:** migrações Alembic para cima e restauração em ambiente de teste; isolamento por workspace/seção; integridade de responsáveis e marcações; auditoria.
- **API/contrato:** autenticação, sessão expirada, recuperação, papel admin/gerente/leitor, convite inválido, ações negadas e dados filtrados. Cobrir acesso por ID de outro workspace.
- **Integrações externas:** respostas de sucesso, falha temporária, token revogado, duplicação de tentativa, reconexão e backfill de compromissos futuros. Usar mocks/ambiente de teste e ao menos um fluxo real controlado antes de release.
- **Ponta a ponta:** admin convida gerente; concede seção; cria item; destinatários recebem aviso e evento; revoga acesso; conteúdo desaparece da API e aviso futuro cessa. Testar duas pessoas marcando o mesmo hábito em ordem diferente.
- **Interface:** celular e desktop; teclado; alternativas em lista; estados vazios/erro/carregamento; avatar inválido.
- **Operação:** falha/reinício do executor entre agendamento e envio, backup/restauração, logs sem segredos e recuperação de sincronizações pendentes.

## 12. Riscos, premissas e dependências

| Risco | Impacto | Probabilidade | Mitigação | Responsável |
|---|---|---|---|---|
| Google desconectado impede apagar cópia externa após revogação | Médio | Média | Remover acesso interno imediatamente; marcar pendência e orientar reconexão; não prometer exclusão externa instantânea | Engenharia/admin |
| Aviso duplicado ou perdido por falha/reinício | Alto | Média | Estado persistente, deduplicação por ocorrência/destinatário e testes de recuperação | Engenharia |
| Leitor ser escolhido como participante de hábito sem poder marcar | Médio | Média | Interface limita participantes a pessoas com edição na seção; validação na API | Produto/engenharia |
| Compromissos privados expostos em calendário/Telegram de destinatário indevido | Alto | Baixa | Seleção explícita, checagem de acesso antes do envio e auditoria | Engenharia/admin |
| Perda de dados na VPS | Alto | Média | Backup automático, restauração ensaiada e monitoramento | Admin/engenharia |
| Escopo futuro de finanças e IA crescer antes do MVP | Médio | Alta | Manter fases separadas; especificar riscos/dados dessas fases antes de implementá-las | Produto |

**Premissas:** o admin geral é uma única conta; cada convidado pode pertencer a mais de um workspace; dados de uma seção são visíveis a todos com acesso a ela; itens sem responsável avisam o criador; criador recebe seu compromisso no Google se estiver conectado; participantes de hábitos possuem permissão de edição. Essas premissas foram inferidas de decisões da conversa quando não explicitadas por completo.

**Dependências:** VPS/HTTPS/PostgreSQL; bot do Telegram; projeto Google Cloud, OAuth e Calendar API; contas Google de quem quiser receber eventos; app autenticador para cada usuário; navegador em celular/computador.

## 13. Roadmap por fases

Cada linha do MVP termina com backend funcional e testado, seguido de frontend correspondente e validação integrada. Dependências técnicas transversais podem ser preparadas antes da primeira funcionalidade.

| Ordem | Fase/entrega | Escopo | Saída verificável |
|---|---|---|---|
| 1 | Acesso e workspaces | Convites, TOTP, sessão, avatar, papéis, seções e auditoria | Dois usuários com permissões diferentes acessam apenas dados autorizados |
| 2 | Tarefas | CRUD, responsáveis, recorrência, estados e avisos Telegram | Tarefa única/recorrente concluída e avisada sem duplicação |
| 3 | Lembretes | CRUD, repetição e avisos | Lembrete independente enviado uma vez por ocorrência |
| 4 | Compromissos | CRUD, calendário e Google unidirecional | Duas agendas recebem evento escolhido; edição/revogação sincroniza |
| 5 | Hábitos | Frequência, participantes, histórico, sequências e avisos | Dois usuários marcam o mesmo dia; progresso `2/2` e histórico corretos |
| 6 | Dashboard e piloto MVP | Filtros e visualizações responsivas; hardening operacional | Piloto de quatro semanas com métricas e incidentes registrados |
| 7 | Pós-MVP | Anotações em pastas; metas | Requisitos detalhados e aceitos antes do desenvolvimento |
| 8 | Futuro | Finanças; transcrição de voz; assistente | Especificações próprias de dados, privacidade e qualidade antes da entrega |
| A definir | Possível aplicativo móvel | Cliente da mesma API, sem duplicar regras de negócio | Necessidade validada após uso do MVP web responsivo |

## 14. Decisões abertas (`TBD`)

1. Antecedência e horário padrão de avisos por tipo de item; opção de ajuste por usuário ou item; horários silenciosos.
2. Política para tarefa/lembrete mensal em datas inexistentes no mês seguinte (por exemplo, dia 31).
3. Campos finais de prioridade, status de tarefa, descrição/local de compromisso e regras de edição de ocorrências já geradas.
4. Semântica de responsável e destinatário em itens editados ou quando um membro sai do workspace; histórico de hábitos ao mudar participantes.
5. Comportamento de sessões em múltiplos dispositivos.
6. Retenção de auditoria e exclusão de conta/workspace.
7. Executor de jobs, deploy, monitoramento e destino do backup externo, conforme infraestrutura real da VPS.
8. Metas numéricas propostas de sucesso, desempenho e disponibilidade após observar a VPS e o piloto.
9. Detalhes funcionais de notas (anexos, busca), metas (cálculo de progresso), finanças e IA nas fases correspondentes.
10. Suporte a fusos por usuário além do padrão Brasília.

## 15. Checklist final

- [x] Problema, público, MVP, fases futuras e fora de escopo separados.
- [x] Fluxos críticos com critérios verificáveis e permissões explícitas.
- [x] Arquitetura de alto nível, dados, integrações, auditoria e riscos registrados.
- [x] Testes de domínio, API, integrações, UI, segurança e operação previstos.
- [x] Métricas e critérios de release propostos; decisões não confirmadas marcadas.
- [x] IA delimitada como fase futura com confirmação humana obrigatória.
- [ ] Validar `TBD`s operacionais antes de implementar cada funcionalidade afetada.
