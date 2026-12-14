# Clube Caravela

## Regras de Negócio --- MVP 1

### 1. Objetivo

Este documento estabelece as regras de negócio que orientam o
funcionamento do Clube Caravela.

O escopo contempla cadastro de famílias, responsáveis, crianças,
períodos de matrícula, inscrições, renovações e aprovação
administrativa.

------------------------------------------------------------------------

### 2. Famílias e responsáveis

**RN001 --- Cadastro de famílias**

Uma família poderá possuir várias crianças e vários responsáveis.

**RN002 --- Responsável principal**

Toda família ativa deverá possuir um responsável principal.

O responsável que realizar a primeira inscrição será definido
automaticamente como principal. A administração poderá alterar essa
definição.

**RN003 --- Contas individuais**

Cada responsável que possuir acesso ao sistema utilizará sua própria
conta. Não será permitido compartilhar credenciais entre responsáveis.

**RN004 --- Responsáveis sem conta**

O sistema permitirá cadastrar responsáveis que não possuam conta de
acesso.

**RN005 --- CPF dos responsáveis**

O CPF será obrigatório para o responsável que realizar a inscrição. Para
os demais responsáveis, será opcional.

**RN006 --- Permissões individuais**

O vínculo de parentesco não determinará automaticamente responsabilidade
legal ou autorização para retirada da criança. Essas permissões serão
registradas individualmente.

------------------------------------------------------------------------

### 3. Cadastro de crianças

**RN007 --- Identificação**

O cadastro da criança exigirá nome completo e data de nascimento. Não
será solicitado CPF da criança.

**RN008 --- Vínculo familiar**

Cada criança pertencerá a um único núcleo familiar.

**RN009 --- Múltiplos responsáveis**

Uma criança poderá possuir vários responsáveis cadastrados.

**RN010 --- Endereço**

Família, responsável e criança poderão possuir um endereço associado. Um
mesmo endereço poderá ser compartilhado ou mantido separadamente.

------------------------------------------------------------------------

### 4. Categorias

**RN011 --- Categorias institucionais**

O sistema deverá disponibilizar inicialmente três categorias: - Caravela
Familiar: 4 a 10 anos. - Caravela Juvenil: 11 a 13 anos. - Colegiais de
São Rafael: 14 a 17 anos.

**RN012 --- Decisão administrativa**

As faixas etárias serão referências. A categoria efetiva será definida
pelos administradores após análise individualizada.

**RN013 --- Mudança de categoria**

A criança poderá mudar de categoria entre matrículas anuais.

------------------------------------------------------------------------

### 5. Períodos de matrícula

**RN014 --- Controle administrativo**

Somente administradores autorizados poderão criar, publicar, encerrar
antecipadamente e gerenciar períodos de matrícula.

**RN015 --- Datas**

Todo período deverá possuir data de abertura e encerramento. A data de
abertura será inclusiva. A data de encerramento será o último dia em que
novas solicitações poderão ser aceitas.

As datas serão interpretadas no fuso horário `America/Belem`.

**RN016 --- Categorias contempladas**

Um período poderá contemplar todas as categorias ou apenas algumas
delas.

**RN017 --- Estados do período de matrícula**

Todo período deverá possuir um estado: - `draft`: período em elaboração,
ainda não publicado. - `published`: período publicado, aguardando a data
de abertura. - `open`: período aberto para receber matrículas. -
`closed`: período encerrado, sem possibilidade de novas inscrições.

Apenas períodos no estado `open` poderão receber novas solicitações.

**RN018 --- Validação pelo backend**

O backend deverá validar o estado `open`, as datas do período, a
categoria contemplada e a autorização do solicitante antes de aceitar
uma solicitação. A disponibilidade exibida no aplicativo não substitui
essa validação.

**RN019 --- Transições automáticas dos períodos**

As transições deverão ocorrer conforme as datas configuradas: - `draft`
→ `published`: publicação manual realizada por administrador
autorizado. - `published` → `open`: transição automática na data de
abertura. - `open` → `closed`: transição automática após o término da
data de encerramento.

Um administrador autorizado também poderá encerrar antecipadamente um
período que esteja em `open`.

O backend deverá garantir a execução das transições automáticas
independentemente de usuários estarem acessando o sistema. Todas as
transições deverão ser registradas na auditoria, identificando se a
operação foi manual ou automática, a data e o horário.

**RN020 --- Não sobreposição de períodos**

Dois períodos com o mesmo ano de referência não poderão possuir
intervalos de inscrição sobrepostos quando contemplarem uma ou mais
categorias em comum.

Períodos do mesmo ano poderão ocorrer simultaneamente quando não houver
categorias em comum.

A validação deverá considerar todas as categorias associadas aos
períodos e será realizada pelo backend antes de salvar ou publicar o
período.

------------------------------------------------------------------------

### 6. Inscrição e renovação

**RN021 --- Inscrição individual**

Cada criança terá sua própria solicitação de matrícula.

**RN022 --- Independência dos processos**

As matrículas de crianças pertencentes à mesma família terão fluxos e
estados independentes. Uma pendência em determinada matrícula não deverá
bloquear as demais.

**RN023 --- Matrícula anual**

Cada matrícula estará vinculada a um único ano de referência. Cada
criança poderá possuir somente uma matrícula por ano de referência.

**RN024 --- Encerramento**

Toda matrícula aprovada terá vigência limitada ao ano de referência e
encerramento em dezembro do respectivo ano.

**RN025 --- Renovação manual**

A renovação dependerá de uma nova solicitação dos responsáveis e de
análise administrativa.

**RN026 --- Revisão cadastral**

Durante a renovação, os responsáveis deverão conferir os dados
existentes e atualizar as informações necessárias.

**RN027 --- Histórico**

Os cadastros permanentes de famílias, responsáveis e crianças serão
preservados entre os anos. As matrículas anteriores não serão apagadas.

**RN028 --- Registro das alterações**

O sistema deverá registrar se houve alterações cadastrais durante a
renovação e identificar quais informações foram modificadas. A ausência
de alterações também deverá ser registrada.

**RN029 --- Autorização do solicitante**

A solicitação deverá ser realizada por uma conta `User` associada a um
`Guardian` autorizado para a criança. O `Guardian` solicitante deverá
possuir CPF cadastrado. Responsáveis sem conta poderão constar no
cadastro, mas não poderão enviar solicitações até possuírem uma conta
individual vinculada.

------------------------------------------------------------------------

### 7. Análise administrativa

**RN030 --- Fila de análise**

Toda solicitação enviada deverá ficar disponível na fila de análise dos
administradores autorizados.

**RN031 --- Aprovação**

O administrador poderá aprovar a matrícula e definir a categoria
efetiva. A categoria efetiva poderá ser diferente da categoria
solicitada.

**RN032 --- Solicitação de correção**

O administrador poderá devolver a solicitação aos responsáveis,
informando quais correções são necessárias. Após o envio tempestivo das
correções, a solicitação retornará à fila de análise.

**RN033 --- Rejeição**

O administrador poderá rejeitar a solicitação, registrando uma
justificativa.

**RN034 --- Desistência voluntária**

Os responsáveis poderão solicitar a desistência voluntária enquanto a
matrícula estiver nos estados `pending` ou `changes_requested`.

Não será permitida desistência voluntária pelo responsável após a
matrícula assumir um estado final: `approved`, `rejected` ou `expired`.

A desistência deverá identificar o responsável que a solicitou,
registrar a operação na auditoria e alterar o estado da matrícula para
`withdrawn`.

**RN035 --- Histórico de decisões**

Todas as análises administrativas deverão ser registradas
individualmente, sem sobrescrever decisões anteriores.

------------------------------------------------------------------------

### 8. Auditoria

**RN036 --- Registro de ações**

O sistema deverá registrar alterações cadastrais e ações administrativas
relevantes, incluindo solicitações, decisões, desistências, expirações e
transições de períodos.

**RN037 --- Identificação do responsável pela ação**

Cada registro deverá identificar quem realizou a operação e quando ela
ocorreu. Operações automáticas deverão ser identificadas como executadas
pelo sistema.

**RN038 --- Histórico de alterações**

Quando houver alteração de dados, o sistema deverá preservar os valores
anteriores e novos, conforme a política de proteção de dados.

**RN039 --- Integridade**

Os registros de auditoria deverão ser protegidos contra alterações e
exclusões comuns.

------------------------------------------------------------------------

### 9. Perfis administrativos

**RN040 --- Perfis e permissões**

-   **Administrador geral:** possui acesso completo ao sistema,
    incluindo gerenciamento de outros administradores.
-   **Administrador de matrículas:** pode gerenciar períodos de
    matrícula e analisar solicitações.
-   **Consulta:** pode visualizar informações, sem permissão para
    modificá-las.
-   **Responsáveis:** poderão acessar somente as informações das
    famílias e crianças às quais possuem vínculo e autorização.

As permissões deverão ser aplicadas e verificadas no backend, não apenas
na interface.

------------------------------------------------------------------------

### 10. Prazos e expiração de matrículas

**Análise inicial**

-   Após o encerramento do período de matrículas, as solicitações que
    ainda não tenham passado por análise administrativa terão até 60
    dias para serem analisadas.
-   O prazo de 60 dias será contado a partir do encerramento do período.
-   Solicitações que não forem analisadas dentro desse prazo serão
    marcadas como `expired`.
-   Esse prazo se aplica exclusivamente à análise inicial.

**Correções solicitadas**

-   Quando forem solicitadas correções, os responsáveis terão 90 dias,
    contados a partir de cada solicitação, para enviar os ajustes.
-   Cada nova solicitação de correção iniciará um novo prazo de 90 dias.
-   Caso as correções não sejam enviadas dentro do prazo correspondente,
    a matrícula será marcada como `expired`.
-   Se as correções forem enviadas dentro do prazo, a matrícula
    retornará ao estado `pending`.

**Retorno à análise administrativa**

-   Após a primeira solicitação de correção, a matrícula não estará mais
    sujeita ao prazo de 60 dias da análise inicial.
-   Matrículas que retornarem à fila após o envio tempestivo das
    correções permanecerão válidas até a conclusão administrativa.
-   O prazo de 90 dias não limita o tempo disponível para a
    administração realizar uma nova análise.
-   A expiração deverá ocorrer automaticamente, sem necessidade de
    intervenção administrativa.

------------------------------------------------------------------------

### 11. Funcionalidades fora do MVP 1

Não fazem parte desta primeira etapa: - Controle de encontros. -
Registro de frequência. - Gestão de mensalidades. - Registro de
pagamentos. - Conciliação financeira. - Matrículas extraordinárias
realizadas por administradores fora dos períodos regulares.

Essas funcionalidades serão desenvolvidas em etapas posteriores.
