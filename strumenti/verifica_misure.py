#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verifica il modello di misura del testo (messa/misure.py) su un file PowerPoint modificato a mano.

    python3 strumenti/verifica_misure.py Messa_2026-11-29.pptx

PowerPoint ridimensiona le caselle di testo intorno al testo (impostazione "adatta la forma al testo"): l'altezza
finale di ogni casella e' quindi l'altezza REALE del testo con il carattere Aptos. Lo script la confronta con quella
prevista dal modello. Serve a controllare (o ritarare) i numeri in messa/misure.py.
"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from messa import misure                                    # noqa: E402
from messa.impaginazione import MARCA, MARCA_ORO           # noqa: E402

LARGHEZZA_PT = (13.333 - 1.4) * 72


def corpi_di_testo(percorso):
    p = Presentation(percorso)
    for i, s in enumerate(p.slides, 1):
        for sh in s.shapes:
            if not sh.has_text_frame or not sh.text_frame.text.strip():
                continue
            if abs(Emu(sh.width).inches - 11.93) > 0.02 or Emu(sh.top).inches < 0.9:
                continue                                    # solo i corpi di testo larghi
            blocchi, verso, dimensioni = [], True, set()
            for para in sh.text_frame.paragraphs:
                dim = {r.font.size.pt for r in para.runs if r.font.size}
                dimensioni |= dim
                bold = any(r.font.bold for r in para.runs)
                testo = (MARCA if bold else "") + "".join(r.text for r in para.runs)
                sb = para.space_before.pt if para.space_before is not None else 0
                verso = verso and (para.space_after is None or para.space_after.pt == 0)
                if not blocchi or sb >= 20:
                    blocchi.append([testo])
                else:
                    blocchi[-1].append(testo)
            if len(dimensioni) == 1:
                yield i, blocchi, verso, dimensioni.pop(), Emu(sh.height).inches


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    errori = []
    for i, blocchi, verso, size, altezza in corpi_di_testo(sys.argv[1]):
        if abs(altezza - 5.9) < 0.011 or altezza >= 6.4:          # altezza non ricalcolata da PowerPoint
            continue
        prevista = misure.altezza_blocchi_pt(blocchi, size, verso, LARGHEZZA_PT, (MARCA, MARCA_ORO)) / 72
        errori.append(abs(prevista - altezza))
    if not errori:
        sys.exit("Nessuna casella utile: il file deve essere stato modificato in PowerPoint.")
    entro = sum(e < 0.06 for e in errori)
    print(f"Caselle confrontate: {len(errori)} | previste entro 0,06 pollici: {entro} | errore medio {sum(errori) / len(errori):.3f} | peggiore {max(errori):.2f}")


if __name__ == "__main__":
    main()
