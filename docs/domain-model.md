# Clube Caravela

## Modelo de Domínio --- MVP 1

### 1. Objetivo

Este documento descreve as entidades fundamentais do Clube Caravela,
seus atributos, relacionamentos e responsabilidades.

O MVP 1 contempla cadastro de famílias, responsáveis e crianças,
períodos de matrícula, inscrições, renovações e análise administrativa.

Frequência e financeiro ficam fora do escopo inicial.

### 2. Entidades

#### 2.1. User

Representa a conta de autenticação e acesso ao sistema.

Responsabilidades: - Autenticação. - Controle de acesso. - Associação
opcional a um `Guardian`. - Identificação do perfil de acesso.

Uma conta `User` utilizada para solicitar matrícula deverá estar
associada a um `Guardian` autorizado e com CPF cadastrado.

#### 2.2. Guardian

Representa uma pessoa responsável por uma ou mais crianças.

Atributos: - `id` - `full_name` - `cpf` (opcional no cadastro;
obrigatório para o responsável que realiza a inscrição) - `email` -
`phone` - `secondary_phone` - `birth_date` - `address_id` -
`created_at` - `updated_at`

Um `Guardian` pode existir sem possuir uma conta `User`.

O CPF será validado pelo backend quando o responsável realizar uma
solicitação de matrícula.

#### 2.3. Family

Representa o núcleo familiar.

Atributos: - `id` - `address_id` - `created_at` - `updated_at`

A identificação visual da família será gerada pelo sistema, sem exigir
um nome informado pelos responsáveis.

#### 2.4. FamilyGuardian

Relaciona responsáveis a famílias.

Atributos: - `id` - `family_id` - `guardian_id` - `is_primary` -
`created_at` - `updated_at` - `ended_at`

Responsabilidades: - Registrar o vínculo entre `Guardian` e `Family`. -
Identificar o responsável principal da família. - Preservar o histórico
dos vínculos.

Cada família ativa deverá possuir exatamente um responsável principal
ativo. Um vínculo será considerado ativo quando `ended_at` estiver
vazio.

#### 2.5. Child

Representa uma criança cadastrada no clube.

Atributos: - `id` - `full_name` - `birth_date` - `family_id` -
`address_id` - `created_at` - `updated_at`

Não será solicitado CPF da criança.

Cada criança pertence a uma única família.

#### 2.6. ChildGuardian

Relaciona responsáveis às crianças.

Atributos: - `id` - `child_id` - `guardian_id` - `relationship` -
`is_legal_guardian` - `can_pick_up` - `receives_notifications` -
`created_at` - `updated_at` - `ended_at`

Responsabilidades: - Identificar os responsáveis de cada criança. -
Registrar o parentesco. - Registrar responsabilidade legal. - Registrar
permissão para retirada. - Registrar autorização para recebimento de
comunicações.

O parentesco não determina automaticamente as permissões do responsável.

#### 2.7. Address

Representa um endereço reutilizável.

Atributos: - `id` - `postal_code` - `street` - `number` - `complement` -
`neighborhood` - `city` - `state` - `country`

`Family`, `Guardian` e `Child` poderão possuir um endereço associado.

Um mesmo registro poderá ser compartilhado por diferentes entidades.
Quando isso ocorrer, a atualização do registro refletirá em todas as
entidades associadas. Responsáveis também poderão possuir endereços
independentes do endereço familiar.

#### 2.8. Category

Representa as categorias institucionais do clube.

Atributos: - `id` - `name` - `min_age` - `max_age` - `is_active` -
`created_at` - `updated_at`

Categorias iniciais:

  Categoria                   Faixa etária de referência
  ------------------------- ----------------------------
  Caravela Familiar                          4 a 10 anos
  Caravela Juvenil                          11 a 13 anos
  Colegiais de São Rafael                   14 a 17 anos

A idade é uma referência e não determina automaticamente a categoria. A
decisão será administrativa e individualizada.

Categorias utilizadas em matrículas não deverão ser excluídas. Poderão
ser desativadas, preservando o histórico.

#### 2.9. EnrollmentPeriod

Representa um período de inscrições referente a determinado ano.

Atributos: - `id` - `reference_year` - `start_date` - `end_date` -
`status` - `created_at` - `updated_at`

O campo `status` poderá assumir: - `draft`: período em elaboração, ainda
não publicado. - `published`: período publicado, aguardando a data de
abertura. - `open`: período aberto para receber matrículas. - `closed`:
período encerrado, sem possibilidade de novas inscrições.

Responsabilidades: - Definir o ano de referência. - Definir as datas de
abertura e encerramento. - Definir as categorias contempladas. -
Controlar publicação e disponibilidade. - Permitir validação de
elegibilidade de uma solicitação. - Registrar alterações e transições de
estado.

A publicação (`draft` → `published`) será manual, por administrador
autorizado. As transições `published` → `open` e `open` → `closed`
ocorrerão automaticamente conforme as datas. Um administrador autorizado
poderá encerrar antecipadamente um período aberto.

As datas serão interpretadas no fuso horário `America/Belem`. A data de
abertura será inclusiva. A data de encerramento será o último dia em que
novas solicitações poderão ser aceitas; o período será fechado
automaticamente após o término desse dia.

#### 2.10. EnrollmentPeriodCategory

Representa o relacionamento entre períodos de matrícula e categorias.

Atributos: - `id` - `enrollment_period_id` - `category_id`

Um período poderá contemplar várias categorias, e uma categoria poderá
participar de diferentes períodos ao longo dos anos.

#### 2.11. Enrollment

Representa a matrícula individual de uma criança em determinado ano.

Atributos: - `id` - `child_id` - `enrollment_period_id` -
`requested_by` - `requested_category_id` - `category_id` -
`reference_year` - `status` - `requested_at` - `approved_at` -
`ended_at`

`requested_by` referencia `User`, identificando a conta autenticada que
realizou a solicitação. Essa conta deverá estar associada a um
`Guardian` autorizado para a criança e com CPF cadastrado.

`requested_category_id` registra a categoria solicitada. `category_id`
registra a categoria efetivamente atribuída pela administração e
permanecerá vazio (`NULL`) até a aprovação.

O campo `status` poderá assumir: - `pending`: aguardando análise
administrativa. - `changes_requested`: aguardando correções dos
responsáveis. - `approved`: matrícula aprovada. - `rejected`: matrícula
rejeitada pela administração. - `withdrawn`: matrícula cancelada
voluntariamente pelos responsáveis. - `expired`: matrícula expirada pelo
não cumprimento dos prazos.

A desistência voluntária poderá ser solicitada enquanto a matrícula
estiver em `pending` ou `changes_requested`. Não será permitida após
decisão final (`approved`, `rejected` ou `expired`).

A expiração ocorrerá automaticamente conforme os prazos definidos nas
regras de negócio.

Responsabilidades: - Registrar a solicitação de matrícula. - Registrar a
conta que realizou a solicitação. - Registrar a categoria desejada. -
Registrar a categoria efetivamente atribuída. - Registrar o estado atual
do processo. - Preservar o histórico das decisões administrativas.

Cada criança poderá possuir somente uma matrícula por ano de referência.
Cada ano exige uma nova matrícula. Toda matrícula aprovada terá vigência
limitada ao ano de referência, encerrando-se em dezembro.

#### 2.12. EnrollmentReview

Representa uma análise administrativa realizada sobre uma matrícula.

Atributos: - `id` - `enrollment_id` - `reviewer_id` - `decision` -
`assigned_category_id` - `notes` - `created_at`

O campo `decision` poderá assumir: - `approved`: matrícula aprovada. -
`changes_requested`: correções solicitadas aos responsáveis. -
`rejected`: matrícula rejeitada.

Responsabilidades: - Registrar cada análise administrativa. -
Identificar o administrador responsável. - Registrar a decisão. -
Registrar a categoria atribuída, quando aplicável. - Registrar
justificativas e orientações. - Preservar o histórico de todas as
análises.

Cada nova análise gerará um novo registro, sem sobrescrever análises
anteriores. `Enrollment.category_id` representa a categoria atual da
matrícula; `EnrollmentReview.assigned_category_id` preserva a categoria
atribuída naquela análise.

#### 2.13. AuditLog

Registra eventos e alterações relevantes do sistema.

Atributos: - `id` - `actor_id` (pode ser nulo para operações automáticas
executadas pelo sistema) - `action` - `entity_type` - `entity_id` -
`changes` - `description` - `created_at`

Responsabilidades: - Registrar quem ou o que realizou cada operação. -
Registrar quando a operação ocorreu. - Registrar alterações
cadastrais. - Registrar solicitações e decisões de matrícula. -
Registrar transições de períodos. - Preservar valores anteriores e novos
quando houver alterações.

Operações automáticas deverão ser identificadas como executadas pelo
sistema. O registro deverá ser protegido contra alterações e exclusões
comuns.

### 3. Relacionamentos principais

-   `User` pode estar associado a um `Guardian`.
-   `Family` possui vários `Guardian` por meio de `FamilyGuardian`.
-   `Guardian` pode participar de várias famílias.
-   `Family` possui várias `Child`.
-   `Child` pertence a uma única `Family`.
-   `Child` pode possuir vários `Guardian` por meio de `ChildGuardian`.
-   `Guardian` pode estar associado a várias crianças.
-   `Family`, `Guardian` e `Child` podem possuir um `Address`.
-   `Enrollment` pertence a uma `Child`.
-   `Enrollment` possui uma categoria solicitada e, após aprovação, uma
    categoria efetiva.
-   `Enrollment` pertence a um `EnrollmentPeriod`.
-   `EnrollmentPeriod` contempla várias `Category` por meio de
    `EnrollmentPeriodCategory`.
-   `Enrollment` pode possuir várias `EnrollmentReview`.
-   Cada `EnrollmentReview` pertence a uma `Enrollment` e identifica o
    administrador responsável.
-   `AuditLog` registra ações sobre diferentes entidades.

### 4. Restrições de integridade

-   Uma criança poderá possuir somente uma matrícula por ano de
    referência. Garantir por restrição `UNIQUE` composta por `child_id`
    e `reference_year`.
-   Uma família poderá possuir vários responsáveis, mas somente um
    vínculo ativo poderá ter `is_primary = true`.
-   Um vínculo será considerado ativo quando `ended_at` estiver vazio.
-   Toda família ativa deverá possuir exatamente um responsável
    principal. A garantia de no máximo um deverá ser aplicada no banco;
    a garantia de pelo menos um deverá ser tratada por operação
    transacional e validação de domínio.
-   O encerramento do vínculo do responsável principal deverá ocorrer na
    mesma operação que define outro responsável como principal, evitando
    família ativa sem responsável principal.
-   Uma matrícula regular somente poderá solicitar uma categoria
    contemplada pelo período correspondente.
-   O backend deverá validar período aberto, datas, categoria
    contemplada e autorização do solicitante antes de aceitar a
    solicitação.
-   Períodos do mesmo ano de referência não poderão ter intervalos de
    inscrição sobrepostos quando contemplarem pelo menos uma categoria
    em comum. Períodos com categorias totalmente distintas poderão se
    sobrepor.
-   A verificação de sobreposição deverá considerar todas as categorias
    associadas a cada período e deverá ser aplicada no backend em
    operações transacionais.
-   Matrículas extraordinárias realizadas por administradores fora dos
    períodos regulares ficam fora do MVP 1.
-   Enquanto uma matrícula não estiver aprovada, `category_id` poderá
    ser `NULL`.
-   Uma matrícula somente poderá assumir o estado `approved` se
    `category_id` estiver preenchido e referenciar uma categoria válida
    e ativa.
-   A categoria atribuída deverá ser registrada também em
    `EnrollmentReview`.
-   Categorias não deverão ser excluídas quando estiverem associadas a
    matrículas. Poderão ser desativadas; categorias desativadas não
    poderão ser usadas em novas solicitações ou aprovações, mas
    referências históricas serão preservadas.
-   Todo `EnrollmentPeriod` deverá possuir ano de referência.
-   O `reference_year` de uma `Enrollment` deverá corresponder ao
    `reference_year` do `EnrollmentPeriod` associado.
-   Somente um responsável autenticado por conta `User`, associado a um
    `Guardian` autorizado para a criança e com CPF cadastrado, poderá
    solicitar matrícula.
-   As permissões de acesso e de alteração deverão ser validadas no
    backend.

### 5. Escopo posterior

As seguintes entidades ficam reservadas para etapas futuras: -
`Meeting` - `Attendance` - `MonthlyCharge` - `Payment` -
`PaymentAllocation`

### 6. Princípio arquitetural

O sistema será desenvolvido como um monólito modular utilizando Django e
Django REST Framework, com PostgreSQL como banco de dados.

O modelo de domínio será independente das interfaces mobile e web.

O backend será responsável pelas regras de negócio, autorização e
integridade dos dados.
