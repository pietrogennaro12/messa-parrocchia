# -*- coding: utf-8 -*-
"""Grandezza del testo dei canti: tre livelli, strofe lunghe divise, nessun testo perso."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pptx import Presentation

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parent))

from messa import config                                              # noqa: E402
from messa import impaginazione as imp                                # noqa: E402
from messa.canti import ArchivioCanti                                 # noqa: E402
from messa.generatore import prepara_piano                            # noqa: E402
from messa.liturgia import Liturgia                                   # noqa: E402
from messa.pptx_builder import GRANDEZZE_CANTI, GRANDEZZA_CANTI_PREDEFINITA, costruisci  # noqa: E402

PDF = QUI.parent / "archivi" / "canti.pdf"
STROFA_LUNGA = [["Accogli i nostri doni, Dio dell'universo,", "in questo misterioso incontro col Tuo Figlio,",
                 "Ti offriamo il pane che Tu ci dai:", "trasformalo in Te, Signor,", "e fa' che nel suo amore",
                 "ogni uomo ritrovi la speranza"]]
STROFA_CORTA = [["Alleluia, alleluia,", "alleluia, alleluia."]]


def righe(slides):
    return [r for parte, _ in slides for b in parte for r in b]


class TestLivelli(unittest.TestCase):
    def test_tre_livelli_e_predefinito(self):
        self.assertEqual(set(GRANDEZZE_CANTI), {"normale", "grande", "molto_grande"})
        self.assertEqual(GRANDEZZA_CANTI_PREDEFINITA, "grande")
        self.assertEqual(config.PREDEFINITA["canti_grandezza"], "grande")
        for nome, (minimo, massimo) in GRANDEZZE_CANTI.items():
            self.assertLess(minimo, massimo, nome)
        self.assertEqual(GRANDEZZE_CANTI["normale"], (34, 54))                   # esattamente com'era prima
        m = [GRANDEZZE_CANTI[k] for k in ("normale", "grande", "molto_grande")]
        self.assertTrue(m[0][0] < m[1][0] < m[2][0] and m[0][1] < m[1][1] < m[2][1])      # ogni livello e' piu' grande


class TestCalcolo(unittest.TestCase):
    def test_il_minimo_e_sempre_un_candidato_anche_fuori_dai_passi(self):
        # con passi di 4 da 62 si provano 62, 58, 54, 50, 46: il minimo 44 non e' sulla griglia, ma deve essere provato
        blocco = [["Una riga di prova abbastanza lunga da occupare diverse righe del testo " * 2]]
        for mx, mn in ((62, 44), (70, 52), (54, 34)):
            migliore = imp.migliore_dimensione(blocco, True, mx, mn, 4)
            esatto = next((s for s in list(range(mx, mn, -4)) + [mn] if imp.entra(blocco, s, True)), None)
            self.assertEqual(migliore, esatto)

    def test_strofa_che_entra_al_minimo_ma_non_sulla_griglia_non_viene_divisa(self):
        # costruisco una strofa che entra a 44 ma non a 46
        riga = "x" * 20
        for n in range(1, 40):
            blocco = [[riga + " " + "parola " * n]]
            if imp.entra(blocco, 44, True) and not imp.entra(blocco, 46, True):
                sl = imp.impagina_individuale([blocco[0:1]] if False else [blocco], True, 62, 44)
                self.assertEqual(len(sl), 1)                                    # una sola slide
                self.assertEqual(sl[0][1], 44)
                break
        else:
            self.skipTest("non ho trovato una strofa di prova al limite")

    def test_strofa_lunga_si_divide_e_ogni_parte_e_grande_almeno_quanto_il_minimo(self):
        for livello, (mn, mx) in GRANDEZZE_CANTI.items():
            sl = imp.impagina_individuale([STROFA_LUNGA], True, mx, mn)
            self.assertTrue(all(s >= mn for _, s in sl), livello)
            self.assertTrue(all(s <= mx for _, s in sl), livello)
            self.assertEqual(righe(sl), STROFA_LUNGA[0], livello)               # stesso testo, stesso ordine

    def test_piu_grande_il_livello_piu_slide(self):
        n = [len(imp.impagina_individuale([STROFA_LUNGA], True, mx, mn)) for mn, mx in
             (GRANDEZZE_CANTI[k] for k in ("normale", "grande", "molto_grande"))]
        self.assertLessEqual(n[0], n[1])
        self.assertLessEqual(n[1], n[2])
        self.assertLess(n[0], n[2])

    def test_strofa_corta_cresce_fino_al_massimo(self):
        for livello, (mn, mx) in GRANDEZZE_CANTI.items():
            sl = imp.impagina_individuale([STROFA_CORTA], True, mx, mn)
            self.assertEqual(len(sl), 1)
            self.assertLessEqual(sl[0][1], mx)
            self.assertGreaterEqual(sl[0][1], mx - 4, livello)                  # praticamente al massimo

    def test_le_parti_divise_possono_crescere_oltre_il_minimo(self):
        mn, mx = GRANDEZZE_CANTI["grande"]
        sl = imp.impagina_individuale([STROFA_LUNGA], True, mx, mn)
        self.assertGreater(len(sl), 1)
        self.assertTrue(any(s > mn for _, s in sl))                              # non tutte bloccate al minimo

    def test_nessuna_riga_si_spezza_a_meta(self):
        mn, mx = GRANDEZZE_CANTI["molto_grande"]
        sl = imp.impagina_individuale([STROFA_LUNGA], True, mx, mn)
        originali = set(STROFA_LUNGA[0])
        # una riga puo' andare a capo DENTRO la slide, ma non viene divisa tra due slide (le righe restano intere)
        self.assertTrue(all(r in originali for r in righe(sl)))


@unittest.skipUnless(PDF.exists(), "PDF dei canti non presente (non fa parte del repository)")
class TestTuttiICanti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canti = ArchivioCanti(PDF).canti

    def test_nessun_testo_perso_ne_riordinato_per_nessun_canto_e_livello(self):
        for livello, (mn, mx) in GRANDEZZE_CANTI.items():
            for c in self.canti:
                sl = imp.impagina_individuale([[b] for b in c["blocchi"]], True, mx, mn)
                originale = [r for b in c["blocchi"] for r in b]
                self.assertEqual(righe(sl), originale, f"{livello}: {c['titolo']}")

    def test_nessuna_slide_sotto_il_minimo_del_livello(self):
        for livello, (mn, mx) in GRANDEZZE_CANTI.items():
            for c in self.canti:
                for _, s in imp.impagina_individuale([[b] for b in c["blocchi"]], True, mx, mn):
                    self.assertGreaterEqual(s, mn, f"{livello}: {c['titolo']}")
                    self.assertLessEqual(s, mx)

    def test_il_livello_grande_non_ha_piu_slide_piccole(self):
        mn, mx = GRANDEZZE_CANTI["grande"]
        dim = [s for c in self.canti for _, s in imp.impagina_individuale([[b] for b in c["blocchi"]], True, mx, mn)]
        self.assertEqual(sum(s <= 38 for s in dim), 0)                           # prima erano circa un terzo

    def test_dimensione_media_cresce_con_il_livello(self):
        medie = {}
        for livello, (mn, mx) in GRANDEZZE_CANTI.items():
            dim = [s for c in self.canti for _, s in imp.impagina_individuale([[b] for b in c["blocchi"]], True, mx, mn)]
            medie[livello] = sum(dim) / len(dim)
        self.assertLess(medie["normale"], medie["grande"])
        self.assertLess(medie["grande"], medie["molto_grande"])
        self.assertGreaterEqual(medie["grande"] - medie["normale"], 6)           # differenza ben visibile

    def test_il_numero_di_slide_resta_ragionevole(self):
        mn, mx = GRANDEZZE_CANTI["grande"]
        for c in self.canti:
            n = len(imp.impagina_individuale([[b] for b in c["blocchi"]], True, mx, mn))
            self.assertLessEqual(n, 20, c["titolo"])


def dim_nel_file(percorso):
    p = Presentation(str(percorso))
    return [r.font.size.pt for s in p.slides for sh in s.shapes if sh.has_text_frame
            for para in sh.text_frame.paragraphs for r in para.runs if r.font.size and r.font.size.pt > 30]


class TestNelFile(unittest.TestCase):
    def _canto(self, grandezza, riempi=False):
        d = Path(tempfile.mkdtemp()) / "t.pptx"
        costruisci([{"tipo": "canto", "titolo": "Canto finale", "titolo_canto": "PROVA", "blocchi": STROFA_LUNGA + STROFA_CORTA,
                     "grandezza": grandezza}], "Aptos", "3FA34D", d, riempi)
        return dim_nel_file(d)

    def test_il_carattere_nel_file_rispetta_il_livello_con_grandezze_fisse(self):
        """Senza "riempi" il livello fissa minimo e massimo del corpo."""
        for livello, (mn, mx) in GRANDEZZE_CANTI.items():
            dim = self._canto(livello)
            self.assertTrue(dim)
            self.assertGreaterEqual(min(dim), mn, livello)
            self.assertLessEqual(max(dim), mx, livello)

    def test_con_riempi_il_livello_decide_solo_la_divisione(self):
        slide = {}
        for livello in GRANDEZZE_CANTI:
            d = Path(tempfile.mkdtemp()) / "t.pptx"
            costruisci([{"tipo": "canto", "titolo": "Canto finale", "titolo_canto": "PROVA", "blocchi": STROFA_LUNGA + STROFA_CORTA,
                         "grandezza": livello}], "Aptos", "3FA34D", d, True)
            slide[livello] = len(Presentation(str(d)).slides)
            self.assertGreaterEqual(min(dim_nel_file(d)), GRANDEZZE_CANTI[livello][0])     # mai sotto il minimo del livello
        self.assertLessEqual(slide["normale"], slide["grande"])
        self.assertLessEqual(slide["grande"], slide["molto_grande"])

    def test_livello_sconosciuto_usa_quello_predefinito(self):
        self.assertEqual(self._canto("boh"), self._canto(GRANDEZZA_CANTI_PREDEFINITA))

    def test_senza_indicazione_usa_il_predefinito(self):
        d = Path(tempfile.mkdtemp()) / "t.pptx"
        costruisci([{"tipo": "canto", "titolo": "Canto finale", "titolo_canto": "PROVA", "blocchi": STROFA_LUNGA}],
                   "Aptos", "3FA34D", d)
        mn, _ = GRANDEZZE_CANTI[GRANDEZZA_CANTI_PREDEFINITA]
        self.assertGreaterEqual(min(dim_nel_file(d)), mn)


class _ArchivioFinto:
    def per_id(self, i):
        return {"id": int(i), "titolo": f"CANTO {i}", "blocchi": STROFA_LUNGA}


class TestPiano(unittest.TestCase):
    def _piano(self, grandezza, **extra):
        cfg = dict(config.carica(), canti_grandezza=grandezza)
        lit = Liturgia(data=__import__("datetime").date(2026, 11, 8), nome="X")
        return prepara_piano(lit.data, {"canto_iniziale", "gloria", "canto_finale"},
                             {"iniziale": 1, "gloria": 2, "finale": 3}, lit, _ArchivioFinto(), None, cfg, None,
                             [{"id": 4, "dopo": "gloria", "etichetta": "Aggiuntivo"}])[0]

    def test_la_grandezza_arriva_a_tutti_i_canti_anche_a_quelli_aggiuntivi(self):
        for livello in GRANDEZZE_CANTI:
            canti = [v for v in self._piano(livello) if v["tipo"] == "canto"]
            self.assertEqual(len(canti), 4)                                       # iniziale, gloria, aggiuntivo, finale
            self.assertTrue(all(v["grandezza"] == livello for v in canti), livello)


class TestServizio(unittest.TestCase):
    def setUp(self):
        from messa.server import Servizio
        self.sv = Servizio(html_prova=str(QUI / "pagina_cei_esempio.html"))
        salva = mock.patch("messa.server.cfgmod.salva")
        self.salva = salva.start()
        self.addCleanup(salva.stop)

    def test_la_scelta_e_proposta_all_apertura(self):
        self.sv.cfg["canti_grandezza"] = "molto_grande"
        self.assertEqual(self.sv.stato()["canti_grandezza"], "molto_grande")

    def test_valore_non_valido_nella_configurazione_diventa_il_predefinito(self):
        self.sv.cfg["canti_grandezza"] = "enorme"
        self.assertEqual(self.sv.stato()["canti_grandezza"], "grande")

    def test_la_scelta_fatta_nell_interfaccia_si_ricorda(self):
        self.sv.liturgie.clear()
        self.sv.genera({"data": "2026-11-07", "sezioni": ["canto_iniziale"], "canti": {"iniziale": None},
                        "grandezza_canti": "molto_grande", "conferma": True,
                        "cartella": tempfile.mkdtemp(), "nome_file": "x"})
        self.assertEqual(self.sv.cfg["canti_grandezza"], "molto_grande")
        self.assertTrue(self.salva.called)                                         # salvata nelle impostazioni

    def test_scelta_non_valida_ignorata(self):
        self.sv.cfg["canti_grandezza"] = "normale"
        self.sv.genera({"data": "2026-11-07", "sezioni": ["canto_iniziale"], "canti": {"iniziale": None},
                        "grandezza_canti": "gigantesco", "conferma": True, "cartella": tempfile.mkdtemp(), "nome_file": "x"})
        self.assertEqual(self.sv.cfg["canti_grandezza"], "normale")


class TestInterfaccia(unittest.TestCase):
    def test_la_pagina_ha_la_scelta_con_i_tre_livelli(self):
        html = (QUI.parent / "web" / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="grandezzaCanti"', html)
        for valore in ("normale", "grande", "molto_grande"):
            self.assertIn(f'<option value="{valore}">', html)
        self.assertIn("grandezza_canti: el(\"grandezzaCanti\").value", html)          # la scelta viaggia con la richiesta


if __name__ == "__main__":
    unittest.main()
