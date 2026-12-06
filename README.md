# Projeto Aplicado I — Schulz S.A. (Grupo 23)

Automação da emissão de certificados de calibração do Laboratório de Metrologia da Schulz S.A.: **planilha Excel → saneamento → banco SQLite → certificado APROVADO/REPROVADO**.

**Integrantes:** Claudia Nogueira Gomes, Marcos Paulo da Silva Agrello, Marina Ramos Costa e Raiza Jacob.
**Docentes:** Prof. MSc. Hugo Menezes Barra e Prof. Rodrigo Losina.

## Estrutura do repositório

| Pasta | Entrega | Conteúdo |
|---|---|---|
| `AV01/` | Diagnóstico e requisitos | Mapeamento e diagnóstico das planilhas, matriz de diagnóstico e declaração do problema, requisitos funcionais, casos de uso, plano de ETL e dicionário de dados (PDFs) |
| `AV02/` | Modelagem e banco de dados | `01_estrutura.md`, `02_dicionario.md`, `03_banco.sql` (tabelas `tecnico`, `equipamento`, `medicao`) e scripts de geração |
| `AV03/` | MVP, parte 1 (POO + SQLite) | `04_classes.py`, `05_main.py`, `06_mvp_parte1.md` |
| `AV04/` | MVP final e executável | `07_gerador_certificado.py`, `build_exe.bat`, `08_mvp_final_manual.md`, `testes/`, `planilhas_teste/`, `resultados_emitidos/` |
| `AV05/` | Pitch técnico-comercial | `09_pitch_schulz.pdf` (slides) e `10_roteiro_pitch_video.md` (roteiro, divisão de papéis e link do vídeo) |

## Como executar o MVP final (AV 04)

**Pelo código (Python 3.10 ou superior):**
```
cd AV04
pip install -r requirements.txt
python 07_gerador_certificado.py            # abre a interface gráfica
python 07_gerador_certificado.py --ingerir planilhas_teste/01_Registro_703.1208_reprovado.xlsx --listar
python 07_gerador_certificado.py --emitir 703.1208
```

**Pelo executável (Windows):** rode `AV04\build_exe.bat`; o arquivo `dist\Schulz_Calibracao.exe` é gerado e abre com duplo clique, sem precisar de Python instalado. O passo a passo está em `AV04/08_mvp_final_manual.md`, seção 2.

## Testes

```
cd AV04
python testes/gerar_planilhas_teste.py planilhas_teste   # gera planilhas limpas, sujas e vazia
python testes/test_mvp.py                                # 16 testes automatizados
```

## Regra metrológica de aprovação

Cada medição é **APROVADA** quando `valor_nominal + tolerancia_min <= valor_obtido <= valor_nominal + tolerancia_max`. O valor obtido é a média das duas repetições da planilha, e o certificado é APROVADO somente se todas as medições forem aprovadas. Essa regra foi definida pelo grupo e deve ser validada com a Schulz.

## Documentação

- [AV02 — estrutura do banco](AV02/01_estrutura.md) e [dicionário de dados](AV02/02_dicionario.md)
- [AV03 — documentação técnica do MVP, parte 1](AV03/06_mvp_parte1.md)
- [AV04 — documentação final e manual do usuário](AV04/08_mvp_final_manual.md)
- [AV05 — roteiro do pitch e do vídeo demonstrativo](AV05/10_roteiro_pitch_video.md)
