# Clube Caravela

## Fluxo de Inscrição e Matrícula --- MVP 1

### 1. Objetivo

Descrever os processos de abertura de inscrições, cadastro de novas
famílias, renovação anual e análise administrativa das matrículas.

O fluxo contempla desde a criação de uma família até a aprovação,
rejeição, correção ou desistência de uma solicitação de matrícula.

### 2. Abertura do período de matrícula

O processo começa com uma ação administrativa.

1.  Administrador autorizado acessa o painel administrativo.
2.  Cria um período de matrícula.
3.  Define o ano de referência.
4.  Define a data de abertura e encerramento.
5.  Seleciona as categorias contempladas.
6.  O período é criado inicialmente no estado `draft`.
7.  Após concluir a configuração, o administrador publica o período,
    alterando seu estado para `published`.
8.  Na data de abertura, o backend altera automaticamente o estado para
    `open`.
9.  Após o término da data de encerramento, o backend altera
    automaticamente o estado para `closed`.

**Estados do período:**

  Estado        Significado
  ------------- -----------------------------------------------------------
  `draft`       Período em elaboração, ainda não publicado.
  `published`   Período publicado, aguardando a data de abertura.
  `open`        Período aberto para receber matrículas.
  `closed`      Período encerrado, sem possibilidade de novas inscrições.

**Transições:** - `draft` → `published`: publicação manual por
administrador autorizado. - `published` → `open`: automática na data de
abertura. - `open` → `closed`: automática após o término da data de
encerramento. - `open` → `closed`: também poderá ocorrer antecipadamente
por ação de administrador autorizado.

As datas serão interpretadas no fuso horário `America/Belem`. A data de
abertura será inclusiva e a data de encerramento será o último dia de
recebimento de solicitações.

O backend deverá garantir as transições automáticas independentemente de
usuários acessarem o sistema. A execução deverá ser feita por mecanismo
agendado ou processo equivalente, com tratamento para indisponibilidade
e execução atrasada. A validação da solicitação também deverá considerar
as datas, impedindo inscrições fora do intervalo mesmo que uma transição
automática ainda não tenha sido processada.

Todas as transições serão registradas em `AuditLog`, identificando se
foram manuais ou automáticas, a data e o horário.

O aplicativo dos responsáveis consulta a API para identificar os
períodos disponíveis. Somente períodos em `open`, dentro do intervalo de
datas e contemplando a categoria solicitada, poderão receber novas
solicitações.

Períodos do mesmo ano de referência não poderão ter intervalos
sobrepostos quando contemplarem uma ou mais categorias em comum. A
validação ocorrerá no backend.

Matrículas realizadas por administradores fora dos períodos regulares
não fazem parte do MVP 1.

### 3. Fluxo de nova família

1.  Responsável acessa o aplicativo.
2.  Cria sua conta individual.
3.  Informa nome completo, CPF, e-mail e telefone.
4.  O CPF é validado pelo backend.
5.  O sistema cria seu cadastro como `Guardian`.
6.  O sistema cria o núcleo familiar (`Family`).
7.  O responsável é associado à família por meio de `FamilyGuardian`,
    como responsável principal.
8.  O responsável cadastra uma ou mais crianças (`Child`).
9.  Informa os dados dos demais responsáveis.
10. Cada responsável é associado à família por meio de `FamilyGuardian`.
11. Os responsáveis são associados às crianças por meio de
    `ChildGuardian`.
12. São registradas as informações de parentesco, responsabilidade
    legal, permissão de retirada e autorização para recebimento de
    comunicações.
13. O responsável autenticado solicita a matrícula individual de cada
    criança.

O CPF será obrigatório para o responsável que realiza a inscrição. Para
os demais responsáveis, será opcional.

A conta autenticada (`User`) que realiza a solicitação deverá estar
associada ao `Guardian` solicitante. Esse responsável deverá possuir CPF
cadastrado e vínculo ativo/autorizado com a criança.

Cada solicitação será vinculada ao período de matrícula vigente e deverá
respeitar as categorias contempladas.

### 4. Fluxo de renovação

1.  Responsável acessa sua conta.
2.  O aplicativo consulta os dados existentes pela API.
3.  Exibe os dados da família, dos responsáveis e das crianças.
4.  O responsável revisa as informações.
5.  Atualiza os dados que sofreram alterações.
6.  Confirma a revisão cadastral.
7.  Solicita a renovação individual de cada criança.
8.  O sistema registra as alterações realizadas ou a ausência delas.
9.  Cada solicitação é enviada para análise administrativa.

A renovação sempre gera uma nova matrícula para o ano de referência.

As matrículas anteriores e seus respectivos históricos serão
preservados.

### 5. Fila administrativa

Após o envio, cada solicitação fica disponível na fila de análise.

O administrador autorizado poderá: - Consultar os dados da criança. -
Consultar os responsáveis associados. - Consultar os dados familiares. -
Visualizar o histórico cadastral. - Conferir as alterações realizadas. -
Avaliar a categoria solicitada. - Consultar o histórico de análises
anteriores.

Cada criança possui um processo independente de matrícula.

### 6. Decisões administrativas

Cada análise administrativa poderá resultar em uma das seguintes
decisões.

**Aprovar** - O administrador aprova a solicitação. - Define a categoria
efetivamente atribuída à criança. - O sistema registra a decisão em
`EnrollmentReview`. - O sistema registra o administrador responsável e a
data da decisão. - A matrícula assume o estado `approved`. - O
responsável recebe a atualização de status.

A categoria efetiva deverá estar ativa e poderá ser diferente da
categoria solicitada.

**Solicitar correção** - O administrador informa quais informações
precisam ser corrigidas. - O sistema registra a decisão em
`EnrollmentReview`. - A matrícula assume o estado `changes_requested`. -
Os responsáveis recebem as orientações para realizar as correções. - Os
responsáveis terão 90 dias, contados a partir da solicitação de
correção, para enviar os ajustes. - Cada nova solicitação de correção
inicia um novo prazo de 90 dias. - Após o envio tempestivo das
correções, a matrícula retorna ao estado `pending`. - A solicitação
retorna à fila de análise administrativa. - O histórico anterior é
preservado.

**Rejeitar** - O administrador rejeita a solicitação. - Registra a
justificativa. - O sistema registra a decisão em `EnrollmentReview`. - A
matrícula assume o estado `rejected`. - A solicitação é encerrada. - O
responsável recebe a comunicação da decisão.

**Desistência voluntária** - Os responsáveis poderão solicitar o
cancelamento voluntário enquanto a matrícula estiver em `pending` ou
`changes_requested`. - A operação deverá ser realizada por responsável
autenticado, associado a um `Guardian` autorizado para a criança. - O
sistema registra quem realizou a desistência e quando ela ocorreu. - A
matrícula assume o estado `withdrawn`. - O histórico da solicitação é
preservado. - Não será permitida desistência voluntária após a matrícula
assumir `approved`, `rejected` ou `expired`.

### 7. Estados da matrícula

A entidade `Enrollment` poderá assumir os seguintes estados:

  Estado                Significado
  --------------------- --------------------------------------------------------
  `pending`             Aguardando análise administrativa
  `changes_requested`   Aguardando correções dos responsáveis
  `approved`            Matrícula aprovada
  `rejected`            Matrícula rejeitada pela administração
  `withdrawn`           Matrícula cancelada voluntariamente pelos responsáveis
  `expired`             Matrícula expirada pelo não cumprimento dos prazos

O estado representa a situação atual da matrícula.

Cada análise administrativa será registrada individualmente em
`EnrollmentReview`, preservando o histórico de decisões.

### 8. Prazos e expiração

**Análise inicial** - Após o encerramento do período de matrículas, a
administração terá até 60 dias para concluir a análise inicial das
solicitações que ainda não tenham passado por análise administrativa. -
O prazo de 60 dias será contado a partir do encerramento do período. -
Solicitações que não forem analisadas dentro desse prazo serão marcadas
como `expired`. - Esse prazo será aplicado exclusivamente à análise
inicial.

**Correções solicitadas** - Quando forem solicitadas correções, os
responsáveis terão 90 dias, contados a partir de cada solicitação, para
enviar os ajustes. - Cada nova solicitação de correção iniciará um novo
prazo de 90 dias. - Caso as correções não sejam enviadas dentro do prazo
correspondente, a matrícula será marcada como `expired`. - Se as
correções forem enviadas dentro do prazo, a matrícula retornará ao
estado `pending`.

**Retorno à análise administrativa** - Após a primeira solicitação de
correção, a matrícula não estará mais sujeita ao prazo de 60 dias da
análise inicial. - Matrículas que retornarem à fila após o envio
tempestivo das correções permanecerão válidas até a conclusão
administrativa. - O prazo de 90 dias não limita o tempo disponível para
a administração realizar uma nova análise. - A expiração deverá ocorrer
automaticamente, sem necessidade de intervenção administrativa.

### 9. Independência das matrículas

Cada criança possui seu próprio processo de matrícula.

Uma família poderá possuir simultaneamente: - Uma criança com matrícula
aprovada. - Uma criança aguardando correção. - Uma criança com matrícula
pendente de análise. - Uma criança com matrícula rejeitada.

Uma solicitação não bloqueia as demais.

Cada matrícula terá seu próprio estado, histórico de análises e prazos.

### 10. Encerramento anual

Toda matrícula aprovada possui vigência limitada ao ano de referência.

O encerramento ocorre em dezembro do respectivo ano.

Para continuar participando no ano seguinte, os responsáveis deverão
realizar uma nova solicitação de matrícula durante o período
disponibilizado pela administração.

As matrículas anteriores permanecerão registradas no sistema.

### 11. Auditoria

O sistema deverá registrar: - Criação, publicação e alterações dos
períodos. - Transições automáticas e encerramentos antecipados dos
períodos. - Envio das solicitações. - Alterações cadastrais. - Ausência
de alterações durante a renovação. - Solicitações de correção e envio
das correções. - Aprovações e rejeições. - Desistências voluntárias. -
Expirações automáticas. - Mudanças de categoria. - Identificação do
responsável ou processo do sistema que realizou cada operação.

Cada registro deverá preservar a identificação do ator e a data e hora
da operação.

As análises administrativas serão registradas em `EnrollmentReview`,
enquanto os eventos gerais do sistema serão registrados em `AuditLog`.

### 12. Fora do escopo

Este fluxo não contempla: - Registro de frequência. - Gestão de
encontros. - Cobrança de mensalidades. - Registro de pagamentos. -
Conciliação financeira. - Matrículas extraordinárias realizadas por
administradores fora dos períodos regulares.

Essas funcionalidades poderão ser desenvolvidas em etapas posteriores.
