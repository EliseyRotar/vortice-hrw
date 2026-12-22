# 37 - Sessione 19: audit critico del test cieco di sessione 18

**Data:** 2026-12-21
**Oggetto:** `analysis/36_session18_blind_s_m_test.md` (run46, 6 ottobre 2026)
**Domanda:** il test cieco dimostra davvero che i comandi S inviati via mesh vengono applicati,
contro il verdetto "sola lettura" di `FINAL_REPORT.md` v7 e `MAXIMUM_CAPABILITY_REPORT.md`?

## Verdetto

**Il test è valido per i comandi di velocità. Il controllo software della velocità funziona.**
Il verdetto "sola lettura" era sbagliato: si basava sull'assenza di un'eco dal device, e il
device non fa eco ai comandi ricevuti via mesh nemmeno quando li applica.

Restano non verificati con strumenti: i comandi M (modalità), la variante del payload con CR
vero (quella che usa l'integrazione HA) e S2/S4. Dettagli sotto.

## 1. Cosa ho ricontrollato sui dati grezzi

Ho rifatto la misura dai frame (`captures/session18_blind/run46/step*/frames/`), non dalle
tabelle già calcolate.

**Geometria delle ROI sbagliata di un LED.** In `_roi_table.py` lo slot "R5" (y=562) sta sotto
la barra e non copre nessun LED; il LED più alto (y≈237) non veniva misurato. Per questo
l'analisi 36 ha dovuto scrivere "R1-R4 + LED5" per S5: con le sue stesse ROI aveva misurato
4 LED. La lettura "5" era giusta, ma non era supportata dalla misura riportata.

Rimisurato con le posizioni lette da un frame con tutti i LED accesi (step6 frame 30) e una
soglia fissa (>60 sopra il riferimento), script `scripts/session19_reaudit_leds.py`:

| step | inviato | LED velocità accesi | stabile su | primo frame acceso |
|------|---------|---------------------|-----------|--------------------|
| 4 | `S3` | 3 | 59/59 frame accesi | 13 |
| 5 | `S1` | 1 | 60/60 | 13 |
| 6 | `S5` | 5 | 60/60 | 13 |

Accesi: +95...+155 sul riferimento. Spenti: sotto +35 (il massimo è riflesso del LED vicino).
Nessun caso ambiguo. Il frame 13 corrisponde al secondo dell'invio (`sent_at` in truth.log,
cattura partita 12 s prima). Il pannello è buio in tutti i frame prima dell'invio e si spegne
dopo circa 60 s, come da manuale.

## 2. Le falle, una per una

**a) L'osservatore non era cieco.** Il problema è più grande di quanto scritto nella "integrity
note" di 36: `monitor_b.log` contiene in chiaro tutte e tre le righe `APP FRAME` (S3, S1, S5),
e la stessa sessione AI che ha lanciato lo script ha scritto le ROI alle 19:00, dopo che
`truth.log` esisteva (18:54). Quindi la decodifica non può essere considerata cieca.
**Conta poco**, perché la decodifica non richiede interpretazione: è un conteggio di LED
accesi/spenti con margine enorme, riproducibile da chiunque con una soglia fissa. L'ho rifatto
con posizioni e soglia scelte senza guardare il comando.

**b) Lo step 4 non dimostra niente da solo.** L'ultimo comando prima di run46 era `S3` (2
ottobre, 22:18). Se il pannello mostrasse la velocità vecchia invece di quella nuova, lo step 4
darebbe lo stesso risultato. Le transizioni informative sono due: **3→1** (step 5) e **1→5**
(step 6). Ognuna esclude l'ipotesi "il pannello mostra lo stato vecchio".

**c) Campione piccolo.** Due transizioni informative. Indovinarle entrambe per caso (5 valori
possibili) vale 1 su 25. A questo si aggiunge l'allineamento al secondo tra invio e accensione
del pannello in tutti e tre gli step, che una pressione manuale dei tasti non riprodurrebbe
senza conoscere gli istanti di invio.

**d) L'audio era sopravvalutato.** Il "monotono con la velocità" di 36 non regge sui picchi
(step 4 arriva a 195, step 5 ha un picco a 647). Con le mediane è più onesto:

| step | prima (mediana) | durante (mediana) | dopo lo spegnimento del pannello |
|------|-----------------|-------------------|----------------------------------|
| 4 `S3` | 31 | 32 | 22 |
| 5 `S1` | 28 | 22 | 23 |
| 6 `S5` | 19 | 48 | 34 |

La direzione è coerente (giù dopo S1, su dopo S5) e la ventola resta più rumorosa anche dopo
lo spegnimento del pannello, quindi cambia il motore e non solo il display. È un indizio a
supporto, non una prova a sé.

**e) Formato del payload.** `session18_blind_step.py` scrive `f'{cmd}\\r'`: la stringa inviata è
`S3` + backslash + `r` (4 caratteri, sul filo `5c 5c 72`). Il monitor lo conferma (`'S3\\r'` è
il repr di un backslash letterale). È proprio la variante che l'analisi 26 aveva dichiarato
"diversa dal device". Il device invece trasmette `S3` + CR. Conclusione probabile: il firmware
legge solo i primi due caratteri e ignora il resto. **La variante con CR vero, quella usata da
`hub.py`, non è mai stata verificata con la telecamera** (solo le testimonianze di seconda
mano del 5 settembre).

**f) Mai testati con strumenti:** `M0`-`M3` (il pool includeva M, ma il sorteggio ha estratto
solo S), `S2`, `S4`.

## 3. Perché le sessioni 9-12 avevano concluso "sola lettura"

L'analisi 26 lo dice già: in quelle sessioni nessuno guardava il device. "Zero reazioni"
significava "zero messaggi di eco dal device". Il ragionamento era: ogni cambio di stato vero
(tasti, IR, sensore luce) produce una broadcast, quindi nessuna broadcast = nessun cambio.

Run46 smentisce questa premessa: `monitor_b.log` tra 18:49 e 18:56 non contiene nessun
messaggio type 8 con `from=0x517B4D63`, eppure il pannello mostra la nuova velocità e la
ventola cambia rumore. Il device ribroadcasta solo i cambi nati localmente, non quelli ricevuti
dalla mesh (cosa sensata: altrimenti due unità in mesh andrebbero in loop). La riga 13 di
MAXIMUM_CAPABILITY_REPORT lo annotava già ("Device does NOT re-broadcast its own state after
applying mesh commands") senza trarne la conseguenza.

## 4. Stato aggiornato

| Cosa | Stato |
|------|-------|
| `S1`, `S5` via type 8 broadcast, payload `Sn` + `\` + `r` | **CONFERMATO** (telecamera, 2 transizioni, audio coerente) |
| `S3` stesso formato | coerente, non discriminante |
| `S2`, `S4` | non testati, quasi certamente funzionano (stesso parser) |
| Payload con CR vero (`hub.py`) | **non verificato** con strumenti |
| `M0`-`M3` da software | **non verificato** con strumenti |
| Eco dello stato dopo un comando remoto | **non esiste**: HA deve tenere lo stato in modo ottimistico |
| Lettura dello stato a richiesta | non esiste (nessun comando di query) |

## 5. Test di conferma da fare quando torna la telecamera

`scripts/session19_confirm_test.py`: sequenza randomizzata e registrata prima dell'invio, con
transizioni sempre diverse dallo stato precedente, che copre `S1`-`S5`, `M0`-`M3` ed entrambe
le varianti del payload. Decodifica automatica dei LED con soglia fissa. Vedi l'intestazione
dello script per le istruzioni.
