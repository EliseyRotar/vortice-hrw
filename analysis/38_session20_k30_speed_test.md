# Sessione 20 (2026-12-22): verifica velocità con la telecamera K30

## Setup
- Telecamera BoyKeep K30 (192.168.1.123). Nessuna porta TCP aperta (scansione 1-65535), nessuna risposta ONVIF: niente RTSP locale.
- Video preso dall'app BoyKeep dentro un emulatore Android 14 (AVD "boykeep"), catturato con ffmpeg gdigrab sulla finestra "Android Emulator - boykeep:5554", ritaglio 650:387:128:0.
- PC collegato alla rete VORTICE_HRW con la scheda WiFi 2 (profilo v2_pw_pad12, IP 10.77.99.100 via DHCP). Internet resta su Ethernet (metrica 25 contro 55).
- Comandi inviati dalla dashboard (server.py, payload literal `S<n>\r` con backslash-r letterale), nodo casuale.

## Inquadratura
La K30 vede il recuperatore di lato. Il pannello è di taglio: si vedono la colonna dei LED velocità (a destra) e un LED modalità (a sinistra), illuminati in blu. A riposo sono spenti.

## Prove (ordine fissato prima dell'invio: 2, poi 4, 1, 3)
| Comando | Inviato | LED colonna accesi | Esito |
|---|---|---|---|
| S2 | 16:05:46 | 2 | corrisponde |
| S4 | 16:08:28 | 4 | corrisponde |
| S1 | 16:09:53 | 1 | corrisponde |
| S3 | 16:11:19 | 3 | corrisponde |

- LED accesi circa 2 s dopo l'invio, spenti dopo circa 60 s.
- Registrazione di controllo senza comandi (rec_baseline.mp4, 150 s): nessun LED.
- Il LED modalità resta nella stessa posizione in tutte le prove (modalità invariata).
- Il device non ha mai confermato via rete (nessun broadcast S), come già noto.
- Conteggio fatto a vista sulla striscia led_s2_s4_s1_s3.jpg; il contatore automatico di blob fonde i LED vicini per l'alone e non è affidabile su questa inquadratura.

## Conclusione
Le cinque velocità sono ora tutte verificate via WiFi con payload literal (S1, S3, S5 nella sessione 18; S1-S4 qui). Restano da verificare: modalità M0-M3 e la variante con CR vero.
Il device resta a velocità 3.

File: captures/session20_k30/ (rec_*.mp4, send.log, plan.txt, compare_before_after.jpg, led_s2_s4_s1_s3.jpg).

## Modalità (stessa sessione, 16:13-16:19)
Ordine fissato prima dell'invio: M1, M2, M3, M0. Durante la visualizzazione modalità il pannello accende i LED della colonna di sinistra (tre posizioni) più un LED fisso in basso a destra.

| Comando | Inviato | LED sinistra | Esito |
|---|---|---|---|
| M1 immissione | 16:13:59 | centro | schema nuovo |
| M2 estrazione | 16:15:24 | alto | schema nuovo |
| M3 ventilazione naturale | 16:16:50 | alto + centro | schema nuovo |
| M0 recupero | 16:18:15 | basso | uguale allo schema visto nelle prove velocità (unità già in recupero) |

Quattro schemi diversi, ognuno stabile per tutta la durata. Il device accetta e mostra le 4 modalità inviate via WiFi. Non misurato il flusso d'aria effettivo. Immagine: modes_grid.jpg. Il device resta in M0, velocità 3.
