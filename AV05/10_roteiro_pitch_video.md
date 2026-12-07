# 10_roteiro_pitch_video.md --- Roteiro de Narração e Ficha de Entrega (AV 05)

**Unidade Curricular:** Projeto Aplicado I\
**Empresa parceira:** Schulz S.A.\
**Grupo:** 23\
**Docentes:** Prof. MSc. Hugo Menezes Barra e Prof. Rodrigo Losina\
**Prazo indicado no documento original:** 30/11 a 04/12/2026

## 1. Ficha de entrega

  -------------------------------------------------------------------------------------------------
  Item                                Informação
  ----------------------------------- -------------------------------------------------------------
  Nome da solução                     CalibraCert Schulz

  Link do vídeo (YouTube --- Não      https://youtu.be/BvgtBj8Ve0g
  Listado)                            

  Repositório GitHub final (AV 01 a   https://github.com/claudia-ngomes/Projeto_Aplicado_1_Schulz
  AV 05)                              

  Apresentação                        `09_pitch_schulz.pdf`
  -------------------------------------------------------------------------------------------------

**Atenção antes da entrega:** confirmar que o vídeo está publicado como
**Não Listado**, testar o link em uma janela anônima e inserir o link do
vídeo no slide 1 do PDF. O PDF conferido nesta revisão não exibe o link
na capa.

### Integrantes e participação

A apresentação em vídeo será conduzida por Claudia e Marina. Os quatro
integrantes permanecem identificados como participantes do projeto.

  -----------------------------------------------------------------------
  Integrante                          Participação
  ----------------------------------- -----------------------------------
  Claudia Nogueira Gomes              Apresentadora. Conduz a
                                      demonstração do executável,
                                      incluindo importação das planilhas,
                                      visualização dos registros no
                                      SQLite e emissão dos resultados
                                      APROVADO e REPROVADO. Também
                                      apresenta o repositório GitHub.

  Marina Ramos Costa                  Apresentadora. Faz a abertura,
                                      apresenta o problema, a solução, a
                                      arquitetura, os ganhos, os próximos
                                      passos e o encerramento.

  Marcos Paulo da Silva Agrello       Integrante da equipe do projeto.
                                      Não participa da narração do vídeo.

  Raiza Jacob                         Integrante da equipe do projeto.
                                      Não participa da narração do vídeo.
  -----------------------------------------------------------------------

> A descrição acima registra a participação no pitch e no vídeo. Caso o
> grupo queira detalhar contribuições individuais de desenvolvimento,
> deve acrescentá-las somente após confirmar a divisão real de tarefas
> entre os integrantes.

------------------------------------------------------------------------

## 2. Estrutura da apresentação (11 slides)

  -----------------------------------------------------------------------
  Slide                   Título                  Conteúdo
  ----------------------- ----------------------- -----------------------
  01                      Capa                    CalibraCert Schulz,
                                                  integrantes, unidade
                                                  curricular, empresa
                                                  parceira e link do
                                                  vídeo.

  02                      O problema hoje         Informações
                                                  distribuídas em
                                                  planilhas,
                                                  preenchimento manual,
                                                  retrabalho,
                                                  possibilidade de erros
                                                  de digitação e
                                                  dificuldade de
                                                  rastreabilidade.

  03                      O impacto do processo   Volume informado de 600
                          manual                  a 700 certificados por
                                                  mês e os desafios de
                                                  tempo, consistência e
                                                  rastreabilidade.

  04                      A solução               Fluxo: planilha Excel →
                                                  saneamento → banco
                                                  SQLite → emissão do
                                                  resultado APROVADO ou
                                                  REPROVADO.

  05                      O que muda com a        Comparação entre o
                          automação               processo anterior e o
                                                  processo proposto.

  06                      Dados confiáveis        Exemplos de tratamento
                                                  de dados: datas
                                                  inválidas, números
                                                  armazenados como texto,
                                                  grafias diferentes para
                                                  técnicos,
                                                  planilhas-modelo vazias
                                                  e abas com erros de
                                                  fórmula.

  07                      Estrutura tecnológica   Python, Programação
                                                  Orientada a Objetos,
                                                  SQLite, regras de
                                                  validação metrológica,
                                                  interface gráfica e
                                                  executável Windows.

  08                      A solução em            Capturas reais da
                          funcionamento           interface do executável
                                                  durante a importação e
                                                  a emissão.

  09                      Resultados dos testes   Cenário APROVADO:
                                                  instrumento 703.1300,
                                                  com 14 medições
                                                  aprovadas. Cenário
                                                  REPROVADO: instrumento
                                                  703.1208, com 8
                                                  medições aprovadas e 6
                                                  reprovadas.

  10                      Ganhos com a automação  Agilidade, redução de
                                                  tarefas repetitivas e
                                                  retrabalho,
                                                  centralização dos dados
                                                  e padronização dos
                                                  resultados.

  11                      Próximos passos e       Integração ERP/MES,
                          encerramento            cálculo de incerteza
                                                  expandida, leitura da
                                                  exportação do Calypso,
                                                  validação da regra com
                                                  a Schulz, assinatura
                                                  digital, geração direta
                                                  de PDF e adaptação ao
                                                  ambiente da empresa.
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 3. Roteiro do vídeo (duração prevista: 5 a 10 minutos)

  ----------------------------------------------------------------------------------------
  Parte                   Responsável             Cena e fala
  ----------------------- ----------------------- ----------------------------------------
  1 --- Abertura e        Marina                  Apresentar a equipe, a Schulz e o
  problema                                        contexto do Laboratório de Metrologia.
                                                  Explicar que são emitidos cerca de 600 a
                                                  700 certificados por mês e que o
                                                  preenchimento manual de informações
                                                  representa um gargalo. (Slides 1 a 3)

  2 --- Solução e         Marina                  Explicar o fluxo de importação da
  arquitetura                                     planilha, saneamento dos dados,
                                                  armazenamento no SQLite e emissão do
                                                  resultado. Apresentar a regra
                                                  implementada: limite inferior ≤ valor
                                                  obtido ≤ limite superior. Ressaltar que
                                                  a regra de aprovação ainda precisa ser
                                                  validada com a Schulz. (Slides 4 a 7)

  3 --- Abertura do       Claudia                 Abrir o executável
  sistema                                         `Schulz_Calibracao.exe` com duplo clique
                                                  e apresentar a interface.

  4 --- Importação e      Claudia                 Importar
  saneamento                                      `03_Registro_sujo_703.1305.xlsx` e
                                                  `04_Modelo_vazio.xlsx`. Mostrar os
                                                  avisos apresentados pelo sistema e,
                                                  quando disponível na demonstração, os
                                                  registros gravados no banco
                                                  `schulz_mvp.db`.

  5 --- Cenário APROVADO  Claudia                 Importar
                                                  `02_Registro_703.1300_aprovado.xlsx`,
                                                  emitir o certificado e mostrar o
                                                  resultado com 14 medições aprovadas.

  6 --- Cenário REPROVADO Claudia                 Importar
                                                  `01_Registro_703.1208_reprovado.xlsx`,
                                                  emitir o certificado e mostrar o
                                                  resultado com 8 medições aprovadas e 6
                                                  reprovadas. Explicar que o resultado
                                                  final é REPROVADO porque nem todas as
                                                  medições ficaram dentro dos limites.

  7 --- Repositório       Claudia                 Mostrar a organização do GitHub, com as
                                                  pastas AV01 a AV05 e o README.

  8 --- Ganhos e          Marina                  Apresentar os ganhos demonstrados nos
  encerramento                                    testes, os próximos passos e agradecer à
                                                  Schulz, à UniSENAI e aos envolvidos no
                                                  projeto. (Slides 10 e 11)
  ----------------------------------------------------------------------------------------

**Observação para a gravação:** a demonstração deve refletir o
comportamento real do executável. Não afirmar que uma etapa foi
realizada se ela não aparecer ou não puder ser comprovada durante o
vídeo.

------------------------------------------------------------------------

## 4. Ganhos operacionais e limites do que foi medido

A informação recebida da Schulz é de aproximadamente **600 a 700
certificados por mês** e de que o tempo de emissão é um ponto importante
do processo, em razão do preenchimento manual de informações que não são
fornecidas pelo arquivo da máquina.

Não foi informado o tempo médio gasto por certificado antes da solução.
Portanto, este pitch não apresenta uma quantidade de horas economizadas
nem um percentual de ganho de produtividade.

Nos testes apresentados, o sistema demonstrou: - Importação de planilhas
e tratamento de inconsistências previstas no MVP. - Padronização de
dados, incluindo tratamento de datas, conversão de valores numéricos e
harmonização de identificação de técnicos. - Armazenamento estruturado
em banco SQLite e registro das importações. - Emissão de resultados
APROVADO e REPROVADO conforme a regra implementada.

A economia de tempo é um **ganho esperado, ainda a medir e validar com a
Schulz**. A regra metrológica de aprovação também deve ser validada pela
empresa antes de uso operacional.

------------------------------------------------------------------------

## 5. Checklist de gravação e submissão

### Antes de gravar

-   [ ] Confirmar que o executável abre corretamente no computador usado
    na gravação.
-   [ ] Separar as planilhas de teste mencionadas no roteiro.
-   [ ] Conferir se o banco de demonstração está no estado desejado.
-   [ ] **Não apagar o banco de dados sem fazer backup e confirmar que
    se trata apenas da cópia de demonstração.**
-   [ ] Testar previamente os cenários APROVADO e REPROVADO.
-   [ ] Verificar áudio, legibilidade da tela e duração; ensaiar uma
    vez.

### Antes de enviar

-   [ ] Publicar o vídeo no YouTube como **Não Listado**.
-   [ ] Testar o link em janela anônima.
-   [ ] Inserir o link do vídeo no slide 1 do PDF.
-   [ ] Conferir se o link do GitHub está correto e acessível.
-   [ ] Incluir no ZIP do AVA o PDF dos slides e este roteiro/ficha de
    entrega, conforme o roteiro da AV 05.
-   [ ] Conferir o limite de tamanho do arquivo ZIP indicado pelo AVA.

## 6. Links

-   **Vídeo:** https://youtu.be/BvgtBj8Ve0g
-   **GitHub:**
    https://github.com/claudia-ngomes/Projeto_Aplicado_1_Schulz
