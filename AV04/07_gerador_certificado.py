# -*- coding: utf-8 -*-
"""
07_gerador_certificado.py
Projeto Aplicado I - Schulz S.A. - Grupo 23 - AV 04

MVP final: ingestão + saneamento de planilhas (regras RH da AV 01), gravação
no SQLite (mesmo esquema da AV 02: tecnico / equipamento / medicao) e motor de
emissão de certificados de calibração (consulta JOIN + parecer APROVADO/REPROVADO).

Uso:
    python 07_gerador_certificado.py                       -> abre a interface (tkinter)
    python 07_gerador_certificado.py --ingerir A.xlsx B.xlsx
    python 07_gerador_certificado.py --listar
    python 07_gerador_certificado.py --emitir 703.1208 [--data 2026-08-26]

Dependência externa: openpyxl (leitura de .xlsx/.xlsm). O restante é biblioteca padrão.
"""
import argparse
import html
import io
import os
import re
import sqlite3
import sys
import unicodedata
import zipfile
import zlib
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

try:
    import openpyxl
except ImportError:  # tratado em ler_planilha()
    openpyxl = None

# ----------------------------------------------------------------------------
# CONFIGURAÇÃO
# ----------------------------------------------------------------------------
if getattr(sys, "frozen", False):          # executável gerado pelo PyInstaller
    PASTA_BASE = os.path.dirname(sys.executable)
else:
    PASTA_BASE = os.path.dirname(os.path.abspath(__file__))

CAMINHO_BANCO = os.path.join(PASTA_BASE, "schulz_mvp.db")
PASTA_SAIDA = os.path.join(PASTA_BASE, "certificados_emitidos")

# Mapa de células do modelo "Registro de Calibração" (documentado no relatório da AV 01).
# Se o layout da Schulz mudar, só este bloco precisa ser ajustado.
ABA_REGISTRO = "Registro"
ABA_COMPLEMENTO = "Complemento"
CELULAS = {
    "data": "C5",
    "tecnico": "C9",
    "codigo": "C18",
    "denominacao": "C20",
    "fabricante": "C24",
    "cliente": "C7",
    "os": "H7",
}
CEL_COMPL_NOME_TECNICO = "B76"
CEL_COMPL_MATRICULA = "B77"
LINHA_INICIAL_RESULTADOS = 29
LINHA_FINAL_RESULTADOS = 120
COL_PARAM, COL_NOMINAL, COL_TOL_MAIS, COL_TOL_MENOS, COL_MEDIDA1, COL_MEDIDA2 = "B", "C", "D", "E", "F", "G"
BRANCAS_PARA_PARAR = 5                      # RH-19

ERROS_FORMULA = {"#NAME?", "#VALUE!", "#VALUE?", "#REF!", "#DIV/0!", "#N/A", "#NULL!", "#NUM!"}
PLACEHOLDERS = {"", "-", "--", "---", "----", "n/a", "nao consta", "não consta"}
DIAS_SEMANA = ("segunda", "terça", "terca", "quarta", "quinta", "sexta", "sábado", "sabado", "domingo",
               "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")

DDL = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS tecnico (
    id_tecnico INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_tecnico TEXT NOT NULL,
    matricula TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL,
    setor TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS equipamento (
    id_equipamento INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_tag TEXT NOT NULL UNIQUE,
    nome_equipamento TEXT NOT NULL,
    fabricante TEXT NOT NULL,
    modelo TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS medicao (
    id_medicao INTEGER PRIMARY KEY AUTOINCREMENT,
    id_equipamento INTEGER NOT NULL,
    id_tecnico INTEGER NOT NULL,
    parametro_medido TEXT NOT NULL,
    valor_nominal REAL NOT NULL,
    tolerancia_min REAL NOT NULL,
    tolerancia_max REAL NOT NULL,
    valor_obtido REAL NOT NULL,
    status_resultado TEXT NOT NULL CHECK (status_resultado IN ('APROVADO', 'REPROVADO')),
    data_medicao DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_equipamento) REFERENCES equipamento (id_equipamento)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (id_tecnico) REFERENCES tecnico (id_tecnico)
        ON DELETE RESTRICT ON UPDATE CASCADE
);
-- Tabela auxiliar do MVP final: log de linhagem/auditoria (RF-13 / RNF-03 da AV 01)
CREATE TABLE IF NOT EXISTS log_ingestao (
    id_log INTEGER PRIMARY KEY AUTOINCREMENT,
    data_hora TEXT NOT NULL,
    arquivo TEXT NOT NULL,
    resultado TEXT NOT NULL,
    detalhe TEXT
);
"""


class ErroBanco(Exception):
    """Erro de banco traduzido para mensagem clara."""


# ----------------------------------------------------------------------------
# SANEAMENTO (regras RH da AV 01)
# ----------------------------------------------------------------------------
def limpar_texto(valor) -> Optional[str]:
    """RH-01 (trim/colapso de espaços), RH-02 (barra dupla), RH-04 (espaço = nulo),
    RH-15 (erro de fórmula = nulo) e remoção de caracteres de controle."""
    if valor is None:
        return None
    if isinstance(valor, datetime):
        return valor.isoformat(sep=" ")
    s = str(valor).replace("\\\\", "-")
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"[\x00-\x1f\x7f]", "", s).strip()
    if s == "" or s.upper() in ERROS_FORMULA:
        return None
    return s


def eh_placeholder(texto: Optional[str]) -> bool:
    return (texto is None or texto.strip().lower() in PLACEHOLDERS
            or re.fullmatch(r"-+", texto.strip()) is not None)


def texto_ou_none(valor) -> Optional[str]:
    s = limpar_texto(valor)
    return None if eh_placeholder(s) else s


def parse_numero(valor) -> Optional[float]:
    """Converte número em texto brasileiro ('6,075', '20,4°') em float; inválido -> None."""
    if valor is None or isinstance(valor, bool):
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    s = limpar_texto(valor)
    if s is None:
        return None
    s = re.sub(r"[°ºmM\s]", "", s) if re.search(r"\d", s) else s
    if "," in s and "." in s:
        s = s.replace(".", "")
    s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def parse_data(valor) -> Optional[datetime]:
    """RH-08 (placeholder 00/00/0000 -> nulo), RH-09 (dia da semana no lugar da data -> nulo),
    RH-11 (devolve datetime, gravado depois em ISO 8601)."""
    if isinstance(valor, datetime):
        return valor
    s = limpar_texto(valor)
    if s is None:
        return None
    if re.fullmatch(r"0+[/.-]0+[/.-]0+", s):
        return None
    if any(d in s.lower() for d in DIAS_SEMANA):
        return None
    for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def normalizar_chave(texto: str) -> str:
    """RH-03: minúsculas, sem acento, sem pontuação; 'jr' -> 'junior'."""
    s = unicodedata.normalize("NFKD", texto)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return " ".join("junior" if t == "jr" else t for t in s.split())


def _tok_compat(x: str, y: str) -> bool:
    return x == y or (len(x) == 1 and y.startswith(x)) or (len(y) == 1 and x.startswith(y))


def nomes_compativeis(a: str, b: str) -> bool:
    """RH-12: 'Jose Alcides Rosa Junior' == 'José A. Rosa Jr' (mesma pessoa)."""
    ta, tb = normalizar_chave(a).split(), normalizar_chave(b).split()
    if not ta or not tb:
        return False
    if ta == tb:
        return True
    if len(ta) < 2 or len(tb) < 2 or ta[0] != tb[0] or ta[-1] != tb[-1]:
        return False
    curto, longo = sorted([ta[1:-1], tb[1:-1]], key=len)
    return all(any(_tok_compat(t, u) for u in longo) for t in curto)


def calcular_status(nominal: float, tol_min: float, tol_max: float, obtido: float) -> str:
    """Regra da AV 03: APROVADO se nominal+tol_min <= obtido <= nominal+tol_max (6 casas decimais)."""
    inf = round(nominal + tol_min, 6)
    sup = round(nominal + tol_max, 6)
    return "APROVADO" if inf <= round(obtido, 6) <= sup else "REPROVADO"



# ----------------------------------------------------------------------------
# FORMATO "STRICT OPEN XML" (as planilhas originais da Schulz usam este formato)
# ----------------------------------------------------------------------------
_NS_STRICT = [
    (b"http://purl.oclc.org/ooxml/spreadsheetml/main", b"http://schemas.openxmlformats.org/spreadsheetml/2006/main"),
    (b"http://purl.oclc.org/ooxml/officeDocument/relationships",
     b"http://schemas.openxmlformats.org/officeDocument/2006/relationships"),
    (b"http://purl.oclc.org/ooxml/drawingml/main", b"http://schemas.openxmlformats.org/drawingml/2006/main"),
]


def eh_strict(caminho: str) -> bool:
    """True se o .xlsx foi salvo como 'Strict Open XML' (o openpyxl não lê esse formato)."""
    try:
        with zipfile.ZipFile(caminho) as z:
            return b'conformance="strict"' in z.read("xl/workbook.xml")
    except Exception:
        return False


def strict_para_comum(caminho: str) -> io.BytesIO:
    """Reescreve os namespaces do formato Strict para o formato comum, em memória (o arquivo original não muda)."""
    saida = io.BytesIO()
    with zipfile.ZipFile(caminho) as zin, zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            dados = zin.read(item.filename)
            if item.filename.endswith((".xml", ".rels")):
                for strict, comum in _NS_STRICT:
                    dados = dados.replace(strict, comum)
                dados = dados.replace(b' conformance="strict"', b"")
            zout.writestr(item, dados)
    saida.seek(0)
    return saida

# ----------------------------------------------------------------------------
# LEITURA DA PLANILHA
# ----------------------------------------------------------------------------
@dataclass
class LinhaMedicao:
    parametro: str
    nominal: float
    tol_min: float
    tol_max: float
    medidas: List[float]

    @property
    def obtido(self) -> float:
        return sum(self.medidas) / len(self.medidas)   # média das repetições (como no certificado)


@dataclass
class EventoLido:
    arquivo: str
    codigo: Optional[str] = None
    denominacao: Optional[str] = None
    fabricante: Optional[str] = None
    tecnico: Optional[str] = None
    matricula: Optional[str] = None
    data: Optional[datetime] = None
    cliente: Optional[str] = None
    os: Optional[str] = None
    linhas: List[LinhaMedicao] = field(default_factory=list)
    avisos: List[str] = field(default_factory=list)
    motivo_descarte: Optional[str] = None


def _aba_so_erros(ws) -> bool:
    valores = [c for linha in ws.iter_rows(max_row=200) for c in linha if c.value is not None]
    return bool(valores) and all(str(c.value).strip().upper() in ERROS_FORMULA for c in valores)


def ler_planilha(caminho: str) -> EventoLido:
    ev = EventoLido(arquivo=os.path.basename(caminho))
    if openpyxl is None:
        raise ErroBanco("Biblioteca 'openpyxl' não encontrada. Instale com: pip install openpyxl")
    try:
        strict = eh_strict(caminho)
        wb = openpyxl.load_workbook(strict_para_comum(caminho) if strict else caminho, data_only=True)
    except Exception as exc:
        ev.motivo_descarte = f"arquivo ilegível ({type(exc).__name__})"
        return ev
    if strict:
        ev.avisos.append("arquivo no formato Excel 'Strict Open XML': convertido automaticamente para leitura")

    for ws in wb.worksheets:                                   # RH-16
        if _aba_so_erros(ws):
            ev.avisos.append(f"aba '{ws.title}' descartada: 100% erro de fórmula (RH-16)")

    if ABA_REGISTRO not in wb.sheetnames:
        ev.motivo_descarte = f"modelo não reconhecido (aba '{ABA_REGISTRO}' ausente)"
        return ev
    ws = wb[ABA_REGISTRO]

    ev.codigo = texto_ou_none(ws[CELULAS["codigo"]].value)
    ev.denominacao = texto_ou_none(ws[CELULAS["denominacao"]].value)
    ev.fabricante = texto_ou_none(ws[CELULAS["fabricante"]].value)
    ev.tecnico = texto_ou_none(ws[CELULAS["tecnico"]].value)
    ev.cliente = texto_ou_none(ws[CELULAS["cliente"]].value)
    ev.os = texto_ou_none(ws[CELULAS["os"]].value)
    ev.data = parse_data(ws[CELULAS["data"]].value)

    if ev.os is None:
        ev.avisos.append("OS ausente: registrado como pendência cadastral (RH-05)")
    if ev.fabricante is None:
        ev.avisos.append("fabricante ausente/'Não consta': gravado como 'Não consta' (RH-05)")
    if ev.data is None:
        ev.avisos.append("data da calibração ausente ou inválida: será usada a data da importação (RH-08/RH-09)")

    if ABA_COMPLEMENTO in wb.sheetnames and ev.tecnico:
        wc = wb[ABA_COMPLEMENTO]
        nome_c = texto_ou_none(wc[CEL_COMPL_NOME_TECNICO].value)
        if nome_c and nome_compativel_ok(ev.tecnico, nome_c):
            ev.matricula = texto_ou_none(wc[CEL_COMPL_MATRICULA].value)

    brancas = 0
    for r in range(LINHA_INICIAL_RESULTADOS, LINHA_FINAL_RESULTADOS + 1):
        cel = {k: ws[f"{c}{r}"].value for k, c in (("p", COL_PARAM), ("n", COL_NOMINAL), ("tp", COL_TOL_MAIS),
                                                   ("tm", COL_TOL_MENOS), ("m1", COL_MEDIDA1), ("m2", COL_MEDIDA2))}
        param = texto_ou_none(cel["p"])
        if param is not None and normalizar_chave(param).startswith("parametro avaliado"):
            continue                                  # linha de cabeçalho da tabela de resultados
        nums = {k: parse_numero(cel[k]) for k in ("n", "tp", "tm", "m1", "m2")}
        if param is None and all(v is None for v in nums.values()):   # RH-04 / RH-19
            brancas += 1
            if brancas >= BRANCAS_PARA_PARAR:
                break
            continue
        brancas = 0
        medidas = [m for m in (nums["m1"], nums["m2"]) if m is not None]
        if param is None or nums["n"] is None or nums["tp"] is None or nums["tm"] is None or not medidas:
            ev.avisos.append(f"linha {r} descartada: dado incompleto ou inválido (RH-04/RH-15)")
            continue
        tol_max, tol_min = max(nums["tp"], nums["tm"]), min(nums["tp"], nums["tm"])
        if tol_min > 0:                       # Tol. - informada como módulo (ex.: 0,010)
            tol_min = -tol_min
        ev.linhas.append(LinhaMedicao(param, nums["n"], tol_min, tol_max, medidas))

    # RH-18b: arquivo-modelo vazio
    if not ev.linhas and ev.codigo is None and ev.tecnico is None and ev.data is None:
        ev.motivo_descarte = "arquivo-modelo sem dados (somente placeholders) (RH-18b)"
    elif ev.codigo is None:
        ev.motivo_descarte = "código do instrumento ausente: impossível identificar o equipamento"
    elif not ev.linhas:
        ev.motivo_descarte = "nenhuma linha de medição válida encontrada"
    return ev


def nome_compativel_ok(a: str, b: str) -> bool:
    return nomes_compativeis(a, b)


# ----------------------------------------------------------------------------
# BANCO DE DADOS
# ----------------------------------------------------------------------------
class BancoSchulz:
    def __init__(self, caminho: str = CAMINHO_BANCO):
        self.caminho = caminho
        with self.conectar() as con:
            con.executescript(DDL)

    @contextmanager
    def conectar(self):
        con = sqlite3.connect(self.caminho)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        try:
            yield con
            con.commit()
        except sqlite3.IntegrityError as exc:
            con.rollback()
            raise ErroBanco(f"Violação de integridade: {exc}") from exc
        except sqlite3.Error as exc:
            con.rollback()
            raise ErroBanco(f"Erro SQL: {exc}") from exc
        finally:
            con.close()

    # -- ingestão ---------------------------------------------------------
    def _registrar_log(self, con, arquivo, resultado, detalhe):
        con.execute("INSERT INTO log_ingestao (data_hora, arquivo, resultado, detalhe) VALUES (?,?,?,?)",
                    (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), arquivo, resultado, detalhe))

    def _resolver_tecnico(self, con, ev: EventoLido) -> int:
        nome = ev.tecnico or "Não identificado"
        for row in con.execute("SELECT id_tecnico, nome_tecnico, matricula FROM tecnico"):
            if nomes_compativeis(nome, row["nome_tecnico"]):          # RH-12
                # mantém no cadastro a grafia mais completa (ex.: "Jose Alcides Rosa Junior" e não "José A. Rosa Jr")
                if ev.tecnico and len(normalizar_chave(nome)) > len(normalizar_chave(row["nome_tecnico"])):
                    con.execute("UPDATE tecnico SET nome_tecnico=? WHERE id_tecnico=?", (nome, row["id_tecnico"]))
                if ev.matricula and row["matricula"].startswith("PEND-"):   # completa matrícula pendente
                    livre = con.execute("SELECT 1 FROM tecnico WHERE matricula=?", (ev.matricula,)).fetchone()
                    if not livre:
                        con.execute("UPDATE tecnico SET matricula=? WHERE id_tecnico=?",
                                    (ev.matricula, row["id_tecnico"]))
                return row["id_tecnico"]
        matricula = ev.matricula or "PEND-%08X" % zlib.crc32(normalizar_chave(nome).encode())
        if ev.matricula is None:
            ev.avisos.append(f"matrícula do técnico não encontrada: gravada como {matricula} (RH-05)")
        cur = con.execute(
            "INSERT INTO tecnico (nome_tecnico, matricula, email, setor) VALUES (?,?,?,?)",
            (nome, matricula, "Não informado", "Metrologia"))
        return cur.lastrowid

    def _resolver_equipamento(self, con, ev: EventoLido) -> int:
        row = con.execute("SELECT id_equipamento FROM equipamento WHERE codigo_tag = ?", (ev.codigo,)).fetchone()
        if row:
            return row["id_equipamento"]
        cur = con.execute(
            "INSERT INTO equipamento (codigo_tag, nome_equipamento, fabricante, modelo) VALUES (?,?,?,?)",
            (ev.codigo, ev.denominacao or "Não informado", ev.fabricante or "Não consta", "Não se aplica"))
        return cur.lastrowid

    def gravar_evento(self, ev: EventoLido) -> dict:
        """Grava um evento saneado. Devolve um resumo para a interface."""
        resumo = {"arquivo": ev.arquivo, "gravadas": 0, "duplicadas": 0, "avisos": ev.avisos, "descartado": None}
        if ev.motivo_descarte:
            resumo["descartado"] = ev.motivo_descarte
            with self.conectar() as con:
                self._registrar_log(con, ev.arquivo, "DESCARTADO", ev.motivo_descarte)
            return resumo
        data_iso = (ev.data or datetime.now())
        data_txt = data_iso.strftime("%Y-%m-%d") if (data_iso.hour, data_iso.minute, data_iso.second) == (0, 0, 0) \
            else data_iso.strftime("%Y-%m-%d %H:%M:%S")
        with self.conectar() as con:
            id_t = self._resolver_tecnico(con, ev)
            id_e = self._resolver_equipamento(con, ev)
            for ln in ev.linhas:
                existe = con.execute(
                    "SELECT 1 FROM medicao WHERE id_equipamento=? AND id_tecnico=? AND data_medicao=? "
                    "AND parametro_medido=?", (id_e, id_t, data_txt, ln.parametro)).fetchone()
                if existe:                                                # RH-18 (deduplicação)
                    resumo["duplicadas"] += 1
                    continue
                status = calcular_status(ln.nominal, ln.tol_min, ln.tol_max, ln.obtido)
                con.execute(
                    "INSERT INTO medicao (id_equipamento, id_tecnico, parametro_medido, valor_nominal, "
                    "tolerancia_min, tolerancia_max, valor_obtido, status_resultado, data_medicao) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (id_e, id_t, ln.parametro, ln.nominal, ln.tol_min, ln.tol_max, round(ln.obtido, 6), status, data_txt))
                resumo["gravadas"] += 1
            detalhe = f"{resumo['gravadas']} gravadas, {resumo['duplicadas']} duplicadas; " + "; ".join(ev.avisos)
            self._registrar_log(con, ev.arquivo, "OK", detalhe)
        return resumo

    def ingerir(self, caminho: str) -> dict:
        return self.gravar_evento(ler_planilha(caminho))

    # -- consultas --------------------------------------------------------
    def listar_equipamentos(self):
        with self.conectar() as con:
            return [dict(r) for r in con.execute(
                "SELECT e.codigo_tag, e.nome_equipamento, COUNT(m.id_medicao) AS total, "
                "COALESCE(SUM(m.status_resultado='APROVADO'),0) AS aprovadas, "
                "COALESCE(SUM(m.status_resultado='REPROVADO'),0) AS reprovadas "
                "FROM equipamento e LEFT JOIN medicao m ON m.id_equipamento = e.id_equipamento "
                "GROUP BY e.id_equipamento ORDER BY e.codigo_tag")]

    def datas_do_equipamento(self, codigo_tag: str):
        with self.conectar() as con:
            return [r[0] for r in con.execute(
                "SELECT DISTINCT date(m.data_medicao) FROM medicao m JOIN equipamento e "
                "ON e.id_equipamento=m.id_equipamento WHERE e.codigo_tag=? ORDER BY 1 DESC", (codigo_tag,))]

    def dados_certificado(self, codigo_tag: str, data: Optional[str] = None) -> Optional[dict]:
        """Motor de emissão: JOIN medicao + equipamento + tecnico (parâmetros sempre vinculados)."""
        datas = self.datas_do_equipamento(codigo_tag)
        if not datas:
            return None
        data = data or datas[0]
        with self.conectar() as con:
            rows = [dict(r) for r in con.execute(
                "SELECT e.codigo_tag, e.nome_equipamento, e.fabricante, e.modelo, t.nome_tecnico, t.matricula, "
                "t.setor, m.parametro_medido, m.valor_nominal, m.tolerancia_min, m.tolerancia_max, "
                "m.valor_obtido, m.status_resultado, m.data_medicao "
                "FROM medicao m JOIN equipamento e ON e.id_equipamento = m.id_equipamento "
                "JOIN tecnico t ON t.id_tecnico = m.id_tecnico "
                "WHERE e.codigo_tag = ? AND date(m.data_medicao) = ? ORDER BY m.id_medicao", (codigo_tag, data))]
        if not rows:
            return None
        for r in rows:
            r["lim_inf"] = round(r["valor_nominal"] + r["tolerancia_min"], 6)
            r["lim_sup"] = round(r["valor_nominal"] + r["tolerancia_max"], 6)
            r["erro"] = round(r["valor_obtido"] - r["valor_nominal"], 6)
        aprov = sum(r["status_resultado"] == "APROVADO" for r in rows)
        return {"cabecalho": rows[0], "data": data, "linhas": rows, "aprovadas": aprov,
                "reprovadas": len(rows) - aprov,
                "resultado_final": "APROVADO" if aprov == len(rows) else "REPROVADO"}


# ----------------------------------------------------------------------------
# EMISSÃO (TXT + HTML)
# ----------------------------------------------------------------------------
def certificado_txt(d: dict) -> str:
    c = d["cabecalho"]
    L = ["=" * 78, "RESULTADO DE CALIBRAÇÃO - SCHULZ S.A. (minuta gerada pelo MVP)", "=" * 78,
         f"Instrumento : {c['nome_equipamento']}  (código {c['codigo_tag']})",
         f"Fabricante  : {c['fabricante']}",
         f"Data        : {d['data']}",
         f"Técnico     : {c['nome_tecnico']}  (matrícula {c['matricula']})",
         "-" * 78,
         f"{'Parâmetro':<20}{'Nominal':>9}{'Lim.Inf':>9}{'Lim.Sup':>9}{'Obtido':>9}{'Erro':>9}  Status",
         "-" * 78]
    for r in d["linhas"]:
        L.append(f"{r['parametro_medido']:<20}{r['valor_nominal']:>9.3f}{r['lim_inf']:>9.3f}{r['lim_sup']:>9.3f}"
                 f"{r['valor_obtido']:>9.3f}{r['erro']:>9.3f}  {r['status_resultado']}")
    L += ["-" * 78, f"Resumo: {d['aprovadas']} aprovada(s) / {d['reprovadas']} reprovada(s)",
          f"RESULTADO FINAL: {d['resultado_final']}",
          "Valores em mm. Obtido = média das medições. Número do certificado a ser atribuído pela Schulz.",
          "Critério: APROVADO se (nominal + tol-) <= obtido <= (nominal + tol+). Regra a validar com a Schulz."]
    return "\n".join(L)


def certificado_html(d: dict) -> str:
    c = d["cabecalho"]
    esc = html.escape
    linhas = "".join(
        f"<tr><td>{esc(r['parametro_medido'])}</td><td>{r['valor_nominal']:.3f}</td><td>{r['lim_inf']:.3f}</td>"
        f"<td>{r['lim_sup']:.3f}</td><td>{r['valor_obtido']:.3f}</td><td>{r['erro']:.3f}</td>"
        f"<td class='{r['status_resultado']}'>{r['status_resultado']}</td></tr>" for r in d["linhas"])
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Calibração {esc(c['codigo_tag'])}</title>
<style>body{{font-family:Arial,sans-serif;margin:32px;color:#1a1a1a}}h1{{font-size:20px;color:#003a70}}
table{{border-collapse:collapse;width:100%;margin-top:12px}}td,th{{border:1px solid #bbb;padding:5px 8px;font-size:13px;text-align:right}}
td:first-child,th:first-child{{text-align:left}}th{{background:#003a70;color:#fff}}
.APROVADO{{color:#0a7a2f;font-weight:bold}}.REPROVADO{{color:#b00020;font-weight:bold}}
.final{{margin-top:16px;font-size:18px;font-weight:bold}}small{{color:#555}}</style></head><body>
<h1>Resultado de Calibração — Schulz S.A. (minuta gerada pelo MVP)</h1>
<p><b>Instrumento:</b> {esc(c['nome_equipamento'])} (código {esc(c['codigo_tag'])})<br>
<b>Fabricante:</b> {esc(c['fabricante'])}<br><b>Data:</b> {esc(d['data'])}<br>
<b>Técnico:</b> {esc(c['nome_tecnico'])} (matrícula {esc(c['matricula'])})</p>
<table><tr><th>Parâmetro</th><th>Nominal</th><th>Lim. inf.</th><th>Lim. sup.</th><th>Obtido</th><th>Erro</th><th>Status</th></tr>{linhas}</table>
<p>Resumo: {d['aprovadas']} aprovada(s) / {d['reprovadas']} reprovada(s)</p>
<p class="final">Resultado final: <span class="{d['resultado_final']}">{d['resultado_final']}</span></p>
<p><small>Valores em mm. Obtido = média das medições. Número do certificado a ser atribuído pela Schulz.
Critério: APROVADO se (nominal + tol-) ≤ obtido ≤ (nominal + tol+) — regra a validar com a Schulz.</small></p>
</body></html>"""


def emitir_certificado(banco: BancoSchulz, codigo_tag: str, data: Optional[str] = None,
                       pasta: str = PASTA_SAIDA) -> dict:
    d = banco.dados_certificado(codigo_tag, data)
    if d is None:
        raise ValueError(f"Nenhuma medição encontrada para o equipamento '{codigo_tag}'.")
    os.makedirs(pasta, exist_ok=True)
    base = f"certificado_{re.sub(r'[^0-9A-Za-z_.-]', '_', codigo_tag)}_{d['data']}"
    caminho_txt, caminho_html = os.path.join(pasta, base + ".txt"), os.path.join(pasta, base + ".html")
    with open(caminho_txt, "w", encoding="utf-8") as f:
        f.write(certificado_txt(d))
    with open(caminho_html, "w", encoding="utf-8") as f:
        f.write(certificado_html(d))
    d.update(arquivo_txt=caminho_txt, arquivo_html=caminho_html)
    return d


# ----------------------------------------------------------------------------
# INTERFACE (tkinter) E LINHA DE COMANDO
# ----------------------------------------------------------------------------
def abrir_interface():
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext, ttk

    banco = BancoSchulz()
    raiz = tk.Tk()
    raiz.title("Schulz - Calibração (MVP Grupo 23)")
    raiz.geometry("860x600")

    topo = ttk.Frame(raiz, padding=8)
    topo.pack(fill="x")
    saida = scrolledtext.ScrolledText(raiz, font=("Consolas", 9), wrap="none")
    saida.pack(fill="both", expand=True, padx=8, pady=8)
    combo_var = tk.StringVar()
    combo = ttk.Combobox(topo, textvariable=combo_var, width=40, state="readonly")

    def escrever(txt):
        saida.insert("end", txt + "\n")
        saida.see("end")

    def atualizar_lista():
        itens = [f"{e['codigo_tag']} - {e['nome_equipamento']}" for e in banco.listar_equipamentos()]
        combo["values"] = itens
        if itens and not combo_var.get():
            combo.current(0)

    def importar():
        arquivos = filedialog.askopenfilenames(title="Selecione as planilhas",
                                               filetypes=[("Planilhas Excel", "*.xlsx *.xlsm")])
        for caminho in arquivos:
            try:
                r = banco.ingerir(caminho)
            except ErroBanco as exc:
                escrever(f"[ERRO] {os.path.basename(caminho)}: {exc}")
                continue
            if r["descartado"]:
                escrever(f"[DESCARTADO] {r['arquivo']}: {r['descartado']}")
            else:
                escrever(f"[OK] {r['arquivo']}: {r['gravadas']} medição(ões) gravada(s), "
                         f"{r['duplicadas']} duplicada(s) ignorada(s)")
            for a in r["avisos"]:
                escrever(f"      - {a}")
        atualizar_lista()

    def emitir():
        if not combo_var.get():
            messagebox.showinfo("Emissão", "Importe uma planilha e selecione um equipamento.")
            return
        tag = combo_var.get().split(" - ")[0]
        try:
            d = emitir_certificado(banco, tag)
        except (ValueError, ErroBanco) as exc:
            messagebox.showerror("Emissão", str(exc))
            return
        escrever("\n" + certificado_txt(d))
        escrever(f"\nArquivos gerados em: {os.path.dirname(d['arquivo_html'])}")
        try:
            os.startfile(d["arquivo_html"])           # Windows
        except AttributeError:
            pass

    ttk.Button(topo, text="1. Importar planilha(s)...", command=importar).pack(side="left", padx=4)
    combo.pack(side="left", padx=8)
    ttk.Button(topo, text="2. Emitir certificado", command=emitir).pack(side="left", padx=4)
    atualizar_lista()
    escrever("Pronto. Use '1. Importar planilha(s)' e depois '2. Emitir certificado'.")
    raiz.mainloop()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="MVP Schulz - ingestão e emissão de certificados de calibração")
    ap.add_argument("--ingerir", nargs="+", metavar="ARQ", help="planilhas .xlsx/.xlsm a importar")
    ap.add_argument("--emitir", metavar="TAG", help="código/TAG do equipamento a certificar")
    ap.add_argument("--data", help="data da calibração (AAAA-MM-DD); padrão: a mais recente")
    ap.add_argument("--listar", action="store_true", help="lista equipamentos e resumo de status")
    ap.add_argument("--db", default=CAMINHO_BANCO, help="caminho do banco SQLite")
    a = ap.parse_args(argv)

    if not (a.ingerir or a.emitir or a.listar):
        try:
            abrir_interface()
            return 0
        except ImportError:
            ap.print_help()
            return 1

    banco = BancoSchulz(a.db)
    try:
        for caminho in a.ingerir or []:
            r = banco.ingerir(caminho)
            print(f"{r['arquivo']}: " + (f"DESCARTADO - {r['descartado']}" if r["descartado"]
                  else f"{r['gravadas']} gravada(s), {r['duplicadas']} duplicada(s)"))
            for av in r["avisos"]:
                print("   -", av)
        if a.listar:
            for e in banco.listar_equipamentos():
                print(f"{e['codigo_tag']:<12}{e['nome_equipamento']:<28}"
                      f"{e['total']} medições ({e['aprovadas']} aprov. / {e['reprovadas']} reprov.)")
        if a.emitir:
            d = emitir_certificado(banco, a.emitir, a.data)
            print(certificado_txt(d))
            print("\nArquivos:", d["arquivo_txt"], "|", d["arquivo_html"])
    except (ErroBanco, ValueError) as exc:
        print("ERRO:", exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
