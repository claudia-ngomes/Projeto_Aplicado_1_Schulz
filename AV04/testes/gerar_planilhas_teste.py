# -*- coding: utf-8 -*-
"""Gera planilhas de teste no layout do modelo 'Registro de Calibração' (AV 01).
Uso: python gerar_planilhas_teste.py [pasta_saida]"""
import os
import sys
from datetime import datetime
import openpyxl

# (parametro, nominal, tol+, tol-, obtido)  -> valores do certificado 00091/2026 (703.1208)
CERT_00091 = [
    ("PLANICIDADE_REF", 0.0, 0.050, 0.000, 0.002), ("ENTRE CENTROS_REF", 0.0, 0.040, 0.000, 0.027),
    ("62P_DIÂMETRO 1", 6.075, 0.010, -0.010, 6.079), ("62P_POSIÇÃO 1", 0.0, 0.100, 0.000, 0.430),
    ("62P_DIÂMETRO 2", 6.075, 0.010, -0.010, 6.078), ("62P_POSIÇÃO 2", 0.0, 0.100, 0.000, 0.245),
    ("13P_DIÂMETRO 1", 16.964, 0.010, -0.010, 16.968), ("13P_POSIÇÃO 1", 0.0, 0.100, 0.000, 0.959),
    ("13P_DIÂMETRO 2", 16.964, 0.010, -0.010, 16.970), ("13P_POSIÇÃO 2", 0.0, 0.100, 0.000, 0.236),
    ("106P_DIÂMETRO 1", 6.345, 0.010, -0.010, 6.346), ("106P_POSIÇÃO 1", 0.0, 0.100, 0.000, 0.132),
    ("106P_DIÂMETRO 2", 6.345, 0.010, -0.010, 6.349), ("106P_POSIÇÃO 2", 0.0, 0.100, 0.000, 0.868),
]
TODAS_OK = [(p, n, tp, tm, (n + 0.003 if tp == 0.010 else 0.010)) for p, n, tp, tm, _ in CERT_00091]


def novo_registro(codigo, denom, fab, tecnico, data, linhas, sujo=False):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Registro"
    ws["C5"], ws["H5"] = data, "20,4°"
    ws["C7"], ws["H7"] = "Usinagem I", None
    ws["C9"], ws["C18"], ws["C20"], ws["C24"] = tecnico, codigo, denom, fab
    r = 29
    for p, n, tp, tm, ob in linhas:
        m1, m2 = round(ob - 0.001, 4), round(ob + 0.001, 4)
        if sujo:                       # números como texto com vírgula e nomes com espaços extras
            p = f"  {p}  "
            n, tp, tm = (str(x).replace(".", ",") for x in (n, tp, tm))
            m1, m2 = (str(x).replace(".", ",") for x in (m1, m2))
        for col, v in zip("BCDEFG", (p, n, tp, tm, m1, m2)):
            ws[f"{col}{r}"] = v
        r += 1
    if sujo:
        for rr in range(r, r + 21):    # linhas 'falso preenchidas' (RH-04) + erro em cascata (RH-15)
            for col in "BCDEFGHIK":
                ws[f"{col}{rr}"] = " "
            ws[f"L{rr}"], ws[f"M{rr}"] = "#VALUE!", "#VALUE!"
        ws[f"B{r + 22}"] = "62P_DIÂMETRO 9"          # linha incompleta (sem tolerância/medida)
        ws[f"C{r + 22}"] = "#VALUE!"
        vik = wb.create_sheet("ViK")
        for i in range(2, 5):
            vik[f"A{i}"] = "#NAME?"
        comp = wb.create_sheet("Complemento")
        comp["B5"] = "00/00/0000"
        comp["B76"], comp["B77"] = "José A. Rosa Jr", "16858-0"
    return wb


def main(pasta):
    os.makedirs(pasta, exist_ok=True)
    nomes = {}
    wb = novo_registro("703.1208", "Dispositivo de controle", "Não consta", "Jose Alcides Rosa Junior",
                       datetime(2026, 8, 26), CERT_00091)
    wb.save(os.path.join(pasta, "01_Registro_703.1208_reprovado.xlsx"))
    wb = novo_registro("703.1300", "Gabarito de furação", "Schulz", "Jose Alcides Rosa Junior",
                       datetime(2026, 11, 20), TODAS_OK)
    wb.save(os.path.join(pasta, "02_Registro_703.1300_aprovado.xlsx"))
    wb = novo_registro("703.1305", "  Dispositivo   de controle ", "----", "José A. Rosa Jr",
                       "21/11/2026", CERT_00091[:6], sujo=True)
    wb.save(os.path.join(pasta, "03_Registro_sujo_703.1305.xlsx"))
    wb = novo_registro("----", " ", "----", "----", "00/00/0000", [])
    wb.save(os.path.join(pasta, "04_Modelo_vazio.xlsx"))
    print("Planilhas geradas em", pasta)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "planilhas_teste")
