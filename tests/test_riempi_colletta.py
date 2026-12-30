# -*- coding: utf-8 -*-
"""Slide riempite al carattere piu' grande possibile (misura tarata su PowerPoint) e scelta della colletta."""
import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pptx import Presentation
from pptx.util import Emu

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parent))

from messa import config                                                     # noqa: E402
from messa import impaginazione as imp                                       # noqa: E402
from messa import liturgia as lit                                            # noqa: E402
from messa import misure                                                     # noqa: E402
from messa.generatore import genera, prepara_piano                           # noqa: E402
from messa.pptx_builder import (CASELLA_ALTEZZA_IN, CASELLA_TOP_IN, LIMITE_ALTEZZA_IN, TETTO_DIMENSIONE,  # noqa: E402
                                costruisci)
from messa.sezioni import SEZIONI                                            # noqa: E402

MARCHE = (imp.MARCA, imp.MARCA_ORO)
LARGHEZZA_PT = (13.333 - 1.4) * 72
HTML = (QUI / "pagina_cei_esempio.html").read_text(encoding="utf-8")        # colletta unica
HTML8 = (QUI / "pagina_cei_8novembre.html").read_text(encoding="utf-8")     # colletta con "Oppure"
HTML9 = (QUI / "pagina_cei_9novembre.html").read_text(encoding="utf-8")
HTML_NATALE = (QUI / "pagina_cei_natale.html").read_text(encoding="utf-8")

# Slide REALI di un file PowerPoint con il carattere Aptos: (blocchi di righe, in versi?, corpo in punti, altezza in pollici
# alla quale PowerPoint ha ridimensionato la casella intorno al testo). Servono a controllare il modello di misura.
# (\u2063 = riga in grassetto, come nei marcatori interni del programma)
CASI_TARATURA = [
    ([['Fratelli, grazia a voi e pace da Dio Padre nostro e dal Signore Gesù Cristo!']], False, 72, 3.88),
    ([['Per la Chiesa, perché in questo periodo di Avvento annunci la speranza di Cristo con parole e gesti di accoglienza:', 'preghiamo'], ['\u2063Ascoltaci, o Signore']], False, 48, 4.96),
    ([['Per coloro nei quali la durezza della vita ha spento ogni speranza, perché la nostra preghiera e la nostra fraternità facciano rifiorire la fiducia e la volontà di impegnarsi per un domani migliore: preghiamo'], ['\u2063Ascoltaci, o Signore']], False, 44, 5.22),
    ([['È come un uomo, che è partito dopo aver lasciato la propria casa e dato il potere ai suoi servi, a ciascuno il suo compito, e ha ordinato al portiere di vegliare.']], False, 60, 5.37),
    ([['Vorrei o Signore riceverti con la purezza, l’umiltà e la devozione con cui ti ricevette la tua Santissima Madre, con lo Spirito e il fervore dei Santi.']], False, 60, 5.37),
    ([['Nessuno invocava il tuo nome,', 'nessuno si risvegliava per stringersi a te;', 'perché tu avevi nascosto da noi il tuo volto,']], False, 60, 5.71),
    ([["giungendo all'improvviso, non vi trovi addormentati.", 'Quello che dico a voi, lo dico a tutti: vegliate!».', 'Parola del Signore.']], False, 60, 5.71),
    ([['Mai si udì parlare da tempi lontani,', 'orecchio non ha sentito,', 'occhio non ha visto', 'che un Dio, fuori di te,']], False, 60, 5.88),
    ([['Degno di fede è Dio, dal quale siete stati chiamati alla comunione con il Figlio suo Gesù Cristo, Signore nostro!', 'Parola di Dio.']], False, 66, 6.07),
    ([['Tu, Signore, sei nostro padre,', 'da sempre ti chiami nostro redentore.', 'Perché, Signore, ci lasci vagare']], False, 66, 6.23),
]


def corpi_della_slide(slide):
    """Dalle slide create: (blocchi, verso, corpo, altezza della casella) di ogni casella di testo larga."""
    for sh in slide.shapes:
        if not sh.has_text_frame or not sh.text_frame.text.strip() or abs(Emu(sh.width).inches - 11.93) > 0.02:
            continue
        if Emu(sh.top).inches < 0.9:
            continue
        blocchi, verso, dim = [], True, set()
        for para in sh.text_frame.paragraphs:
            dim |= {r.font.size.pt for r in para.runs if r.font.size}
            testo = ("".join(r.text for r in para.runs))
            if any(r.font.bold for r in para.runs):
                testo = imp.MARCA + testo
            sb = para.space_before.pt if para.space_before is not None else 0
            verso = verso and (para.space_after is None or para.space_after.pt == 0)
            if not blocchi or sb >= 20:
                blocchi.append([testo])
            else:
                blocchi[-1].append(testo)
        if len(dim) == 1:
            yield blocchi, verso, dim.pop(), Emu(sh.height).inches, Emu(sh.top).inches


def va_bene(blocchi, verso, size):
    """La regola di scelta: entra nella casella anche con il margine e non esce dalla slide con la rete."""
    prudente = misure.MARGINE_LARGHEZZA
    return (misure.parole_entrano(blocchi, size, LARGHEZZA_PT, MARCHE, prudente)
            and misure.altezza_blocchi_pt(blocchi, size, verso, LARGHEZZA_PT, MARCHE, prudente) <= LIMITE_ALTEZZA_IN * 72
            and misure.altezza_blocchi_pt(blocchi, size, verso, LARGHEZZA_PT, MARCHE, misure.RETE_LARGHEZZA) <= misure.RETE_ALTEZZA_PT)


# La slide che usciva dalla pagina (seconda lettura, IV domenica di Avvento, 20/12/2026): a 78 punti le prime due righe
# occupavano il 99,5% e il 99,8% della larghezza; bastava che Aptos fosse dello 0,2% piu' largo per andare a capo.
SLIDE_CHE_USCIVA = [["per ordine dell'eterno Dio,", "annunciato a tutte le genti",
                     "perché giungano all'obbedienza della fede,"]]


class TestTestoCheUsciva(unittest.TestCase):
    def test_il_corpo_scelto_non_e_piu_quello_che_usciva(self):
        m = misure.dimensione_massima(SLIDE_CHE_USCIVA, False, LARGHEZZA_PT, LIMITE_ALTEZZA_IN * 72, MARCHE, massimo=96)
        self.assertLess(m, 78)
        self.assertGreaterEqual(m, 60)                                                  # resta grande

    def test_il_testo_regge_un_Aptos_piu_largo_del_previsto(self):
        m = misure.dimensione_massima(SLIDE_CHE_USCIVA, False, LARGHEZZA_PT, LIMITE_ALTEZZA_IN * 72, MARCHE, massimo=96)
        for piu_largo in (1.0, 1.005, 1.01, 1.02, 1.03, 1.04):
            self.assertLessEqual(misure.altezza_blocchi_pt(SLIDE_CHE_USCIVA, m, False, LARGHEZZA_PT, MARCHE, piu_largo),
                                 LIMITE_ALTEZZA_IN * 72, f"+{piu_largo}")
        self.assertLessEqual(misure.altezza_blocchi_pt(SLIDE_CHE_USCIVA, m, False, LARGHEZZA_PT, MARCHE, 1.10),
                             misure.RETE_ALTEZZA_PT)                                    # non esce mai dalla slide

    def test_senza_margine_il_difetto_si_riproduce(self):
        """Documenta la causa: a 78 punti, con appena lo 0,5% in piu' di larghezza, il testo sfora di molto."""
        self.assertLessEqual(misure.altezza_blocchi_pt(SLIDE_CHE_USCIVA, 78, False, LARGHEZZA_PT, MARCHE, 1.0),
                             LIMITE_ALTEZZA_IN * 72)
        self.assertGreater(misure.altezza_blocchi_pt(SLIDE_CHE_USCIVA, 78, False, LARGHEZZA_PT, MARCHE, 1.005), 8 * 72)

    def test_nelle_presentazioni_generate_nessuna_slide_sfora_anche_con_un_font_piu_largo(self):
        piano, _ = piano_completo()
        for slide in deck(piano, True).slides:
            for blocchi, verso, corpo, _, _ in corpi_della_slide(slide):
                if corpo <= 16:
                    continue
                for piu_largo in (1.01, 1.02, 1.04):
                    self.assertLessEqual(misure.altezza_blocchi_pt(blocchi, corpo, verso, LARGHEZZA_PT, MARCHE, piu_largo),
                                         LIMITE_ALTEZZA_IN * 72, blocchi[0][0][:40])
                self.assertLessEqual(misure.altezza_blocchi_pt(blocchi, corpo, verso, LARGHEZZA_PT, MARCHE, 1.08),
                                     misure.RETE_ALTEZZA_PT, blocchi[0][0][:40])

    def test_anche_il_frontespizio_ha_margine(self):
        d = Path(tempfile.mkdtemp()) / "f.pptx"
        costruisci([{"tipo": "frontespizio", "data": dt.date(2026, 12, 20), "celebrazione": "IV DOMENICA DI AVVENTO",
                     "parrocchia": "Parrocchia di Terranegra", "sottotitolo": None}], "Aptos", "9B6BC4", d)
        for r in [r for sh in Presentation(str(d)).slides[0].shapes if sh.has_text_frame
                  for p in sh.text_frame.paragraphs for r in p.runs]:
            if r.text.startswith("IV"):
                righe = misure.righe_necessarie(r.text, r.font.size.pt, (13.333 - 1.6) * 72, True, misure.MARGINE_LARGHEZZA)
                self.assertLessEqual(righe, 2)


class TestMisure(unittest.TestCase):
    def test_taratura_su_slide_reali_di_powerpoint(self):
        errori = []
        for blocchi, verso, corpo, osservata in CASI_TARATURA:
            prevista = misure.altezza_blocchi_pt(blocchi, corpo, verso, LARGHEZZA_PT, MARCHE) / 72
            errori.append(abs(prevista - osservata))
            self.assertLess(errori[-1], 0.07, f"{corpo} pt: {blocchi[0][0][:30]}")
        self.assertLess(sum(errori) / len(errori), 0.04)

    def test_il_massimo_e_davvero_il_massimo(self):
        for blocchi, verso, corpo, osservata in CASI_TARATURA:
            m = misure.dimensione_massima(blocchi, verso, LARGHEZZA_PT, LIMITE_ALTEZZA_IN * 72, MARCHE, massimo=200)
            self.assertLessEqual(misure.altezza_blocchi_pt(blocchi, m, verso, LARGHEZZA_PT, MARCHE), LIMITE_ALTEZZA_IN * 72)
            self.assertFalse(va_bene(blocchi, verso, m + 1), "il corpo successivo non deve entrare (margine compreso)")
            self.assertGreaterEqual(m, corpo - 6, "non deve essere molto piu' piccolo di quanto scelto a mano")

    def test_tetto_e_minimo(self):
        self.assertEqual(misure.dimensione_massima([["Amen."]], True, LARGHEZZA_PT, 460, MARCHE, massimo=96), 96)
        lunghissimo = [["parola " * 4000]]
        self.assertEqual(misure.dimensione_massima(lunghissimo, True, LARGHEZZA_PT, 460, MARCHE, minimo=16), 16)

    def test_parola_piu_larga_della_casella(self):
        blocchi = [["Supercalifragilistichespiralidoso " * 1]]
        m = misure.dimensione_massima(blocchi, True, LARGHEZZA_PT, 460, MARCHE, massimo=200)
        self.assertTrue(misure.parole_entrano(blocchi, m, LARGHEZZA_PT, MARCHE, misure.MARGINE_LARGHEZZA))
        self.assertFalse(misure.parole_entrano(blocchi, m + 1, LARGHEZZA_PT, MARCHE, misure.MARGINE_LARGHEZZA) and m < 200)

    def test_il_grassetto_e_piu_largo(self):
        self.assertGreater(misure.larghezza_testo("Alleluia", 60, True), misure.larghezza_testo("Alleluia", 60, False))

    def test_altri_caratteri_hanno_misure_diverse(self):
        base = misure.larghezza_testo("Alleluia, alleluia", 60, False, misure.fattore_font("Aptos"))
        self.assertLess(misure.larghezza_testo("Alleluia, alleluia", 60, False, misure.fattore_font("Calibri")), base)
        self.assertGreater(misure.larghezza_testo("Alleluia, alleluia", 60, False, misure.fattore_font("Arial")), base)
        self.assertGreater(misure.fattore_font("Carattere Strano"), 1.0)                  # sconosciuto: prudente

    def test_i_marcatori_non_contano_nella_larghezza(self):
        a = misure.altezza_blocchi_pt([[imp.MARCA_ORO + "Ascoltaci, o Signore"]], 50, True, LARGHEZZA_PT, MARCHE)
        b = misure.altezza_blocchi_pt([["Ascoltaci, o Signore"]], 50, True, LARGHEZZA_PT, MARCHE)
        self.assertLess(abs(a - b), 0.01)                                                  # stessa altezza (qui a capo uguale)


class _ArchivioFinto:
    def per_id(self, i):
        return {"id": int(i), "titolo": f"CANTO {i}",
                "blocchi": [["Accogli i nostri doni, Dio dell'universo,", "in questo misterioso incontro col Tuo Figlio,",
                             "Ti offriamo il pane che Tu ci dai:", "trasformalo in Te, Signor,", "e fa' che nel suo amore",
                             "ogni uomo ritrovi la speranza"], ["Alleluia, alleluia,", "alleluia, alleluia."]]}


def piano_completo(html=HTML8, data=dt.date(2026, 11, 8), alternative=None):
    cfg = dict(config.carica(), pdf_preghiere=str(QUI / "preghiere_esempio.pdf"))
    l = lit.analizza_html(html, data)
    canti = {s: 1 for s in ("iniziale", "gloria", "alleluia", "offertorio", "santo", "pace", "agnello", "comunione", "finale")}
    piano, _ = prepara_piano(data, {s["id"] for s in SEZIONI}, canti, l, _ArchivioFinto(), None, cfg,
                             {"gloria": "preghiera"}, None, alternative)
    return piano, l


def deck(piano, riempi=True, colore="3FA34D"):
    d = Path(tempfile.mkdtemp()) / "t.pptx"
    costruisci(piano, "Aptos", colore, d, riempi)
    return Presentation(str(d))


class TestRiempiLeSlide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.piano, cls.lit = piano_completo()
        cls.riempito = deck(cls.piano, True)
        cls.fisso = deck(cls.piano, False)

    def test_la_divisione_fra_le_slide_non_cambia(self):
        self.assertEqual(len(self.riempito.slides), len(self.fisso.slides))
        for a, b in zip(self.riempito.slides, self.fisso.slides):
            testo = lambda s: [sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
            self.assertEqual(testo(a), testo(b))                                           # stesso testo, slide per slide

    def test_ogni_slide_ha_il_corpo_massimo_che_ci_sta(self):
        controllate = 0
        for slide in self.riempito.slides:
            for blocchi, verso, corpo, altezza, top in corpi_della_slide(slide):
                controllate += 1
                massimo = misure.dimensione_massima(blocchi, verso, LARGHEZZA_PT, LIMITE_ALTEZZA_IN * 72, MARCHE,
                                                    minimo=16, massimo=TETTO_DIMENSIONE)
                self.assertEqual(corpo, massimo, f"{blocchi[0][0][:40]}")
                self.assertLessEqual(misure.altezza_blocchi_pt(blocchi, corpo, verso, LARGHEZZA_PT, MARCHE) / 72,
                                     CASELLA_ALTEZZA_IN)
        self.assertGreater(controllate, 60)

    def test_ingrandisce_rispetto_alle_grandezze_fisse(self):
        def medie(d):
            c = [corpo for s in d.slides for _, _, corpo, _, _ in corpi_della_slide(s)]
            return sum(c) / len(c)
        self.assertGreater(medie(self.riempito), medie(self.fisso) + 8)

    def test_la_casella_riempita_e_alta_6_4_pollici_dalla_riga_sotto_il_titolo(self):
        for slide in self.riempito.slides:
            for _, _, _, altezza, top in corpi_della_slide(slide):
                self.assertAlmostEqual(top, CASELLA_TOP_IN, places=2)
                self.assertAlmostEqual(altezza, CASELLA_ALTEZZA_IN, places=2)
                self.assertLessEqual(top + altezza, 7.4)                                   # resta dentro la slide (7,5)
        # grandezze fisse: la casella e' quella di prima
        for slide in self.fisso.slides:
            for _, _, _, altezza, top in corpi_della_slide(slide):
                self.assertAlmostEqual(top, 1.2, places=2)

    def test_nessuna_slide_supera_il_tetto(self):
        for slide in self.riempito.slides:
            for _, _, corpo, _, _ in corpi_della_slide(slide):
                self.assertLessEqual(corpo, TETTO_DIMENSIONE)

    def test_il_titolo_in_alto_e_i_titoli_soli_non_cambiano(self):
        for a, b in zip(self.riempito.slides, self.fisso.slides):
            da = [r.font.size.pt for sh in a.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs
                  if r.font.size and r.font.size.pt in (24, 22)]
            db = [r.font.size.pt for sh in b.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs
                  if r.font.size and r.font.size.pt in (24, 22)]
            self.assertEqual(da, db)

    def test_l_interruttore_della_configurazione(self):
        cfg = config.carica()
        l = self.lit
        piano = [v for v in self.piano if v["tipo"] == "testo" and v["titolo"] == "Vangelo"]
        for riempi in (True, False):
            cfg["riempi_slide"] = riempi
            d = Path(tempfile.mkdtemp())
            genera(piano, cfg, l.colore_hex, d, "t.pptx")
            sizes = {c for s in Presentation(str(d / "t.pptx")).slides for _, _, c, _, _ in corpi_della_slide(s)}
            if riempi:
                self.assertTrue(any(c > 50 for c in sizes), sizes)
            else:
                self.assertEqual(sizes, {50.0})                                          # le letture a 50 punti fissi


class TestFrontespizioRiempito(unittest.TestCase):
    def _slide(self, nome, riempi=True, colore="9B6BC4", sottotitolo=None):
        p = deck([{"tipo": "frontespizio", "data": dt.date(2026, 11, 29), "celebrazione": nome,
                   "parrocchia": "Parrocchia di Terranegra", "sottotitolo": sottotitolo}], riempi, colore)
        return p.slides[0]

    def _corpi(self, slide):
        return {r.text: r.font.size.pt for sh in slide.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs}

    def test_nome_breve_su_una_riga_e_molto_grande(self):
        c = self._corpi(self._slide("I DOMENICA DI AVVENTO"))
        titolo = c["I Domenica di Avvento"]
        self.assertGreaterEqual(titolo, 64)
        self.assertEqual(misure.righe_necessarie("I Domenica di Avvento", titolo, (13.333 - 1.6) * 72, True), 1)

    def test_piu_grande_di_prima_e_con_le_stesse_proporzioni(self):
        fisso = self._corpi(self._slide("I DOMENICA DI AVVENTO", riempi=False))
        pieno = self._corpi(self._slide("I DOMENICA DI AVVENTO"))
        for testo in fisso:
            self.assertGreaterEqual(pieno[testo], fisso[testo])
        self.assertGreater(pieno["I Domenica di Avvento"], fisso["I Domenica di Avvento"] + 15)
        self.assertGreater(pieno["I Domenica di Avvento"], pieno["Domenica 29 novembre 2026"])        # il titolo resta il piu' grande

    def test_nome_lungo_va_su_due_righe_e_resta_nella_casella(self):
        nome = "XXXII DOMENICA DEL TEMPO ORDINARIO - ANNO A"
        c = self._corpi(self._slide(nome))
        titolo = [t for t in c if t.startswith("XXXII")][0]
        corpo = c[titolo]
        larg = (13.333 - 1.6) * 72
        self.assertLessEqual(misure.righe_necessarie(titolo, corpo, larg, True), 2)
        altezza = sum(misure.righe_necessarie(t, s, larg, t == titolo or t.startswith("PARROCCHIA")) * 1.2 * s for t, s in c.items())
        self.assertLess(altezza / 72, 6.0)

    def test_il_colore_liturgico_e_il_grassetto_restano(self):
        s = self._slide("I DOMENICA DI AVVENTO", colore="9B6BC4")
        r = [r for sh in s.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs
             if r.text == "I Domenica di Avvento"][0]
        self.assertTrue(r.font.bold)
        self.assertEqual(str(r.font.color.rgb), "9B6BC4")

    def test_nome_della_messa_se_c_e(self):
        c = self._corpi(self._slide("NATALE DEL SIGNORE", sottotitolo="Messa della notte"))
        self.assertIn("Messa della notte", c)
        self.assertLessEqual(c["Messa della notte"], 44)

    def test_tetti_dei_corpi(self):
        c = self._corpi(self._slide("PASQUA"))
        self.assertLessEqual(c["PARROCCHIA DI TERRANEGRA"], 44)
        self.assertLessEqual(c["Pasqua"], 100)
        self.assertLessEqual(c["Domenica 29 novembre 2026"], 56)


def testo_colletta(piano_o_deck):
    return " ".join(sh.text_frame.text for s in piano_o_deck.slides for sh in s.shapes if sh.has_text_frame)


class TestSceltaDellaColletta(unittest.TestCase):
    def _colletta(self, html=HTML8, data=dt.date(2026, 11, 8), alternative=None):
        cfg = config.carica()
        l = lit.analizza_html(html, data)
        piano, avvisi = prepara_piano(data, {"colletta"}, {}, l, None, None, cfg, None, None, alternative)
        return deck(piano), avvisi

    def test_la_sezione_ha_le_due_scelte(self):
        sez = next(s for s in SEZIONI if s["id"] == "colletta")
        self.assertEqual([a["id"] for a in sez["alternative"]], ["propria", "a_tema"])
        self.assertEqual([a["etichetta"] for a in sez["alternative"]], ["Colletta propria", "Colletta a tema"])

    def test_senza_scelta_la_propria(self):
        d, avvisi = self._colletta()
        self.assertEqual(len(d.slides), 1)
        self.assertIn("allontana ogni ostacolo", testo_colletta(d))
        self.assertNotIn("voce che ridesta il cuore", testo_colletta(d))
        self.assertEqual(avvisi, [])

    def test_colletta_a_tema(self):
        d, _ = self._colletta(alternative={"colletta": "a_tema"})
        self.assertEqual(len(d.slides), 1)
        self.assertIn("voce che ridesta il cuore", testo_colletta(d))
        self.assertNotIn("allontana ogni ostacolo", testo_colletta(d))

    def test_il_titolo_in_alto_e_sempre_colletta(self):
        for scelta in ("propria", "a_tema"):
            d, _ = self._colletta(alternative={"colletta": scelta})
            titoli = [r.text for s in d.slides for sh in s.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs
                      for r in p.runs if r.font.size and r.font.size.pt == 24]
            self.assertEqual(titoli, ["COLLETTA"], scelta)                                  # mai "Oppure", mai "a tema"

    def test_la_riga_oppure_non_compare(self):
        for scelta in ("propria", "a_tema"):
            d, _ = self._colletta(alternative={"colletta": scelta})
            self.assertNotIn("Oppure", testo_colletta(d))

    def test_una_sola_colletta_nel_giorno_se_si_chiede_quella_a_tema(self):
        d, avvisi = self._colletta(HTML, dt.date(2026, 11, 7), {"colletta": "a_tema"})
        self.assertEqual(len(d.slides), 1)                                                  # non manca la slide
        self.assertIn("Dio onnipotente e misericordioso", testo_colletta(d))
        self.assertEqual([a["codice"] for a in avvisi], ["INFO"])
        self.assertIn("non è prevista", avvisi[0]["messaggio"])

    def test_scelta_sconosciuta_equivale_alla_propria(self):
        d, avvisi = self._colletta(alternative={"colletta": "boh"})
        self.assertIn("allontana ogni ostacolo", testo_colletta(d))
        self.assertEqual(avvisi, [])

    def test_con_la_scelta_vale_anche_per_il_9_novembre(self):
        for scelta, atteso in (("propria", "pietre vive e scelte"), ("a_tema", "tua sposa la Chiesa")):
            d, _ = self._colletta(HTML9, dt.date(2026, 11, 9), {"colletta": scelta})
            self.assertIn(atteso, testo_colletta(d), scelta)

    def test_le_altre_preghiere_non_hanno_la_scelta(self):
        con_scelta = [s["id"] for s in SEZIONI if s.get("alternative")]
        self.assertEqual(con_scelta, ["colletta"])


class TestServerEInterfaccia(unittest.TestCase):
    def setUp(self):
        from messa.server import Servizio
        self.Servizio = Servizio
        salva = mock.patch("messa.server.cfgmod.salva")
        self.salva = salva.start()
        self.addCleanup(salva.stop)

    def _servizio(self, pagina):
        return self.Servizio(html_prova=str(QUI / pagina))

    def test_la_pagina_conosce_le_alternative_della_colletta(self):
        sezione = next(s for s in self._servizio("pagina_cei_8novembre.html").stato()["sezioni"] if s["id"] == "colletta")
        self.assertEqual([a["id"] for a in sezione["alternative"]], ["propria", "a_tema"])

    def test_quante_alternative_ha_il_giorno(self):
        sv = self._servizio("pagina_cei_8novembre.html")
        self.assertEqual(sv.carica_liturgia("2026-11-08")["alternative"], {"colletta": 2})
        self.assertEqual(self._servizio("pagina_cei_esempio.html").carica_liturgia("2026-11-07")["alternative"], {"colletta": 1})
        r = self._servizio("pagina_cei_natale.html").carica_liturgia("2026-12-25")
        self.assertEqual([f["alternative"] for f in r["formulari"]], [{"colletta": 1}, {"colletta": 1}])

    def test_la_scelta_arriva_al_file(self):
        sv = self._servizio("pagina_cei_8novembre.html")
        for scelta, atteso in (("propria", "allontana ogni ostacolo"), ("a_tema", "voce che ridesta il cuore")):
            cartella = tempfile.mkdtemp()
            r = sv.genera({"data": "2026-11-08", "sezioni": ["colletta"], "alternative": {"colletta": scelta},
                           "cartella": cartella, "nome_file": "x", "conferma": True})
            self.assertIn(atteso, testo_colletta(Presentation(r["file"])))

    def test_la_scelta_di_riempire_si_ricorda(self):
        sv = self._servizio("pagina_cei_esempio.html")
        self.assertTrue(sv.stato()["riempi_slide"])                                         # predefinito: riempi
        sv.genera({"data": "2026-11-07", "sezioni": ["colletta"], "riempi_slide": False, "cartella": tempfile.mkdtemp(),
                   "nome_file": "x", "conferma": True})
        self.assertFalse(sv.cfg["riempi_slide"])
        self.assertFalse(sv.stato()["riempi_slide"])

    def test_pagina_con_la_select_e_la_casella(self):
        html = (QUI.parent / "web" / "index.html").read_text(encoding="utf-8")
        self.assertIn('"alt_" + s.id', html)                                                # select della colletta
        self.assertIn("alternative[s.id] = el(\"alt_\" + s.id).value", html)                # la scelta viaggia con la richiesta
        self.assertIn('id="riempiSlide"', html)
        self.assertIn("riempi_slide: el(\"riempiSlide\").checked", html)
        self.assertIn("alternative, canti_extra", html)

    def test_i_valori_predefiniti(self):
        self.assertTrue(config.PREDEFINITA["riempi_slide"])


if __name__ == "__main__":
    unittest.main()
