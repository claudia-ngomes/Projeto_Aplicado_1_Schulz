# -*- coding: utf-8 -*-
"""Plano de testes automatizado do MVP (AV 04). Execute: python testes/test_mvp.py"""
import importlib.util
import os
import sqlite3
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
spec = importlib.util.spec_from_file_location("gerador", os.path.join(RAIZ, "07_gerador_certificado.py"))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

sys.path.insert(0, AQUI)
import gerar_planilhas_teste as gp


class TestRegrasUnitarias(unittest.TestCase):
    def test_limpeza_texto(self):
        self.assertIsNone(g.limpar_texto("   "))                      # RH-04
        self.assertIsNone(g.limpar_texto("#NAME?"))                    # RH-15
        self.assertEqual(g.limpar_texto("  Usinagem   I "), "Usinagem I")   # RH-01
        self.assertEqual(g.limpar_texto("4\\\\26"), "4-26")            # RH-02

    def test_datas(self):
        self.assertIsNone(g.parse_data("00/00/0000"))                  # RH-08
        self.assertIsNone(g.parse_data("de 19/08/Wednesday"))          # RH-09
        self.assertEqual(g.parse_data("21/11/2026").year, 2026)

    def test_numeros(self):
        self.assertEqual(g.parse_numero("6,075"), 6.075)
        self.assertEqual(g.parse_numero("20,4°"), 20.4)
        self.assertIsNone(g.parse_numero("#VALUE!"))

    def test_nomes(self):                                             # RH-12
        self.assertTrue(g.nomes_compativeis("Jose Alcides Rosa Junior", "José A. Rosa Jr"))
        self.assertFalse(g.nomes_compativeis("Jose Alcides Rosa Junior", "Maria Souza"))

    def test_status(self):
        self.assertEqual(g.calcular_status(6.075, -0.010, 0.010, 6.079), "APROVADO")
        self.assertEqual(g.calcular_status(0.0, 0.0, 0.100, 0.430), "REPROVADO")
        self.assertEqual(g.calcular_status(6.075, -0.010, 0.010, 6.085), "APROVADO")   # limite


class TestFluxoCompleto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        gp.main(cls.tmp)
        cls.db = g.BancoSchulz(os.path.join(cls.tmp, "t.db"))
        cls.res = {n: cls.db.ingerir(os.path.join(cls.tmp, n)) for n in sorted(os.listdir(cls.tmp)) if n.endswith(".xlsx")}

    def test_reprovado(self):
        d = self.db.dados_certificado("703.1208")
        self.assertEqual((d["aprovadas"], d["reprovadas"]), (8, 6))   # idêntico à AV 02/AV 03
        self.assertEqual(d["resultado_final"], "REPROVADO")

    def test_aprovado(self):
        d = self.db.dados_certificado("703.1300")
        self.assertEqual(d["reprovadas"], 0)
        self.assertEqual(d["resultado_final"], "APROVADO")

    def test_sujo_saneado(self):
        r = self.res["03_Registro_sujo_703.1305.xlsx"]
        self.assertEqual(r["gravadas"], 6)                             # 21 linhas ' ' + 1 incompleta descartadas
        d = self.db.dados_certificado("703.1305")
        self.assertEqual(d["cabecalho"]["nome_equipamento"], "Dispositivo de controle")
        self.assertEqual(d["cabecalho"]["fabricante"], "Não consta")
        self.assertEqual(d["cabecalho"]["matricula"], "16858-0")
        self.assertTrue(any("ViK" in a for a in r["avisos"]))

    def test_tecnico_deduplicado(self):
        with sqlite3.connect(self.db.caminho) as con:
            self.assertEqual(con.execute("SELECT COUNT(*) FROM tecnico").fetchone()[0], 1)

    def test_modelo_vazio_descartado(self):
        self.assertIsNotNone(self.res["04_Modelo_vazio.xlsx"]["descartado"])
        with sqlite3.connect(self.db.caminho) as con:
            self.assertEqual(con.execute("SELECT COUNT(*) FROM equipamento").fetchone()[0], 3)

    def test_reimportacao_nao_duplica(self):
        r = self.db.ingerir(os.path.join(self.tmp, "01_Registro_703.1208_reprovado.xlsx"))
        self.assertEqual((r["gravadas"], r["duplicadas"]), (0, 14))

    def test_emissao_arquivos(self):
        d = g.emitir_certificado(self.db, "703.1208", pasta=os.path.join(self.tmp, "out"))
        self.assertTrue(os.path.exists(d["arquivo_html"]) and os.path.exists(d["arquivo_txt"]))

    def test_equipamento_inexistente(self):
        with self.assertRaises(ValueError):
            g.emitir_certificado(self.db, "000.0000", pasta=os.path.join(self.tmp, "out"))



class TestFormatoStrict(unittest.TestCase):
    """Simula o formato 'Strict Open XML' (usado nas planilhas originais da Schulz)."""

    @staticmethod
    def _tornar_strict(origem, destino):
        import zipfile
        with zipfile.ZipFile(origem) as zin, zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                dados = zin.read(item.filename)
                if item.filename.endswith((".xml", ".rels")):
                    for strict, comum in g._NS_STRICT:
                        dados = dados.replace(comum, strict)
                    if item.filename == "xl/workbook.xml":
                        dados = dados.replace(b"<workbook ", b'<workbook conformance="strict" ', 1)
                zout.writestr(item, dados)

    def test_strict_e_lido(self):
        tmp = tempfile.mkdtemp()
        gp.main(tmp)
        strict = os.path.join(tmp, "strict.xlsx")
        self._tornar_strict(os.path.join(tmp, "01_Registro_703.1208_reprovado.xlsx"), strict)
        self.assertTrue(g.eh_strict(strict))
        db = g.BancoSchulz(os.path.join(tmp, "s.db"))
        r = db.ingerir(strict)
        self.assertEqual(r["gravadas"], 14)
        self.assertTrue(any("Strict" in a for a in r["avisos"]))
        d = db.dados_certificado("703.1208")
        self.assertEqual((d["aprovadas"], d["reprovadas"]), (8, 6))

    def test_placeholder_com_varios_tracos(self):
        self.assertIsNone(g.texto_ou_none("-----"))
        self.assertIsNone(g.texto_ou_none("--------"))


class TestNomeCompleto(unittest.TestCase):
    def test_grafia_mais_completa_prevalece(self):
        """RH-12: se a grafia abreviada chegar primeiro, o cadastro passa a ter o nome completo."""
        tmp = tempfile.mkdtemp()
        gp.main(tmp)
        db = g.BancoSchulz(os.path.join(tmp, "n.db"))
        db.ingerir(os.path.join(tmp, "03_Registro_sujo_703.1305.xlsx"))      # "José A. Rosa Jr"
        db.ingerir(os.path.join(tmp, "01_Registro_703.1208_reprovado.xlsx"))  # "Jose Alcides Rosa Junior"
        with sqlite3.connect(db.caminho) as con:
            nomes = [r[0] for r in con.execute("SELECT nome_tecnico FROM tecnico")]
        self.assertEqual(nomes, ["Jose Alcides Rosa Junior"])



if __name__ == "__main__":
    unittest.main(verbosity=2)
