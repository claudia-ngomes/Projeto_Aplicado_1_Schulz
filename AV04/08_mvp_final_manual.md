# 08_mvp_final_manual.md — Documentação Final do MVP e Manual do Usuário

**Unidade Curricular:** Projeto Aplicado I | **Empresa parceira:** Schulz S.A. | **Grupo:** 23 | **AV 04**

**Integrantes:** Claudia Nogueira Gomes, Marcos Paulo da Silva Agrello, Marina Ramos Costa e Raiza Jacob.

---

## 1. Arquitetura final integrada

### 1.1 Fluxo ponta a ponta

![Fluxo ponta a ponta do MVP](docs/fluxo_ponta_a_ponta.png)

*Figura 1 – Fluxo ponta a ponta: da planilha Excel ao certificado de calibração.*

```
 Planilha(s) .xlsx/.xlsm         MÓDULO DE INGESTÃO E SANEAMENTO            BANCO SQLite              MOTOR DE EMISSÃO
 (modelo "Registro de   ──►  ler_planilha(): conversão do formato      ──►  tecnico            ──►  JOIN medicao+equipamento+tecnico
  Calibração")                Strict, células mapeadas (CELULAS) e              equipamento              parecer por medição (APROVADO/REPROVADO)
                              regras RH-01..RH-19                               medicao                  resultado final + arquivos .txt/.html
                                                                                log_ingestao
```

### 1.2 Módulos de `07_gerador_certificado.py`

| Módulo (AV 04) | Funções / classes | Regras e requisitos atendidos |
|---|---|---|
| Ingestão e saneamento | `eh_strict`, `strict_para_comum`, `limpar_texto`, `parse_numero`, `parse_data`, `normalizar_chave`, `nomes_compativeis`, `ler_planilha` | RH-01, 02, 03, 04, 05, 08, 09, 11, 12, 15, 16, 18b, 19; RF-02, RF-03, RF-12 |
| Persistência | `BancoSchulz` (`gravar_evento`, `ingerir`, consultas) | RF-05, RF-06, RF-11/RH-18, RF-13 (`log_ingestao`) |
| Motor de emissão | `BancoSchulz.dados_certificado` (JOIN), `calcular_status`, `certificado_txt/html`, `emitir_certificado` | RF-08, RN-10 (o certificado só lê o banco saneado) |
| Interface | `abrir_interface` (tkinter) e linha de comando (`--ingerir`, `--emitir`, `--listar`) | RNF-02 (usabilidade) |

### 1.3 Regra metrológica de aprovação

```
limite_inferior  = valor_nominal + tolerancia_min
limite_superior  = valor_nominal + tolerancia_max
APROVADO se limite_inferior <= valor_obtido <= limite_superior   (arredondamento em 6 casas)
valor_obtido = média das repetições (Medida 1 e Medida 2)
Resultado final do certificado = APROVADO somente se todas as medições forem APROVADAS
```

> Mesma regra da AV 02/AV 03. O certificado original da Schulz não traz parecer de aprovação; a regra deve ser validada com a empresa.

### 1.4 Banco de dados

Mesmo esquema da AV 02 (`tecnico`, `equipamento`, `medicao`, com PK/FK, `ON DELETE RESTRICT` e `CHECK` no status) mais uma tabela auxiliar, `log_ingestao`, que registra a linhagem dos dados (qual arquivo entrou, quando e com qual resultado).

### 1.5 Relação com as entregas anteriores

| Entrega | O que foi aproveitado na AV 04 |
|---|---|
| AV 01 | Regras de higienização RH-01 a RH-19 do plano de ETL, aplicadas em `ler_planilha` e `gravar_evento`. |
| AV 02 | Esquema do banco (`03_banco.sql`) reproduzido em `DDL`, com as mesmas tabelas, chaves e restrições. |
| AV 03 | Regra de validação metrológica, a estratégia de tratamento de erros (`ErroBanco`, *commit* e *rollback*) e as mesmas operações de inserção, consulta com JOIN e atualização. |

O `07_gerador_certificado.py` é um módulo único e autocontido: ele reimplementa a camada de persistência (`BancoSchulz`) em vez de importar o `04_classes.py`. Isso simplifica o empacotamento em um único executável. O esquema, a regra e o tratamento de erros são os mesmos da AV 03, e o `04_classes.py` continua no repositório como a entrega da AV 03.

---

## 2. Guia de geração do executável (build)

**Requisitos:** Windows, Python 3.10 ou superior (com `tkinter`, que já vem no instalador oficial de python.org) e acesso à internet para o `pip`.

1. Copie a pasta `AV04` para o computador Windows.
2. **Teste antes do build.** No terminal, dentro da pasta, rode `python 07_gerador_certificado.py`. A janela do programa deve abrir.
3. Dê dois cliques em `build_exe.bat` (ou rode-o no terminal). O script mostra a versão do Python, instala `openpyxl` e `pyinstaller` e executa:
   `python -m PyInstaller --onefile --noconsole --name Schulz_Calibracao 07_gerador_certificado.py`
4. O executável fica em `dist\Schulz_Calibracao.exe`. Ele é autocontido: o Python e o `openpyxl` vão embutidos, e o usuário final não precisa instalar nada.
5. Ao abrir, o programa cria **ao lado do `.exe`** o banco `schulz_mvp.db` e a pasta `certificados_emitidos\`.

**Solução de problemas**

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `FALHA NO BUILD` com Python muito recente | o PyInstaller ainda não suporta essa versão do Python | instalar o Python 3.12 (python.org) e rodar o `build_exe.bat` de novo |
| O antivírus bloqueia ou apaga o `.exe` | executáveis novos gerados pelo PyInstaller costumam gerar falso alerta | liberar a pasta `dist` no antivírus |
| O `.exe` abre e fecha sem mostrar nada | o build usa `--noconsole`, então os erros não aparecem | rodar `python 07_gerador_certificado.py` no terminal para ver a mensagem de erro |
| Abertura demorada na primeira vez | o formato `--onefile` descompacta o programa em uma pasta temporária | aguardar alguns segundos |

**Distribuição:** entregar a pasta com `Schulz_Calibracao.exe`, a subpasta `planilhas_teste\` e a pasta `resultados_emitidos\` com os certificados dos testes.

---

## 3. Manual do usuário (técnico de metrologia)

**Planilhas aceitas:** arquivos `.xlsx` ou `.xlsm` do modelo "Registro de Calibração" (com a aba `Registro`), inclusive os originais da Schulz salvos no formato "Strict Open XML", que o programa converte sozinho. A exportação do Calypso (`Registro_MMC.xlsx`, aba `Report`) **não** é lida nesta versão.

1. **Abrir** o `Schulz_Calibracao.exe`.
2. Clicar em **"1. Importar planilha(s)…"** e selecionar um ou mais arquivos.
3. Ler o relatório na área de texto (Figura 2):
   - `[OK]` — medições gravadas; repetições do mesmo evento aparecem como "duplicada(s) ignorada(s)";
   - `[DESCARTADO]` — arquivo sem dados (modelo vazio) ou sem código de instrumento;
   - linhas com `-` — avisos do saneamento (OS ausente, aba descartada, linha incompleta).
4. Escolher o equipamento na lista e clicar em **"2. Emitir certificado"**.
5. O resultado aparece na tela (parecer por característica e **RESULTADO FINAL**) e o arquivo `.html` abre no navegador, onde pode ser impresso ou salvo em PDF. Os arquivos `.txt` e `.html` ficam em `certificados_emitidos\`, com o nome `certificado_<código>_<data>`.

![Tela do programa após importar planilhas](resultados_emitidos/planilhas_importadas.png)

*Figura 2 – Importação de planilhas de teste: o modelo vazio é descartado (RH-18b), a aba `ViK` com erros de fórmula é descartada (RH-16) e a reimportação não duplica medições (RH-18).*

![Certificado REPROVADO na tela](resultados_emitidos/calibracao-reprovada.png)

*Figura 3 – Cenário REPROVADO: instrumento 703.1208 (certificado nº 00091/2026), com 8 medições aprovadas e 6 reprovadas.*

![Certificado APROVADO na tela](resultados_emitidos/calibracao_aprovada.png)

*Figura 4 – Cenário APROVADO: instrumento 703.1300, com 14 medições aprovadas.*

![Certificado em HTML](resultados_emitidos/certificado_703.1208.png)

*Figura 5 – Certificado em HTML (aberto no navegador) para o instrumento 703.1208.*

**Mensagens comuns**

| Mensagem | O que significa | O que fazer |
|---|---|---|
| `arquivo-modelo sem dados` | planilha só com placeholders | nada; o arquivo foi ignorado |
| `modelo não reconhecido (aba 'Registro' ausente)` | planilha de outro modelo (por exemplo, a exportação do Calypso) | usar a planilha "Registro de Calibração" |
| `arquivo no formato Excel 'Strict Open XML'` | planilha original da Schulz | nada; foi convertida automaticamente para leitura |
| `OS ausente` | campo OS vazio na origem | a emissão segue; registrar a OS depois |
| `matrícula ... gravada como PEND-xxxx` | matrícula do técnico não encontrada na planilha | conferir o cadastro do técnico |
| `linha N descartada` | linha incompleta ou com erro de fórmula | corrigir a origem, se necessário |

---

## 4. Plano de testes

### 4.1 Testes automatizados

Execução: `python testes/test_mvp.py` (16 testes), com planilhas geradas por `testes/gerar_planilhas_teste.py`.

| # | Caso | Entrada | Resultado esperado | Resultado obtido |
|---|---|---|---|---|
| T1 | Limpeza de texto | `"  Usinagem   I "`, `"#NAME?"`, `"   "`, `4\\26` | `Usinagem I`, nulo, nulo, `4-26` | Aprovado |
| T2 | Datas inválidas | `00/00/0000`, `de 19/08/Wednesday` | nulo (RH-08/RH-09) | Aprovado |
| T3 | Números em texto | `6,075`, `20,4°`, `#VALUE!` | 6.075; 20.4; nulo | Aprovado |
| T4 | Deduplicação de nomes | `Jose Alcides Rosa Junior` × `José A. Rosa Jr` | mesma pessoa | Aprovado |
| T5 | Regra de status | 6,079 em 6,075 ±0,010; 0,430 em 0–0,100; limite exato | APROVADO; REPROVADO; APROVADO | Aprovado |
| T6 | **Cenário REPROVADO** — instrumento 703.1208 (valores do certificado 00091/2026) | `01_Registro_703.1208_reprovado.xlsx` | 8 aprovadas / 6 reprovadas → REPROVADO (idêntico à AV 02/03) | Aprovado |
| T7 | **Cenário APROVADO** — instrumento 703.1300 | `02_Registro_703.1300_aprovado.xlsx` | 14/14 → APROVADO | Aprovado |
| T8 | Planilha suja | `03_Registro_sujo_703.1305.xlsx` (números em texto, 21 linhas com espaço, `#VALUE!`, aba ViK, linha incompleta) | 6 medições gravadas, nome do instrumento limpo, aba ViK descartada | Aprovado |
| T9 | Técnico não duplicado | mesmo técnico em 3 grafias/arquivos | 1 registro em `tecnico` | Aprovado |
| T10 | Modelo vazio | `04_Modelo_vazio.xlsx` | descartado, nenhum equipamento criado | Aprovado |
| T11 | Reimportação | importar o mesmo arquivo 2× | 0 gravadas / 14 duplicadas | Aprovado |
| T12 | Emissão de arquivos | emitir 703.1208 | `.txt` e `.html` criados | Aprovado |
| T13 | Equipamento inexistente | TAG `000.0000` | erro claro (`ValueError`) | Aprovado |
| T14 | Formato Strict Open XML | planilha de teste convertida para o formato Strict | lida normalmente: 14 gravadas, 8 aprovadas / 6 reprovadas | Aprovado |
| T15 | Placeholder de traços | `-----`, `--------` | nulo | Aprovado |
| T16 | Grafia mais completa do técnico | `José A. Rosa Jr` importado antes de `Jose Alcides Rosa Junior` | cadastro final com `Jose Alcides Rosa Junior` | Aprovado |

*Execução dos testes automatizados: Python 3.12 (macOS) e Python 3.13 (Linux). **A repetir no Windows.***

### 4.2 Testes com as planilhas originais da Schulz

Executados pela linha de comando (`python 07_gerador_certificado.py --ingerir ... --listar`), com banco novo.

| # | Planilha | Resultado esperado | Resultado obtido |
|---|---|---|---|
| M1 | `Planilha_do_Software_com_a_Calibração_do_Dispositivo.xlsx` (formato Strict) | 14 medições gravadas; 8 aprovadas / 6 reprovadas; resultado final REPROVADO; técnico `Jose Alcides Rosa Junior`, matrícula `16858-0` | Aprovado |
| M2 | `Dispositivo_de_controle (1).xlsx` (modelo vazio, formato Strict) | descartado pela RH-18b; nenhum equipamento criado | Aprovado |
| M3 | `Registro_MMC.xlsx` (exportação do Calypso) | descartado com a mensagem "modelo não reconhecido" (limitação conhecida, ver seção 5) | Aprovado |

### 4.3 Teste do executável no Windows

| # | Passo | Resultado esperado | Resultado obtido |
|---|---|---|---|
| E1 | Rodar o `build_exe.bat` | `dist\Schulz_Calibracao.exe` criado, sem erros | *a preencher* |
| E2 | Abrir o `.exe` com duplo clique | janela abre, sem terminal e sem erro de dependência | *a preencher* |
| E3 | Importar `01_Registro_703.1208_reprovado.xlsx` | `[OK] ... 14 medição(ões) gravada(s)` | *a preencher* |
| E4 | Emitir o certificado do 703.1208 | 8 aprovadas / 6 reprovadas; RESULTADO FINAL: REPROVADO; `.html` abre no navegador | *a preencher* |
| E5 | Importar `02_Registro_703.1300_aprovado.xlsx` e emitir | 14 aprovadas; RESULTADO FINAL: APROVADO | *a preencher* |

---

## 5. Conclusões e limitações

**Conclusões.** O MVP integra as quatro entregas: as regras de higienização da AV 01 viram código, os dados caem no esquema da AV 02, a validação metrológica da AV 03 decide o parecer e o certificado só é gerado a partir do banco saneado (RN-10). Planilhas sujas, modelos vazios, reimportações e os arquivos originais da Schulz, no formato Strict, são tratados sem intervenção manual. Com a planilha original do certificado nº 00091/2026, o resultado é idêntico ao das entregas anteriores: 8 medições aprovadas e 6 reprovadas.

**Limitações e próximos passos.**
- O mapa de células (`CELULAS` no código) segue o layout do modelo "Registro de Calibração" e foi conferido com a planilha original da Schulz (aba `Registro`).
- Não há leitura da exportação do Calypso (aba `Report`) nem pivotamento `medida_N` (RH-17); as duas medidas da planilha de registro são reduzidas à média.
- O certificado é uma minuta em HTML/TXT: número do certificado, incerteza expandida (U/k) e assinatura digital ficam para a evolução (RF-07).
- A regra de aprovação foi definida pelo grupo e precisa ser validada com a Schulz.
- O e-mail do técnico não consta nas planilhas e é gravado como "Não informado".
- Os resultados do executável no Windows (seção 4.3) devem ser registrados após o build.
