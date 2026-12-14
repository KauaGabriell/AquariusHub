# Arquitetura — Life Manager

| Campo | Valor |
|---|---|
| Status | Proposta para o MVP |
| Data | 03/12/2026 |
| Fonte de requisitos | [PRD.md](PRD.md), versão 0.1 |
| Decisão principal | Monólito modular com API FastAPI, frontend React e processamento assíncrono persistente |
| Confiança | Alta para o MVP de até cinco usuários; média para escolhas operacionais ainda não medidas na VPS |

## 1. Resumo executivo

**Recomendação:** uma aplicação backend FastAPI organizada por módulos de negócio, uma API autenticada para o React web e um possível aplicativo móvel futuro, PostgreSQL como fonte de verdade e um processo de trabalho separado do servidor HTTP para avisos e sincronização com Google. API e worker compartilham o mesmo código e o mesmo banco; não são microserviços.

Essa escolha atende ao desenvolvimento por funcionalidade, simplifica o deploy na VPS, mantém transações locais para dados e permissões e deixa as integrações externas fora do tempo de resposta da API. A fronteira principal é entre **operações locais consistentes** e **efeitos externos assíncronos**. Não há necessidade demonstrada de Redis, broker, BFF ou banco por módulo no MVP.

**Limitação:** um único backend e um único PostgreSQL concentram disponibilidade e exigem disciplina para manter módulos isolados. Backup, restauração, observabilidade e reinício do worker são requisitos operacionais, não extras.

## 2. Contexto do produto

O produto reúne tarefas, lembretes, compromissos, hábitos e dashboard diário. Há um administrador geral, convidados em workspaces, papéis gerente/leitor por workspace e concessões por seção. Até cinco pessoas são previstas. A interface precisa funcionar no celular e no computador; um aplicativo móvel poderá consumir a mesma API após o MVP.

O dado interno é a fonte de verdade. Telegram entrega avisos. Google Agenda recebe somente compromissos, por usuário conectado e destinatário escolhido; alterações externas não retornam. A entrega prevista é backend e depois frontend de cada funcionalidade. Funcionalidades futuras incluem notas, metas, finanças e IA, sem participação no núcleo técnico do MVP.

## 3. Requisitos que determinam a arquitetura

### Funcionais

- Isolar dados por workspace e seção; admin geral acessa todos; gerente altera seções concedidas; leitor apenas consulta.
- Registrar quem criou, alterou, concluiu ou excluiu registros.
- Preservar ocorrências e histórico de tarefas/lembretes recorrentes e hábitos conjuntos.
- Entregar avisos programados por Telegram com estado verificável.
- Sincronizar compromissos com agendas individuais, tratar revogação, desconexão e reconexão.
- Servir cliente web hoje e cliente móvel potencialmente no futuro sem duplicar regras de negócio.

### Não funcionais

- Segurança e privacidade acima da escala: TOTP obrigatório, sessões revogáveis, tokens externos protegidos e autorização no servidor.
- Avisos e sincronização não podem depender de uma requisição HTTP continuar aberta.
- Tempo de resposta comum proposto pelo PRD: p95 abaixo de 500 ms para até cinco usuários, excluindo serviços externos.
- Meta proposta de avisos: 99% das tentativas elegíveis aceitas pela API do Telegram em até dois minutos, excluídas indisponibilidades externas documentadas. Medição e viabilidade precisam ser validadas na VPS.
- Backup restaurável, logs sem segredos, falhas externas visíveis e interface responsiva.

### Restrições e premissas

- Stack definida: Python, FastAPI, SQLAlchemy, Alembic, React e PostgreSQL.
- Hospedagem na VPS do criador; provedor, recursos e processo de deploy ainda não informados.
- Desenvolvimento presumivelmente por uma pessoa. Se houver equipe maior ou exigência de deploy independente, reavaliar.
- O MVP usa um único banco e domínio de autenticação. Cada módulo possui seus dados e regras, mas participa da mesma unidade de deploy.
- O app móvel é possibilidade futura, sem tecnologia definida. O web responsivo permanece o cliente do MVP.

## 4. Drivers arquiteturais

| Driver | Prioridade | Consequência |
|---|---|---|
| Entrega incremental por funcionalidade | Alta | Módulos com entradas claras e contrato de API estável; backend testável antes da UI |
| Isolamento de dados e permissões | Alta | Verificação central no limite da requisição e também nos casos de uso/consultas; testes de acesso cruzado |
| Consistência do histórico | Alta | Transações locais em PostgreSQL; ocorrências, check-ins e auditoria gravados de forma coerente |
| Avisos e integrações confiáveis | Alta | Trabalho persistente fora da requisição; estados, tentativas e reconciliação |
| Operação simples na VPS | Alta | Uma base de código, um banco, poucos processos; sem broker inicial |
| Manutenção e portfólio | Alta | Fronteiras de módulo explícitas, testes e documentação de decisões |
| Reuso web/móvel | Média | API independente da apresentação; autenticação compatível com dois tipos de cliente |
| Escala | Baixa no MVP | Projetar para até cinco usuários; otimizar após medição |

## 5. Candidatos avaliados

| Candidato | Descrição | Vantagem no contexto | Limite no contexto |
|---|---|---|---|
| **A — Monólito modular + adaptadores nas integrações** | Uma aplicação FastAPI com módulos de negócio, PostgreSQL único e worker do mesmo código | Regras e transações locais; integrações isoladas; deploy proporcional à VPS | Fronteiras dependem de disciplina e testes |
| **B — Monólito em camadas genéricas** | Controllers, serviços e repositórios compartilhados, sem fronteiras de domínio fortes | Início rápido e poucos conceitos | Tarefas, hábitos, autorização e integrações tendem a se misturar com o crescimento |
| **C — Microserviços por funcionalidade** | Serviços, bancos/filas e deploys independentes | Escala e releases independentes quando necessário | Rede, consistência distribuída, observabilidade e custo excessivos para até cinco usuários |

## 6. Matriz de decisão arquitetural

Notas de 1 a 5; célula = **nota × peso = pontos**. Pesos refletem o PRD, não uma preferência geral.

| Critério | Peso | A: modular | B: camadas | C: microserviços |
|---|---:|---:|---:|---:|
| Velocidade de entrega | 5 | 4 × 5 = 20 | 5 × 5 = 25 | 2 × 5 = 10 |
| Manutenção das regras | 5 | 5 × 5 = 25 | 2 × 5 = 10 | 3 × 5 = 15 |
| Simplicidade operacional na VPS | 5 | 4 × 5 = 20 | 5 × 5 = 25 | 1 × 5 = 5 |
| Consistência dos dados | 4 | 5 × 4 = 20 | 5 × 4 = 20 | 2 × 4 = 8 |
| Segurança e isolamento | 5 | 5 × 5 = 25 | 3 × 5 = 15 | 3 × 5 = 15 |
| Evolução das integrações | 4 | 5 × 4 = 20 | 3 × 4 = 12 | 4 × 4 = 16 |
| API reutilizável por web/móvel | 4 | 5 × 4 = 20 | 4 × 4 = 16 | 4 × 4 = 16 |
| Escala prevista e crescimento | 2 | 4 × 2 = 8 | 4 × 2 = 8 | 5 × 2 = 10 |
| Custo proporcional ao projeto | 3 | 4 × 3 = 12 | 5 × 3 = 15 | 1 × 3 = 3 |
| **Total / 185** |  | **170** | **146** | **98** |

**Interpretação.** B permite começar mais rápido, mas o acoplamento provável aumenta o custo quando surgirem recorrência, permissões e Google. C só se justifica com escala, equipes ou deploy independente que o PRD não prevê. A preserva operação simples com melhor separação de regras. **Confiança alta** quanto ao estilo; menor quanto ao executor de jobs e detalhes de deploy, dependentes da VPS e de testes reais. Uma mudança para muitos usuários ou equipes independentes poderia alterar as notas.

## 7. Arquitetura recomendada

```mermaid
flowchart LR
    W[React web] --> P[HTTPS / proxy]
    M[Possível app móvel] --> P
    P --> A[API FastAPI]
    A --> D[(PostgreSQL)]
    J[Worker do mesmo backend] --> D
    J --> T[Telegram Bot API]
    J --> G[Google Calendar API]
    A --> S[Armazenamento de avatar]
```

### Estilo e regras internas

1. **Monólito modular.** Módulos de identidade, workspaces, tarefas, lembretes, compromissos, hábitos, notificações, integrações, dashboard e auditoria vivem na mesma aplicação, com contratos internos explícitos. Um módulo não altera tabelas de outro por atalhos.
2. **Camadas simples dentro de cada módulo.** API valida entrada e saída; serviço/caso de uso aplica regras e permissões; persistência executa consultas e transações. Evitar interfaces e classes abstratas sem uma troca real ou ganho claro de teste.
3. **Portas somente nas fronteiras externas.** Adaptadores para Telegram e Google permitem testar sucesso, falha e reconciliação sem chamadas reais. SQLAlchemy pode ser usado diretamente na persistência do módulo; não exigir uma arquitetura hexagonal completa para CRUD simples.
4. **Sem CQRS ou event sourcing.** Dashboard começa com consultas de leitura no banco principal. Auditoria é registro de mudanças, não fonte para reconstruir todo o estado. Introduzir projeções apenas se consultas medidas exigirem.
5. **API como contrato.** Recursos e erros consistentes, paginação onde necessária, versionamento planejado e documentação OpenAPI. FastAPI publica um esquema OpenAPI automaticamente; manter testes de contrato para os clientes. [Documentação FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/).

### Forma de deploy proposta

Uma VPS serve React estático e API via proxy HTTPS; o backend também roda um worker independente do processo HTTP; PostgreSQL fica acessível apenas onde necessário. Servir web e API sob a mesma origem, por exemplo com caminho `/api`, reduz configuração de CORS no navegador; o app móvel acessaria a API HTTPS. Endereço, serviço de processo, armazenamento de avatar e ferramenta de deploy são decisões operacionais pendentes. O worker é outro **processo** do mesmo produto, não outro serviço de negócio.

## 8. Componentes e fronteiras

| Módulo | Responsabilidade e contrato | Dono dos dados | Dependências permitidas |
|---|---|---|---|
| Identidade | Convite, usuário, username/e-mail, senha, TOTP, códigos de recuperação, sessão, avatar, vínculos externos | Usuário, sessão, fatores, perfil, conexões | Persistência; autorização consultada por outros módulos |
| Workspaces/autorização | Criação pelo admin, participação, papel e concessão por seção | Workspace, membro, grants | Identidade; fornece decisão de acesso |
| Tarefas | Validação, responsáveis, recorrência, ocorrência, conclusão | Tarefa, regra, ocorrência, responsáveis | Autorização; agenda aviso no módulo notificações |
| Lembretes | Registro independente, repetição e ocorrência | Lembrete, regra, ocorrência, destinatários | Autorização; notificações |
| Compromissos | Intervalo, destinatários Google, mudanças e exclusão | Compromisso, seleção de destinatários | Autorização; notificações; solicita sync |
| Hábitos | Frequência, participantes, check-in individual, histórico e sequências | Hábito, participação, marcação | Autorização; notificações |
| Notificações | Determinar aviso devido, destinatário, retry e estado | Jobs de aviso e tentativas | Consulta dados atuais e concessões antes do envio; adaptador Telegram |
| Sincronização Google | Estado desejado por compromisso/usuário, vínculo externo e reconciliação | Jobs e mapeamento de evento externo | Compromissos; identidade/conexão OAuth; adaptador Google |
| Dashboard | Compor visão diária autorizada, sem mutar dados | Nenhum dado primário no MVP | Interfaces de leitura dos módulos e autorização |
| Auditoria | Registro consultável de mutações relevantes | Entradas de auditoria | Recebe contexto de ator e mudanças; nunca tokens/senhas |

**Regra de dependência:** clientes não acessam banco; API e worker usam casos de uso/regras dos módulos. Autorizações são verificadas antes da leitura ou mutação e reaplicadas quando o worker envia dados externos. Uma consulta agregada do dashboard pode combinar tabelas de leitura na mesma base, desde que mantenha filtros de workspace e seção verificáveis; não cria um segundo banco.

## 9. Dados, consistência e migrações

- **Banco:** PostgreSQL único. SQLAlchemy representa entidades e consultas; Alembic versiona esquema. Modelo físico e nomes de tabelas serão definidos por funcionalidade, sem supor endpoints ou classes ainda inexistentes.
- **Transações:** gravar mutação de negócio, auditoria e intenção de trabalho externo na mesma transação quando a operação exigir os três. Responder após commit. Google/Telegram são executados depois; nunca manter transação de banco aberta enquanto espera API externa.
- **Ocorrências:** regra de repetição e ocorrências datadas separadas; histórico não é recalculado como se nunca tivesse existido. Materialização futura deve ser limitada e recuperável após downtime. Fuso padrão `America/Sao_Paulo`; instantes persistidos com noção de fuso.
- **Hábitos:** marcação pertence ao par pessoa/dia previsto dentro do hábito; impedir duplicidade por restrição de banco. Sequência individual e coletiva deriva das marcações e da regra vigente/histórica. Alterar participantes sem reescrever passado requer regra de produto ainda `TBD`.
- **Concessões:** papel e seções pertencem ao vínculo usuário-workspace. Não usar IDs enviados pelo cliente como prova de acesso. Revogação afeta leitura e novas mutações imediatamente após commit; worker consulta concessão atual antes de enviar.
- **Auditoria:** ator, instante, recurso, operação e mudanças permitidas. Sem senha, código TOTP, token de sessão, token OAuth ou conteúdo completo de mensagens por padrão. Retenção e exclusão permanecem `TBD` no PRD.
- **Backup:** incluir banco e arquivos de avatar, se armazenados fora dele. Proteger e testar restauração; definir frequência, retenção, RPO e RTO antes de produção.

## 10. Comunicação e integrações

### API e clientes

React web e possível aplicativo móvel consomem a mesma API de domínio. Ambos recebem apenas dados autorizados; regras não vivem no frontend. O browser pode usar sessão por cookie `HttpOnly`, `Secure` e política `SameSite` adequada, com proteção CSRF se usar cookies para mutações. Um cliente móvel futuro deve guardar credenciais de sessão no armazenamento seguro do sistema operacional. O mecanismo exato do cliente móvel será definido quando existir, mantendo revogação e expiração no servidor. A [OWASP recomenda expiração de sessão aplicada no servidor](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html). Sessão válida não pede novo TOTP; nova autenticação após expiração pede senha e TOTP.

### Trabalho assíncrono

**Proposta inicial:** tabela de jobs no PostgreSQL com tipo, recurso, destinatário, instante devido, estado, tentativas e chave lógica única. Um worker busca jobs devidos, reserva por tempo limitado, executa a chamada externa e grava resultado. Se houver múltiplos workers, bloquear linhas ao reivindicar trabalho; `SKIP LOCKED` é descrito pelo PostgreSQL para tabelas semelhantes a filas, embora produza visão inconsistente e não deva ser usado como consulta geral. [Documentação PostgreSQL](https://www.postgresql.org/docs/current/sql-select.html).

O mecanismo concreto de agendamento e supervisão na VPS será escolhido na implementação. O requisito arquitetural é **persistir o trabalho** e recuperá-lo após reinício; apenas `BackgroundTasks` ligado ao processo da API não é suficiente como base de avisos programados que precisam sobreviver a reinícios. O FastAPI documenta `BackgroundTasks` para trabalho após a resposta e indica ferramentas/processos separados quando o trabalho não precisa compartilhar a memória da requisição. [Documentação FastAPI](https://fastapi.tiangolo.com/tutorial/background-tasks/).

### Telegram

Vínculo do usuário com o chat deve ser comprovado antes do envio. O job calcula destinatário e revalida acesso e conexão ao executar. A chave lógica evita criar dois jobs para a mesma ocorrência/destinatário. Retry ocorre para falhas transitórias, com atraso crescente e limite de tentativas; falha permanente fica visível. **Limite real:** a Bot API retorna mensagem em sucesso, mas não documenta uma chave de idempotência para `sendMessage`; se a rede falhar após o Telegram aceitar a mensagem e antes de o worker gravar sucesso, um retry pode duplicá-la. [Telegram Bot API](https://core.telegram.org/bots/api). Evitar duplicações comuns é possível; prometer exatamente uma entrega em todos os casos não é. O PRD deve escolher explicitamente entre raras duplicações e risco de perder aviso em resultado incerto antes de fixar o critério de release.

### Google Agenda

Cada pessoa conecta sua conta por OAuth; a aplicação guarda token protegido e o vínculo entre compromisso interno, usuário e evento externo. Criador recebe a própria cópia quando conectado; outras pessoas só quando escolhidas e autorizadas na seção. Alteração interna define o estado desejado e gera trabalho de sincronização. Enviar ao Google **após commit**, com ID/mapeamento estável para reconciliar tentativas e evitar cópias duplicadas. A documentação oficial descreve `events.insert`, IDs de evento e atualização. [Google Calendar API](https://developers.google.com/workspace/calendar/api/guides/create-events).

Revogar acesso elimina imediatamente a visibilidade interna e agenda remoção da cópia externa. Se a autorização Google foi removida, a aplicação não consegue garantir exclusão: estado pendente e orientação de reconexão devem ficar visíveis. Não importar eventos nem aceitar edição feita no Google como mudança da fonte interna. Após conexão tardia, reconciliar compromissos futuros destinados ao usuário.

## 11. Segurança e privacidade

- **Autenticação:** senha com hash apropriado, TOTP obrigatório para todos, recuperação por códigos únicos, limites de tentativa e sessões revogáveis. Segredos TOTP criptografados; códigos de recuperação armazenados como verificadores, não em texto claro.
- **Autorização:** verificação por usuário, workspace, seção e operação no servidor. `admin` global não deve ser inferido de papel enviado pelo cliente. Leitor não conclui tarefas nem marca hábitos. Participantes de hábito precisam de permissão de edição.
- **Integrações:** tokens Google, credencial do bot e chaves de criptografia fora do código e dos logs; acesso mínimo necessário; OAuth com proteção de estado/retorno; revogação e falhas visíveis.
- **Entrada e arquivos:** validar campos e intervalos; avatar com tipo/tamanho definidos antes da implementação, armazenamento que não execute conteúdo enviado e URL controlada.
- **Ameaças prioritárias:** acesso por ID de outro workspace, consulta agregada que vaza dados, sessão roubada, convite reutilizado, exposição de token, aviso para usuário revogado e cópia de calendário remanescente.
- **Verificação:** testes automatizados para acesso negado/permitido por papel e seção, inclusive consultas por ID; revisão antes de liberar convidados.

## 12. Observabilidade e operação

| Sinal | Uso |
|---|---|
| Logs estruturados com ID de correlação | Diagnosticar requisição, job e sincronização sem incluir segredos ou conteúdo sensível |
| Métricas da API | Erros, latência p95, sessões negadas e consultas lentas |
| Métricas do worker | Jobs devidos, atraso, tentativas, falhas permanentes e jobs presos |
| Métricas de integração | Avisos aceitos/falhos; Google conectado/desconectado; sincronizações pendentes por idade |
| Health checks | Detectar API, banco e worker indisponíveis; evitar falso positivo quando só API responde |
| Backup/restauração | Registrar último backup válido e ensaio periódico de restauração |

**Deploy proposto:** um processo API, um processo worker, React estático, proxy HTTPS e PostgreSQL na VPS, com reinício supervisionado. Dimensionamento final depende de CPU/RAM, tráfego real e tempo de jobs. Uma fila maior ou lentidão externa pode exigir mais workers; o banco aceita esse passo sem mudar o contrato dos clientes. Não adicionar tracing distribuído completo enquanto uma correlação de requisição/job e métricas básicas bastarem.

## 13. Riscos e mitigação

| Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|
| Módulos passam a alterar tabelas uns dos outros | Alto | Média | Contratos internos, dono dos dados por módulo e revisão de dependências |
| Worker para e avisos atrasam | Alto | Média | Processo supervisionado, jobs persistentes, métrica de atraso e recuperação após reinício |
| Resultado externo incerto duplica Telegram | Médio | Média | Deduplicação interna, retry limitado, medir duplicatas e ajustar política de resultado incerto |
| Google desconectado conserva evento externo após revogação | Médio | Média | Revogar acesso interno, registrar pendência, pedir reconexão e não prometer remoção imediata |
| Permissão aplicada só na UI ou só em um endpoint | Alto | Média | Autorização no servidor em todas as operações e testes de isolamento cruzado |
| Backup incompleto perde avatar ou dados | Alto | Média | Inventário de arquivos, backup conjunto e restauração ensaiada |
| Banco único vira gargalo após crescimento real | Médio | Baixa no MVP | Medir consultas, indexar por padrão de acesso, revisar extração apenas com evidência |

## 14. Alternativas não escolhidas

| Alternativa | Motivo atual | Gatilho para reconsiderar |
|---|---|---|
| Microserviços por seção | Até cinco usuários e uma VPS não justificam custo de rede, deploy e consistência distribuída | Equipes e releases independentes ou escala muito distinta por domínio |
| Monólito com camadas globais genéricas | Menos estrutura inicial, mas regras e consultas de seções tenderiam a se acoplar | Produto ficar restrito a CRUD simples, sem integrações/recorrência — cenário diferente do PRD |
| Broker Redis/RabbitMQ desde o início | Outro serviço para operar sem volume demonstrado | Fila PostgreSQL mostrar gargalo ou requisitos de fan-out/throughput crescerem |
| `BackgroundTasks` como único mecanismo de avisos | Trabalho programado precisa sobreviver a reinício e ser observado | Apenas tarefas não críticas e descartáveis |
| BFF web e API móvel separadas | Duas superfícies aumentam manutenção sem necessidades distintas comprovadas | Clientes exigirem formatos/agregações muito diferentes após uso real |
| CQRS/event sourcing | Dashboard simples e auditoria não exigem projeções separadas nem reconstrução integral por eventos | Leituras/escritas divergirem fortemente ou auditoria demandar replay completo |

## 15. Evolução e pontos de revisão

1. **Agora:** estabelecer identidade/workspaces, contratos de API, migrações, auditoria e base de jobs persistentes. Em cada funcionalidade: backend completo e testado → frontend correspondente → validação integrada.
2. **Durante o MVP:** introduzir tarefas, lembretes, compromissos/Google, hábitos e dashboard nessa ordem. Medir atraso de jobs, latência e consultas; corrigir somente gargalos observados.
3. **Após piloto:** adicionar notas e metas com novos módulos; manter a API como contrato. App móvel, se escolhido, reutiliza domínio e autorização, sem duplicar backend.
4. **Quando rever:** mais usuários que o previsto, equipe maior, necessidade de deploy independente, carga de jobs que afete PostgreSQL, demanda por consultas analíticas pesadas, requisito legal/operacional novo para finanças ou custo de operação acima do limite aceitável.

## 16. Decisões em aberto

1. Política do produto para envio Telegram quando o resultado externo é incerto: priorizar chance de entrega com rara duplicação ou evitar duplicação com chance de aviso perdido. O PRD atual exige aviso único; esse limite externo precisa ser explicitado.
2. Recursos da VPS, ferramenta de deploy/supervisão, armazenamento de avatar e cronograma de backup/restauração.
3. Horários e antecedência dos avisos, regra para dia 31, tratamento de alterações em ocorrências futuras e mudança de participantes de hábitos.
4. Expiração de sessão/convite, proteção CSRF conforme topologia final, política de retenção e exclusão, tamanho/formato de avatar.
5. Metas de p95/disponibilidade e política de retry após medição no piloto.
6. Requisitos do aplicativo móvel e mecanismos próprios de sessão/OAuth quando sua construção for decidida.

**Decisão recomendada para iniciar:** adotar o candidato A e reavaliar apenas pelos gatilhos acima. Nenhuma dessas decisões abertas altera a escolha do monólito modular para o MVP.
