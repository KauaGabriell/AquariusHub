# DER lógico — Life Manager

| Campo | Valor |
|---|---|
| Status | Proposta para discussão; não é esquema físico nem migração Alembic |
| Atualização | 18/12/2026 |
| Fontes | [PRD.md](PRD.md), [ARQUITETURA.md](ARQUITETURA.md) e [PRD-TASK-ROADMAP.md](PRD-TASK-ROADMAP.md) |
| Banco previsto | PostgreSQL |

Os três primeiros diagramas representam **o mesmo modelo do MVP**, dividido para facilitar leitura. `USUARIO`, `WORKSPACE` e outras entidades repetidas são a **mesma tabela lógica** em todos os blocos. `PK` = chave primária; `FK` = chave estrangeira; `UK` = unicidade. `o{` = zero ou muitos; `||` = exatamente um; `o|` = zero ou um. Os atributos indicam dados essenciais, não todas as colunas finais. [Notação Mermaid ER](https://mermaid.js.org/syntax/entityRelationshipDiagram.html).

## 1. Identidade, workspaces e permissões — MVP

```mermaid
erDiagram
    USUARIO ||--o{ SESSAO : possui
    USUARIO ||--o{ CODIGO_RECUPERACAO : possui
    USUARIO ||--o{ WORKSPACE : cria
    USUARIO ||--o{ MEMBRO_WORKSPACE : participa
    WORKSPACE ||--o{ MEMBRO_WORKSPACE : contem
    MEMBRO_WORKSPACE ||--o{ ACESSO_SECAO : recebe
    USUARIO ||--o{ CONVITE : emite
    USUARIO o|--o{ CONVITE : aceita
    WORKSPACE ||--o{ CONVITE : recebe
    CONVITE ||--o{ CONVITE_SECAO : concede
    USUARIO ||--o| CONEXAO_GOOGLE : conecta
    USUARIO ||--o| CONEXAO_TELEGRAM : conecta
    WORKSPACE ||--o{ AUDITORIA : registra
    USUARIO ||--o{ AUDITORIA : executa

    USUARIO {
        uuid id PK
        string email UK
        string username UK
        string senha_hash
        string totp_segredo_cifrado
        string avatar_chave
        string fuso
        boolean admin_geral
    }
    SESSAO {
        uuid id PK
        uuid usuario_id FK
        string verificador_hash
        datetime expira_em
        datetime revogada_em
    }
    CODIGO_RECUPERACAO {
        uuid id PK
        uuid usuario_id FK
        string codigo_hash
        datetime usado_em
    }
    WORKSPACE {
        uuid id PK
        uuid criado_por_id FK
        string nome
    }
    MEMBRO_WORKSPACE {
        uuid id PK
        uuid workspace_id FK
        uuid usuario_id FK
        string papel
        boolean ativo
    }
    ACESSO_SECAO {
        uuid id PK
        uuid membro_id FK
        string secao
    }
    CONVITE {
        uuid id PK
        uuid workspace_id FK
        uuid emitido_por_id FK
        uuid aceito_por_id FK
        string email
        string token_hash UK
        string papel
        datetime criado_em
        datetime expira_em
        datetime usado_em
        datetime revogado_em
    }
    CONVITE_SECAO {
        uuid convite_id PK, FK
        string secao PK
    }
    CONEXAO_GOOGLE {
        uuid usuario_id PK, FK
        string token_cifrado
        string estado
    }
    CONEXAO_TELEGRAM {
        uuid usuario_id PK, FK
        string chat_id
        string estado
    }
    AUDITORIA {
        uuid id PK
        uuid workspace_id FK
        uuid ator_id FK
        string recurso_tipo
        uuid recurso_id
        string acao
        datetime ocorrido_em
    }
```

**Leitura:** `MEMBRO_WORKSPACE` representa usuário em um workspace e carrega `gerente` ou `leitor`. `ACESSO_SECAO` determina quais módulos ele pode ver; o papel determina se pode editar. O `admin_geral` tem acesso a todos os workspaces por regra de autorização, mesmo que uma participação não exista. Ao agir como participante de hábito, deve existir vínculo de membro para manter histórico claro. Convite carrega o e-mail do destinatário, o papel e as seções iniciais; o destinatário pode ainda não ter conta. `aceito_por_id`, `usado_em` e `revogado_em` são opcionais. No aceite, o sistema registra o usuário e o instante de uso e cria ou atualiza a participação. Um novo convite para o mesmo e-mail e workspace invalida o anterior, conforme o PRD. `AUDITORIA.recurso_tipo/recurso_id` é referência lógica a diferentes entidades, não FK única possível.

## 2. Tarefas, lembretes, compromissos e hábitos — MVP

```mermaid
erDiagram
    WORKSPACE ||--o{ TAREFA : contem
    USUARIO ||--o{ TAREFA : cria
    TAREFA ||--o{ TAREFA_RESPONSAVEL : atribui
    USUARIO ||--o{ TAREFA_RESPONSAVEL : assume
    TAREFA ||--o{ TAREFA_OCORRENCIA : gera

    WORKSPACE ||--o{ LEMBRETE : contem
    USUARIO ||--o{ LEMBRETE : cria
    LEMBRETE ||--o{ LEMBRETE_DESTINATARIO : direciona
    USUARIO ||--o{ LEMBRETE_DESTINATARIO : recebe
    LEMBRETE ||--o{ LEMBRETE_OCORRENCIA : gera

    WORKSPACE ||--o{ COMPROMISSO : contem
    USUARIO ||--o{ COMPROMISSO : cria
    COMPROMISSO ||--|{ COMPROMISSO_AGENDA : seleciona
    USUARIO ||--o{ COMPROMISSO_AGENDA : recebe

    WORKSPACE ||--o{ HABITO : contem
    USUARIO ||--o{ HABITO : cria
    HABITO ||--|{ HABITO_PARTICIPANTE : envolve
    USUARIO ||--o{ HABITO_PARTICIPANTE : participa
    HABITO_PARTICIPANTE ||--o{ HABITO_MARCACAO : registra

    WORKSPACE {
        uuid id PK
    }
    USUARIO {
        uuid id PK
    }
    TAREFA {
        uuid id PK
        uuid workspace_id FK
        uuid criado_por_id FK
        string nome
        string descricao
        string prioridade
        string regra_repeticao
    }
    TAREFA_RESPONSAVEL {
        uuid tarefa_id PK, FK
        uuid usuario_id PK, FK
    }
    TAREFA_OCORRENCIA {
        uuid id PK
        uuid tarefa_id FK
        datetime prazo_em
        string estado
        datetime concluida_em
    }
    LEMBRETE {
        uuid id PK
        uuid workspace_id FK
        uuid criado_por_id FK
        string titulo
        string descricao
        string regra_repeticao
    }
    LEMBRETE_DESTINATARIO {
        uuid lembrete_id PK, FK
        uuid usuario_id PK, FK
    }
    LEMBRETE_OCORRENCIA {
        uuid id PK
        uuid lembrete_id FK
        datetime lembrar_em
    }
    COMPROMISSO {
        uuid id PK
        uuid workspace_id FK
        uuid criado_por_id FK
        string titulo
        datetime inicio_em
        datetime fim_em
    }
    COMPROMISSO_AGENDA {
        uuid id PK
        uuid compromisso_id FK
        uuid usuario_id FK
        string google_evento_id
        string estado_sync
    }
    HABITO {
        uuid id PK
        uuid workspace_id FK
        uuid criado_por_id FK
        string nome
        string regra_frequencia
    }
    HABITO_PARTICIPANTE {
        uuid id PK
        uuid habito_id FK
        uuid usuario_id FK
        date inicio_em
        date fim_em
    }
    HABITO_MARCACAO {
        uuid id PK
        uuid participante_id FK
        date dia_previsto
        datetime marcado_em
    }
```

**Regras de leitura do diagrama:**

- Tarefa avulsa também tem **uma** ocorrência; uma série recorrente tem várias. A conclusão pertence à ocorrência, para não concluir a série inteira. O mesmo vale para instâncias de lembrete.
- Sem linhas em `TAREFA_RESPONSAVEL` ou `LEMBRETE_DESTINATARIO`, o criador é o destinatário do aviso por regra de aplicação. Essas linhas não precisam ser duplicadas para o criador.
- Todos com acesso à seção veem `COMPROMISSO` no sistema. `COMPROMISSO_AGENDA` representa **somente** as pessoas escolhidas para cópia no Google, além do criador conforme o PRD. Pode existir antes de a pessoa conectar sua conta; nesse caso, `estado_sync` indica pendência.
- Cada participante marca o próprio hábito. Progresso `n/N`, sequência individual e sequência conjunta são **derivados** de `HABITO_MARCACAO`, frequência e vigência dos participantes; não precisam de tabela própria no MVP.

## 3. Entrega externa e trabalho persistente — MVP

O diagrama mostra dois **tipos lógicos** de job. A implementação pode mantê-los em uma tabela de jobs com tipo e dados específicos, conforme a arquitetura, desde que preserve as restrições abaixo. O modelo físico será fechado na task 0.6.

```mermaid
erDiagram
    USUARIO ||--o{ JOB_NOTIFICACAO : destinatario
    WORKSPACE ||--o{ JOB_NOTIFICACAO : contextualiza
    TAREFA_OCORRENCIA o|--o{ JOB_NOTIFICACAO : origina
    LEMBRETE_OCORRENCIA o|--o{ JOB_NOTIFICACAO : origina
    COMPROMISSO o|--o{ JOB_NOTIFICACAO : origina
    HABITO_PARTICIPANTE o|--o{ JOB_NOTIFICACAO : origina
    COMPROMISSO_AGENDA ||--o{ JOB_SYNC_GOOGLE : sincroniza

    USUARIO {
        uuid id PK
    }
    WORKSPACE {
        uuid id PK
    }
    TAREFA_OCORRENCIA {
        uuid id PK
    }
    LEMBRETE_OCORRENCIA {
        uuid id PK
    }
    COMPROMISSO {
        uuid id PK
    }
    HABITO_PARTICIPANTE {
        uuid id PK
    }
    COMPROMISSO_AGENDA {
        uuid id PK
    }
    JOB_NOTIFICACAO {
        uuid id PK
        uuid workspace_id FK
        uuid destinatario_id FK
        uuid tarefa_ocorrencia_id FK
        uuid lembrete_ocorrencia_id FK
        uuid compromisso_id FK
        uuid habito_participante_id FK
        date dia_habito
        datetime agendado_em
        string estado
        int tentativas
        string chave_dedupe UK
    }
    JOB_SYNC_GOOGLE {
        uuid id PK
        uuid compromisso_agenda_id FK
        string operacao
        datetime agendado_em
        string estado
        int tentativas
        string chave_dedupe UK
    }
```

**Restrição essencial:** cada `JOB_NOTIFICACAO` aponta para **exatamente uma** origem: ocorrência de tarefa, ocorrência de lembrete, compromisso ou participante de hábito junto com `dia_habito`. As quatro FKs de origem são opcionais **individualmente**, mas uma e somente uma deve estar preenchida; isso pode ser expresso por `CHECK` no modelo físico. `dia_habito` só é preenchido para origem hábito. O worker revalida acesso, destinatário, conclusão/cancelamento e conexão externa antes de enviar. `chave_dedupe` impede criar dois jobs lógicos para o mesmo aviso, mas não garante que uma falha de rede externa nunca produza mensagem duplicada no Telegram; essa política segue aberta na arquitetura.

## 4. Extensões futuras — modelo preliminar

Estas entidades **não entram nas migrações do MVP**. São hipóteses para orientar o planejamento; a fase de discovery do roadmap deve fechar atributos, cardinalidades e regras antes de implementá-las.

```mermaid
erDiagram
    WORKSPACE ||--o{ PASTA : contem
    PASTA ||--o{ NOTA : organiza
    USUARIO ||--o{ NOTA : escreve

    WORKSPACE ||--o{ META : contem
    META ||--o{ MARCO_META : divide
    META ||--o{ META_HABITO : vincula
    HABITO ||--o{ META_HABITO : contribui

    WORKSPACE ||--o{ CONTA_FINANCEIRA : contem
    WORKSPACE ||--o{ CATEGORIA_FINANCEIRA : define
    CONTA_FINANCEIRA ||--o{ LANCAMENTO : registra
    CATEGORIA_FINANCEIRA o|--o{ LANCAMENTO : classifica
    WORKSPACE ||--o{ ORCAMENTO : define
    CATEGORIA_FINANCEIRA o|--o{ ORCAMENTO : limita

    WORKSPACE {
        uuid id PK
    }
    USUARIO {
        uuid id PK
    }
    HABITO {
        uuid id PK
    }
    PASTA {
        uuid id PK
        uuid workspace_id FK
        string nome
    }
    NOTA {
        uuid id PK
        uuid pasta_id FK
        uuid criado_por_id FK
        string titulo
        string texto_formatado
    }
    META {
        uuid id PK
        uuid workspace_id FK
        string tipo
        decimal alvo
        string unidade
    }
    MARCO_META {
        uuid id PK
        uuid meta_id FK
        string titulo
        datetime concluido_em
    }
    META_HABITO {
        uuid meta_id PK, FK
        uuid habito_id PK, FK
    }
    CONTA_FINANCEIRA {
        uuid id PK
        uuid workspace_id FK
        string nome
        string moeda
    }
    CATEGORIA_FINANCEIRA {
        uuid id PK
        uuid workspace_id FK
        string nome
        string tipo
    }
    LANCAMENTO {
        uuid id PK
        uuid conta_id FK
        uuid categoria_id FK
        decimal valor
        string tipo
        datetime ocorrido_em
    }
    ORCAMENTO {
        uuid id PK
        uuid workspace_id FK
        uuid categoria_id FK
        decimal limite
        date periodo_inicio
        date periodo_fim
    }
```

Transcrição de voz, assistente e aplicativo móvel **não exigem entidades novas confirmadas** até agora. Se áudio, propostas da IA ou dispositivos precisarem ser persistidos, adicionar entidades após definir retenção, privacidade e fluxo de confirmação. Ações confirmadas do assistente usam os mesmos casos de uso, permissões e auditoria dos módulos existentes.

## 5. Restrições importantes para o modelo físico

| Regra | Restrição/validação proposta |
|---|---|
| Um usuário por workspace | `UNIQUE(workspace_id, usuario_id)` em `MEMBRO_WORKSPACE` |
| Uma concessão por seção | `UNIQUE(membro_id, secao)` em `ACESSO_SECAO` |
| Uma conta externa de cada tipo por usuário no MVP | `usuario_id` único em cada tabela de conexão |
| Um responsável/destinatário por item e pessoa | PK composta nas tabelas de associação |
| Uma ocorrência por data/hora prevista | Unicidade de `(tarefa_id, prazo_em)` e `(lembrete_id, lembrar_em)`; ajustar se a regra de recorrência permitir duas ocorrências no mesmo instante |
| Um destino de calendário por compromisso/usuário | `UNIQUE(compromisso_id, usuario_id)` em `COMPROMISSO_AGENDA` |
| Uma marcação por participação/dia | `UNIQUE(participante_id, dia_previsto)` em `HABITO_MARCACAO` |
| Compromisso válido | `fim_em > inicio_em` |
| Job com uma origem | `CHECK` para exatamente uma FK de origem; `dia_habito` obrigatório só no caso hábito |
| Isolamento entre workspaces | Validar que responsável, destinatário, participante, pasta, categoria e hábito vinculado pertencem ao mesmo workspace antes de persistir; considerar FKs compostas onde o modelo físico justificar |

O [PostgreSQL documenta `UNIQUE`, `FOREIGN KEY` e `CHECK`](https://www.postgresql.org/docs/current/ddl-constraints.html). Restrições de banco complementam a autorização por usuário/workspace/seção na API; não substituem essa autorização.

## 6. Decisões ainda abertas

1. Regra de repetição mensal no dia 31 e edição de série versus ocorrência.
2. Frequências finais de lembrete e horas/antecedência dos avisos.
3. Entrada/saída de participante de hábito: nova linha de vigência, reativação e efeito sobre sequência passada.
4. Exclusão lógica/física, retenção de auditoria e como preservar referências ao excluir usuário/workspace.
5. Campos finais de nota, meta e finanças nas respectivas fases; este diagrama futuro não é contrato de migração.
6. Estrutura física de jobs: duas tabelas ou uma tabela tipada, respeitando unicidade, origem e recuperação após reinício.

**Próximo passo técnico:** usar este DER como proposta nas tasks 1.1/1.3, 2.2/2.3, 3.1/3.2, 4.2/4.4, 5.2/5.3 e 0.6 do roadmap; refinar cada parte antes de gerar a migração Alembic correspondente.
