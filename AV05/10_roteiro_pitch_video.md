# 10_roteiro_pitch_video.md — Roteiro de Narração e Ficha de Entrega (AV 05)

**Unidade Curricular:** Projeto Aplicado I | **Empresa parceira:** Schulz S.A. | **Grupo:** 23
**Docentes:** Prof. MSc. Hugo Menezes Barra e Prof. Rodrigo Losina
**Prazo:** entre 30/11 e 04/12/2026

## 1. Ficha de entrega

| Item | Informação |
|---|---|
| Nome da solução | CalibraCert Schulz |
| Link do vídeo (YouTube, **Não Listado**) | https://youtu.be/BvgtBj8Ve0g — testado em janela anônima? ☐ |
| Repositório GitHub final (AV 01 a AV 05) | https://github.com/claudia-ngomes/Projeto_Aplicado_1_Schulz |
| Slides | `09_pitch_schulz.pdf`, com o link do vídeo no slide 1 |

### Divisão de papéis

O roteiro do professor permite que a equipe escolha representantes para apresentar o pitch. Neste vídeo, as apresentadoras são Claudia e Marina.

| Integrante | Papel no pitch e no vídeo |
|---|---|
| Claudia Nogueira Gomes | Apresentadora: demonstração ao vivo do executável (abrir o programa, importar as planilhas, mostrar os dados no banco SQLite e emitir os certificados APROVADO e REPROVADO) e apresentação do repositório no GitHub, com o fechamento |
| Marina Ramos Costa | Apresentadora: abertura e problema (slides 1 a 3), solução e arquitetura (slides 4 a 7), ganhos e próximos passos (slides 10 e 11) |
| Marcos Paulo da Silva Agrello | [descrever a contribuição no projeto]. Não fala no vídeo |
| Raiza Jacob | [descrever a contribuição no projeto]. Não fala no vídeo |

---|---|
| Claudia Nogueira Gomes | Apresentadora 3: demonstração ao vivo do executável: abrir o programa, importar as planilhas, mostrar os dados no banco SQLite e emitir os certificados APROVADO e REPROVADO |
| Marcos Paulo da Silva Agrello | Apresentador 2: estrutura do projeto e do repositório GitHub (AV 01 a AV 05) |
| Marina Ramos Costa | Apresentadora 1: abertura e problema (slides 1 a 3) |
| Raiza Jacob | Apresentadora 4: solução e arquitetura (slides 4 a 7); ganhos, roadmap e encerramento comercial (slides 10 e 11) |

---

## 2. Estrutura dos slides (11 slides)

| Slide | Título | Conteúdo |
|---|---|---|
| 01 | Capa | CalibraCert Schulz, integrantes, UC, link do vídeo |
| 02 | O problema hoje | Dados em planilhas; preenchimento manual; retrabalho; risco de erro de digitação; rastreabilidade difícil |
| 03 | O custo da ineficiência | 600 a 700 certificados por mês; digitação manual como gargalo; rastreabilidade frágil em auditoria |
| 04 | A solução | Planilha bruta → saneamento → banco SQLite → certificado APROVADO/REPROVADO |
| 05 | O que muda com a automação | Antes × depois |
| 06 | Dados confiáveis | Exemplos de higienização: datas inválidas, números em texto, grafias de técnico, modelos vazios, abas com erro de fórmula |
| 07 | Estrutura tecnológica | Python, POO, SQLite relacional, regra de validação metrológica, interface gráfica, executável Windows |
| 08 | A solução em funcionamento | Prints reais da interface do executável |
| 09 | Resultados comprovados | Certificado APROVADO (703.1300, 14 aprovadas) e REPROVADO (703.1208, 8 aprovadas e 6 reprovadas) |
| 10 | Ganhos com a automação | Comparativo antes × depois: agilidade, menos tarefas repetitivas, menos retrabalho, dados centralizados, resultados padronizados |
| 11 | Roadmap e encerramento | ERP/MES, assinatura digital, incerteza expandida, leitura do Calypso, geração direta de PDF (pedido da Schulz), validação da regra com a Schulz |

---

## 3. Roteiro do vídeo (5 a 10 minutos)

| Parte | Quem | Cena e fala resumida |
|---|---|---|
| 1 | Marina | Abertura: apresentar a equipe, a Schulz e o problema. O Laboratório de Metrologia emite 600 a 700 certificados por mês, e o principal gargalo é a digitação manual de dados que o software da máquina não entrega. (slides 1 a 3) |
| 2 | Marina | Solução e arquitetura em linguagem de negócio e de engenharia: fluxo planilha → saneamento → SQLite → certificado; regra "limite inferior ≤ obtido ≤ limite superior". (slides 4 a 7) |
| 3 | Claudia | Abrir `Schulz_Calibracao.exe` com dois cliques, sem terminal nem IDE. |
| 4 | Claudia | Importar `03_Registro_sujo_703.1305.xlsx` e `04_Modelo_vazio.xlsx`, mostrar os avisos do saneamento e os dados limpos no banco `schulz_mvp.db`. |
| 5 | Claudia | Importar `02_Registro_703.1300_aprovado.xlsx` e **emitir o certificado APROVADO** (14 aprovadas). |
| 6 | Claudia | Importar `01_Registro_703.1208_reprovado.xlsx` e **emitir o certificado REPROVADO**: 8 aprovadas e 6 reprovadas; explicar as posições fora da faixa. |
| 7 | Marina | Ganhos (slide 10) e próximos passos (slide 11). |
| 8 | Claudia | Estrutura do projeto e repositório no GitHub (pastas AV01 a AV05 e README), agradecimento e encerramento. |

### Checklist de gravação
- ☐ Apagar o `schulz_mvp.db` ao lado do `.exe`, para a demonstração começar do zero.
- ☐ Planilhas de teste à mão (pasta `planilhas_teste`).
- ☐ Áudio limpo e fonte grande, legível no vídeo.
- ☐ Ensaiar uma vez antes de gravar.
- ☐ Publicar em **Não Listado** (nunca Privado).
- ☐ Testar o link em janela anônima.
- ☐ Colocar o link no slide 1 e na ficha acima.

---

## 4. Ganhos operacionais (como declarar, sem inventar números)

A Schulz informou o volume, de 600 a 700 calibrações por mês, e que o principal problema é o tempo de emissão, causado pelo preenchimento manual de dados que não vêm do arquivo da máquina (data, número de série, fabricante, cliente). **Não foi informado o tempo gasto por certificado**, então o pitch **não apresenta número de horas economizadas**.

O que o pitch afirma, com base nos testes:
- Importação e emissão feitas pelo sistema a partir de um único passo do técnico (pedido da Schulz).
- Padronização: datas inválidas viram nulo, números em texto são convertidos, grafias de técnico são unificadas.
- Rastreabilidade: dados em banco relacional e registro de cada importação (`log_ingestao`).
- Ganho de tempo: **estimativa a validar com a Schulz.**

---

## 5. Checklist de submissão (ZIP no AVA, até 20 MB)
- ☐ `09_pitch_schulz.pdf`
- ☐ Este documento, com o link do YouTube (**Não Listado**) e o link do GitHub final
- ☐ GitHub com AV 01 a AV 05 e `README.md` atualizado
