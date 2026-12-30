# Registro delle versioni

Il numero di versione ha tre cifre: **maggiore.minore.correzione** (es. 1.2.0).
Ogni versione pubblicata su GitHub ha il suo "tag" `v1.2.0`.

## 1.5.1 — testo che usciva dalla slide

- **Corretto**: in alcune slide il carattere era troppo grande e il testo usciva dalla pagina (segnalato nella IV domenica
  di Avvento, seconda lettura). Una riga stava al 99,5% della larghezza: con Aptos di poco più largo della stima andava a
  capo, e il testo diventava alto quasi il doppio. Ora il corpo si sceglie con un **margine di sicurezza** (come se il
  testo fosse del 4% più largo) e con una rete ulteriore che impedisce al testo di uscire dalla slide anche con il 10%
  in più. In cambio, in circa metà delle slide il carattere è mediamente di 3 punti più piccolo. Vale anche per il
  frontespizio.

## 1.5.0 — slide riempite, colletta a scelta

- **Slide riempite**: in ogni slide (frontespizio, canti, letture, salmo, preghiere, testi fissi) il carattere è ora il
  **più grande che riempie la casella di testo** (fino a 96 punti, per i testi cortissimi). La divisione del testo fra
  le slide non cambia. La casella occupa tutta l'area sotto il titolo (da 0,95 a 7,35 pollici). La misura è tarata su un
  file PowerPoint reale con il carattere Aptos (errore medio 0,02 pollici); per altri caratteri (Calibri, Arial…) si
  corregge da sola. Casella **"Riempi le slide"** per tornare alle grandezze fisse di prima.
- **Frontespizio**: la ricorrenza è ingrandita fino a riempire la slide, di preferenza su una sola riga.
- **Testo dei canti**: con "Riempi le slide" i tre livelli (Normale, Grande, Molto grande) decidono solo **quanto
  dividere le strofe**; il carattere lo decide la casella.
- **Colletta a scelta**: il sito ne propone due; accanto alla voce c'è un menu con **"Colletta propria"** e
  **"Colletta a tema"**. Nella slide compare solo quella scelta, sempre con il titolo "Colletta". Se in un giorno ce n'è
  una sola, la seconda scelta si spegne.
- Strumento `strumenti/verifica_misure.py`: confronta le misure del programma con un file PowerPoint ritoccato a mano.

## 1.4.0 — testo dei canti più grande

- **Testo dei canti più leggibile**: nuova scelta **"Testo dei canti"** (Normale, Grande, Molto grande) nella sezione
  delle parti. Il livello predefinito è **Grande**: carattere da 44 a 62 punti (prima 34-54: un terzo delle slide stava
  sotto i 39 punti). Le strofe troppo lunghe per stare a quella grandezza si dividono su più slide, a righe intere:
  in media circa 7 slide per canto invece di 5-6. "Molto grande" arriva a 70 punti (circa 8-9 slide per canto);
  "Normale" è come prima. La scelta viene ricordata (`canti_grandezza` in `config.json`).
- Anche le parti di una strofa divisa prendono il carattere più grande possibile, e non si divide più una strofa che
  starebbe intera alla grandezza minima.

## 1.3.0 — frontespizio rinnovato, preghiere dei fedeli migliorate

- **Frontespizio**: la ricorrenza (es. "XXXIII Domenica del Tempo Ordinario") è il titolo principale, in grassetto e nel
  **colore liturgico** del giorno; la data è il sottotitolo.
- **Frontespizio ripetuto in 15 punti**: dopo canto iniziale, atto penitenziale, Gloria, colletta, Vangelo, professione di
  fede, preghiere dei fedeli, preghiera sulle offerte, Santo, canto della pace, Agnello di Dio, comunione spirituale,
  canto di comunione, preghiera dopo la comunione e canto finale. Ognuno si può togliere dalla lista.
- **Preghiere dei fedeli**: prima slide con il solo titolo; poi **una preghiera per slide**, con "Ascoltaci, o Signore" in
  giallo e grassetto (come il ritornello del salmo) alla fine di ogni intenzione. Non viene aggiunto all'invito iniziale né
  alla preghiera conclusiva. Il testo si cambia con `risposta_preghiere` in `config.json`.
- **Preghiere dei fedeli, PDF con simboli strani**: sistemato il difetto per cui «ti», «tt», «tti» comparivano come `<`, `@`,
  `:` ("noi < preghiamo", "perme@e", "tu: i fratelli"). Il programma riconosce quei simboli e rimette le lettere giuste,
  e lo segnala. Anche le ligature vere (ﬁ, ﬃ…) diventano lettere normali. Il titolo del documento non è più una slide.
- Piccole correzioni alle maiuscole del titolo ("Tutti i Fedeli Defunti").

## 1.2.1 — icona Mac copiabile

- L'icona "Messa Parrocchia" copiata fuori dalla cartella del programma (per esempio sulla Scrivania) ora funziona:
  il programma ricorda dove sta. Prima compariva "Non riesco ad avviare il programma".
  Dopo l'aggiornamento basta aprire una volta l'icona che sta dentro la cartella, poi rifare la copia
  (le copie fatte in precedenza hanno il vecchio file di avvio).

## 1.2.0 — testata con logo e chiesa

- In cima alla pagina compaiono il logo della parrocchia e una foto della chiesa, accanto al titolo (la foto si nasconde
  da sola sugli schermi stretti). Le immagini sono in `web/img/`: per cambiarle basta sostituire i due file,
  tenendo gli stessi nomi (`logo-parrocchia.jpg`, `chiesa.jpg`). Gli aggiornamenti non le sovrascrivono.

## 1.1.1 — correzione dei pacchetti per Mac

- I pacchetti `.zip` ora scrivono i permessi di esecuzione nel formato che macOS riconosce: `Installa.command` e l'app
  si aprono con il doppio clic (nella 1.1.0 comparivano "non hai i privilegi di accesso adeguati").
- Guida: cosa fare se un file `.command` non si apre.

## 1.1.0 — aggiornamento dal programma

- Pulsante **Aggiorna versione**: controlla su GitHub se c'è una versione più nuova, la scarica, la verifica, ne conserva
  una copia di sicurezza e si riavvia. Non tocca PDF, impostazioni e testi già presenti.
- Avviso automatico all'avvio quando è disponibile una versione nuova (si può disattivare).
- **Torna alla versione precedente**, se un aggiornamento non convince.
- Strumento per preparare i pacchetti di ogni versione (`strumenti/crea_pacchetti.py`).

## 1.0.0 — prima versione stabile

- Presentazione della Messa creata dal sito della CEI: colletta, letture (con slide di annuncio), salmo con ritornello,
  Vangelo, preghiera sulle offerte, dopo la comunione; alternative ("Oppure:") e forma breve su slide separate.
- Canti scelti da un PDF locale; canti aggiuntivi inseribili dopo qualsiasi parte.
- Testi fissi modificabili (Gloria, Credo, Confesso, Pietà di noi, promesse battesimali, comunione spirituale).
- Scelte: Gloria (canto o preghiera), Atto penitenziale, Professione di fede; più messe nello stesso giorno (formulari).
- Frontespizio ripetuto in sei punti della Messa; nome della celebrazione modificabile.
- Finestra propria (senza browser), con riserva su Edge/Chrome e sul browser.
- Versioni per Mac (anche chip Apple) e Windows.
