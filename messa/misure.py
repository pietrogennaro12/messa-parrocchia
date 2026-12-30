# -*- coding: utf-8 -*-
"""
Misura del testo come la fa PowerPoint con il carattere Aptos.

TARATURA: le larghezze per lettera vengono da un carattere di riferimento (metriche di Liberation Sans, licenza
SIL OFL) moltiplicate per SCALA_APTOS, e l'altezza di riga e' ALTEZZA_RIGA volte il corpo. I due numeri sono stati
tarati su un file PowerPoint reale (107 slide con il carattere Aptos, ridimensionate da PowerPoint stesso): il
modello ricostruisce l'altezza di 66 slide su 66 entro 0,06 pollici (errore medio 0,02).
Si puo' ripetere la verifica su un nuovo file con: python3 strumenti/verifica_misure.py file.pptx

A cosa serve: scegliere, per ogni slide, il carattere piu' grande che riempie la casella di testo senza uscirne.
La scelta lascia un margine di sicurezza (vedi MARGINE_LARGHEZZA): la misura del testo resta la migliore stima.
Se si usa un altro carattere (config.json, "font"), FATTORI_FONT corregge le larghezze.
"""

LARGHEZZA_MEDIA_REGOLARE = 0.48       # per i caratteri non in tabella
LARGHEZZA_MEDIA_GRASSETTO = 0.525

# larghezza di ogni carattere, in multipli del corpo (em), del carattere di riferimento
LARGHEZZE_REGOLARE = {
    ' ': 0.278, '!': 0.278, '"': 0.355, '#': 0.556, '$': 0.556, '%': 0.889, '&': 0.667, "'": 0.191, '(': 0.333,
    ')': 0.333, '*': 0.389, '+': 0.584, ',': 0.278, '-': 0.333, '.': 0.278, '/': 0.278, '0': 0.556, '1': 0.556,
    '2': 0.556, '3': 0.556, '4': 0.556, '5': 0.556, '6': 0.556, '7': 0.556, '8': 0.556, '9': 0.556, ':': 0.278,
    ';': 0.278, '<': 0.584, '=': 0.584, '>': 0.584, '?': 0.556, '@': 1.015, 'A': 0.667, 'B': 0.667, 'C': 0.722,
    'D': 0.722, 'E': 0.667, 'F': 0.611, 'G': 0.778, 'H': 0.722, 'I': 0.278, 'J': 0.5, 'K': 0.667, 'L': 0.556,
    'M': 0.833, 'N': 0.722, 'O': 0.778, 'P': 0.667, 'Q': 0.778, 'R': 0.722, 'S': 0.667, 'T': 0.611, 'U': 0.722,
    'V': 0.667, 'W': 0.944, 'X': 0.667, 'Y': 0.667, 'Z': 0.611, '[': 0.278, '\\': 0.278, ']': 0.278, '^': 0.469,
    '_': 0.556, '`': 0.333, 'a': 0.556, 'b': 0.556, 'c': 0.5, 'd': 0.556, 'e': 0.556, 'f': 0.278, 'g': 0.556,
    'h': 0.556, 'i': 0.222, 'j': 0.222, 'k': 0.5, 'l': 0.222, 'm': 0.833, 'n': 0.556, 'o': 0.556, 'p': 0.556,
    'q': 0.556, 'r': 0.333, 's': 0.5, 't': 0.278, 'u': 0.556, 'v': 0.5, 'w': 0.722, 'x': 0.5, 'y': 0.5, 'z': 0.5,
    '{': 0.334, '|': 0.26, '}': 0.334, '~': 0.584, 'à': 0.556, 'è': 0.556, 'é': 0.556, 'ì': 0.278, 'ò': 0.556,
    'ù': 0.556, 'À': 0.667, 'È': 0.667, 'É': 0.667, 'Ì': 0.278, 'Ò': 0.778, 'Ù': 0.722, 'á': 0.556, 'í': 0.278,
    'ó': 0.556, 'ú': 0.556, 'Á': 0.667, 'Í': 0.278, 'Ó': 0.778, 'Ú': 0.722, 'â': 0.556, 'ê': 0.556, 'î': 0.278,
    'ô': 0.556, 'û': 0.556, 'ä': 0.556, 'ë': 0.556, 'ï': 0.278, 'ö': 0.556, 'ü': 0.556, 'Ä': 0.667, 'Ë': 0.667,
    'Ï': 0.278, 'Ö': 0.778, 'Ü': 0.722, 'ç': 0.5, 'Ç': 0.722, 'ñ': 0.556, 'Ñ': 0.722, 'ß': 0.611, 'œ': 0.944,
    'Œ': 1.0, '’': 0.222, '‘': 0.222, '“': 0.333, '”': 0.333, '«': 0.556, '»': 0.556, '–': 0.556, '—': 1.0,
    '…': 1.0, '•': 0.35, '°': 0.4, '·': 0.333, '²': 0.333, '€': 0.556, '§': 0.556, '®': 0.737, '©': 0.737,
    '±': 0.549, '×': 0.584, '÷': 0.549, '¡': 0.333, '¿': 0.611, 'º': 0.365, 'ª': 0.37
}

LARGHEZZE_GRASSETTO = {
    ' ': 0.278, '!': 0.333, '"': 0.474, '#': 0.556, '$': 0.556, '%': 0.889, '&': 0.722, "'": 0.238, '(': 0.333,
    ')': 0.333, '*': 0.389, '+': 0.584, ',': 0.278, '-': 0.333, '.': 0.278, '/': 0.278, '0': 0.556, '1': 0.556,
    '2': 0.556, '3': 0.556, '4': 0.556, '5': 0.556, '6': 0.556, '7': 0.556, '8': 0.556, '9': 0.556, ':': 0.333,
    ';': 0.333, '<': 0.584, '=': 0.584, '>': 0.584, '?': 0.611, '@': 0.975, 'A': 0.722, 'B': 0.722, 'C': 0.722,
    'D': 0.722, 'E': 0.667, 'F': 0.611, 'G': 0.778, 'H': 0.722, 'I': 0.278, 'J': 0.556, 'K': 0.722, 'L': 0.611,
    'M': 0.833, 'N': 0.722, 'O': 0.778, 'P': 0.667, 'Q': 0.778, 'R': 0.722, 'S': 0.667, 'T': 0.611, 'U': 0.722,
    'V': 0.667, 'W': 0.944, 'X': 0.667, 'Y': 0.667, 'Z': 0.611, '[': 0.333, '\\': 0.278, ']': 0.333, '^': 0.584,
    '_': 0.556, '`': 0.333, 'a': 0.556, 'b': 0.611, 'c': 0.556, 'd': 0.611, 'e': 0.556, 'f': 0.333, 'g': 0.611,
    'h': 0.611, 'i': 0.278, 'j': 0.278, 'k': 0.556, 'l': 0.278, 'm': 0.889, 'n': 0.611, 'o': 0.611, 'p': 0.611,
    'q': 0.611, 'r': 0.389, 's': 0.556, 't': 0.333, 'u': 0.611, 'v': 0.556, 'w': 0.778, 'x': 0.556, 'y': 0.556,
    'z': 0.5, '{': 0.389, '|': 0.28, '}': 0.389, '~': 0.584, 'à': 0.556, 'è': 0.556, 'é': 0.556, 'ì': 0.278,
    'ò': 0.611, 'ù': 0.611, 'À': 0.722, 'È': 0.667, 'É': 0.667, 'Ì': 0.278, 'Ò': 0.778, 'Ù': 0.722, 'á': 0.556,
    'í': 0.278, 'ó': 0.611, 'ú': 0.611, 'Á': 0.722, 'Í': 0.278, 'Ó': 0.778, 'Ú': 0.722, 'â': 0.556, 'ê': 0.556,
    'î': 0.278, 'ô': 0.611, 'û': 0.611, 'ä': 0.556, 'ë': 0.556, 'ï': 0.278, 'ö': 0.611, 'ü': 0.611, 'Ä': 0.722,
    'Ë': 0.667, 'Ï': 0.278, 'Ö': 0.778, 'Ü': 0.722, 'ç': 0.556, 'Ç': 0.722, 'ñ': 0.611, 'Ñ': 0.722, 'ß': 0.611,
    'œ': 0.944, 'Œ': 1.0, '’': 0.278, '‘': 0.278, '“': 0.5, '”': 0.5, '«': 0.556, '»': 0.556, '–': 0.556, '—': 1.0,
    '…': 1.0, '•': 0.35, '°': 0.4, '·': 0.333, '²': 0.333, '€': 0.556, '§': 0.556, '®': 0.737, '©': 0.737,
    '±': 0.549, '×': 0.584, '÷': 0.549, '¡': 0.333, '¿': 0.611, 'º': 0.365, 'ª': 0.37
}

SCALA_APTOS = 0.96                # larghezze di Aptos rispetto al carattere di riferimento (lato prudente dell'intervallo tarato)
ALTEZZA_RIGA = 1.20               # altezza naturale della riga, in multipli del corpo
INTERLINEA = 1.05                 # interlinea impostata nelle slide
MARGINI_VERTICALI_PT = 7.2        # 0,05 pollici sopra + 0,05 sotto, i margini predefiniti di una casella
SPAZIO_DOPO_PROSA_PT = 12         # fra paragrafi di testo "in prosa" (letture); nei versi e' zero
SPAZIO_PRIMA_BLOCCO_PT = 22       # prima di ogni nuovo blocco (strofa, preghiera...)

# MARGINE DI SICUREZZA nella scelta del corpo. Il corpo "piu' grande che ci sta" sta per definizione sul bordo di un
# a capo: basta che Aptos (o la versione di PowerPoint) sia di poco piu' largo di quanto stimato e una riga va a capo,
# l'altezza salta e il testo esce dalla slide (accaduto: slide con righe al 99,5% della larghezza). Per questo si
# sceglie il corpo come se il testo fosse del 4% piu' largo...
MARGINE_LARGHEZZA = 1.04
# ... e, per rete di sicurezza, si controlla che nemmeno con il 10% in piu' il testo esca dalla slide.
RETE_LARGHEZZA = 1.10
RETE_ALTEZZA_PT = 7.30 * 72

# larghezza di un carattere rispetto ad Aptos (1,00): per un font diverso il testo risulta piu' largo o stretto
FATTORI_FONT = {"aptos": 1.00, "calibri": 0.943, "arial": 1.053, "helvetica": 1.053, "verdana": 1.25}
FATTORE_FONT_SCONOSCIUTO = 1.10   # prudente: meglio una riga in piu' che un testo che esce dalla slide


def fattore_font(nome: str) -> float:
    return FATTORI_FONT.get((nome or "").strip().lower(), FATTORE_FONT_SCONOSCIUTO)


def larghezza_testo(testo: str, size: float, grassetto: bool = False, fattore: float = 1.0) -> float:
    """Larghezza in punti di una stringa (senza a capo)."""
    tab = LARGHEZZE_GRASSETTO if grassetto else LARGHEZZE_REGOLARE
    medio = LARGHEZZA_MEDIA_GRASSETTO if grassetto else LARGHEZZA_MEDIA_REGOLARE
    return sum(tab.get(c, medio) for c in testo) * size * SCALA_APTOS * fattore


def righe_necessarie(testo: str, size: float, larghezza_pt: float, grassetto: bool = False, fattore: float = 1.0) -> int:
    """Quante righe occupa un paragrafo (a capo per parole, come PowerPoint)."""
    if not testo.strip():
        return 1
    spazio = larghezza_testo(" ", size, grassetto, fattore)
    righe, corrente = 1, 0.0
    for parola in testo.split(" "):
        w = larghezza_testo(parola, size, grassetto, fattore)
        if corrente == 0:
            corrente = w
        elif corrente + spazio + w <= larghezza_pt:
            corrente += spazio + w
        else:
            righe += 1
            corrente = w
    return righe


def _grassetto(riga: str, marche) -> bool:
    return riga.startswith(tuple(marche)) or riga.startswith("R.")


def altezza_blocchi_pt(blocchi, size, verso, larghezza_pt, marche, fattore=1.0) -> float:
    """
    Altezza (in punti) che PowerPoint da' a questi blocchi di righe: tutte le righe a capo comprese, spazi
    fra paragrafi e margini della casella. blocchi = lista di blocchi, ognuno lista di righe (con i marcatori
    interni di grassetto/giallo davanti).
    """
    h = MARGINI_VERTICALI_PT
    for i, blocco in enumerate(blocchi):
        for j, riga in enumerate(blocco):
            testo = riga.lstrip("".join(marche))
            n = righe_necessarie(testo, size, larghezza_pt, _grassetto(riga, marche), fattore)
            h += n * ALTEZZA_RIGA * size * INTERLINEA
            if j == 0 and i > 0:
                h += SPAZIO_PRIMA_BLOCCO_PT
            ultimo = i == len(blocchi) - 1 and j == len(blocco) - 1
            if not ultimo and not verso:
                h += SPAZIO_DOPO_PROSA_PT
    return h


def parole_entrano(blocchi, size, larghezza_pt, marche, fattore=1.0) -> bool:
    """True se la parola piu' lunga sta in una riga (altrimenti PowerPoint la spezzerebbe a meta')."""
    for blocco in blocchi:
        for riga in blocco:
            testo = riga.lstrip("".join(marche))
            g = _grassetto(riga, marche)
            if any(larghezza_testo(p, size, g, fattore) > larghezza_pt for p in testo.split(" ")):
                return False
    return True


def dimensione_massima(blocchi, verso, larghezza_pt, altezza_max_pt, marche, fattore=1.0,
                       minimo=16, massimo=96, margine=MARGINE_LARGHEZZA, rete=True) -> int:
    """
    Il corpo piu' grande (in punti interi, tra minimo e massimo) con cui il testo sta nella casella: nessuna
    riga esce in larghezza e l'altezza complessiva non supera altezza_max_pt, ANCHE se il testo fosse piu' largo
    del previsto (margine). Con rete=True, nemmeno con RETE_LARGHEZZA il testo supera RETE_ALTEZZA_PT (l'altezza
    della slide). Se nemmeno il minimo ci sta, restituisce il minimo.
    """
    prudente = fattore * margine

    def va_bene(size):
        if not parole_entrano(blocchi, size, larghezza_pt, marche, prudente):
            return False
        if altezza_blocchi_pt(blocchi, size, verso, larghezza_pt, marche, prudente) > altezza_max_pt:
            return False
        if rete and altezza_blocchi_pt(blocchi, size, verso, larghezza_pt, marche, fattore * RETE_LARGHEZZA) > RETE_ALTEZZA_PT:
            return False
        return True

    migliore = minimo
    basso, alto = minimo, massimo
    while basso <= alto:                                           # ricerca binaria: l'altezza cresce con il corpo
        mezzo = (basso + alto) // 2
        if va_bene(mezzo):
            migliore = mezzo
            basso = mezzo + 1
        else:
            alto = mezzo - 1
    return migliore
