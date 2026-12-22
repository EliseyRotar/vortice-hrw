# Vortice HRW

Controllo locale e reverse engineering del recuperatore di calore **Vortice VORT HRW 30 MONO EVO HCS WiFi** (codice 12443), senza cloud e senza l'app del produttore.

**[Prova la demo nel browser](https://eliseyrotar.github.io/vortice-hrw/)**: stessa interfaccia del pannello vero, collegata a un recuperatore simulato.

![Panoramica del pannello, tema scuro](docs/img/overview.png)

## Cosa c'è dentro

| Cartella | Contenuto |
|---|---|
| [`scripts/vortice_dashboard/`](scripts/vortice_dashboard/) | Pannello web (server Python + interfaccia), simulatore del dispositivo e test |
| [`custom_components/vortice_hrw/`](custom_components/vortice_hrw/) | Integrazione Home Assistant (installabile con HACS) |
| [`analysis/`](analysis/) | Le analisi del protocollo, una per sessione di lavoro |
| [`reports/`](reports/) | Relazioni finali, note di protocollo, diario di ricerca |
| [`scripts/`](scripts/) | Gli script usati per sniffing, prove sul dispositivo e analisi |

## Come parla il dispositivo

Il recuperatore crea una rete WiFi propria e ci gira sopra una mesh **painlessMesh 1.4.2** (ESP32).

| | |
|---|---|
| SSID | `VORTICE_HRW ` (12 caratteri, **spazio finale**) |
| Password | `12345678    ` (12 caratteri, **4 spazi finali**), non modificabile |
| Indirizzo | `10.77.99.1`, TCP `5555` |
| Frame | JSON terminati da `\0`; tipi 3/4 sync orario, 5/6 sync nodi, 8 broadcast, 9 messaggio singolo |

Un client si registra come nodo della mesh e manda due tipi di comando, come broadcast (tipo 8):

| Comando | Effetto | Verifica |
|---|---|---|
| `S1` … `S5` | Velocità Night, Quiet, Performance, High, Boost (6, 10, 15, 21, 38 m³/h) | Sul pannello con una telecamera, tutte e cinque |
| `M0` … `M3` | Recupero, Immissione, Estrazione, Ventilazione naturale | Sul pannello con una telecamera, tutte e quattro |

Il testo del comando è la lettera, il numero e poi `\r` scritto come due caratteri (backslash e `r`). La variante con un vero ritorno a capo non è mai stata provata.

### Cosa non si può fare

- Il dispositivo **applica i comandi in silenzio**: non risponde e non ritrasmette lo stato. Manda un broadcast solo quando qualcuno cambia qualcosa dal pannello. Per questo l'interfaccia mostra la velocità come "inviata" finché non arriva una conferma.
- **Acceso/spento, Auto Night, Auto HR%, Auto Comfort, contatore del filtro, sensori**: nessun comando di rete noto. Si fanno solo dal pannello o dal telecomando.
- Porte: dalle scansioni risulta aperta solo la 5555. Nessun server web, nessun pannello di amministrazione. L'aggiornamento via WiFi (OTA) non è attivo nel firmware.
- Una prova a tappeto di comandi sconosciuti è stata fatta alla cieca (senza guardare il pannello) e quindi non conta come negativa. Non è stata ripetuta con osservazione.

I dettagli e le prove sono in [`reports/FINAL_REPORT.md`](reports/FINAL_REPORT.md) e [`analysis/`](analysis/).

## Il pannello web

```
pip install -r requirements.txt
python scripts/vortice_dashboard/server.py --port 8088
```

Serve un PC (o un Raspberry Pi) collegato alla rete `VORTICE_HRW `. Poi apri `http://localhost:8088`.

![Automazioni](docs/img/auto.png)

- Velocità 1-5 e modalità M0-M3, con animazione del flusso d'aria e copia dei LED del pannello.
- Boost a tempo, che torna da solo alla velocità di prima.
- Scene (velocità + modalità con un nome) e programmi settimanali.
- Contatore del filtro, contato dal server dalla data in cui segni il cambio.
- Storico con grafico e stima dei m³ ricambiati.
- Console dei frame mesh, topologia, formato del comando.
- Telecamera dal vivo (RTSP, oppure la finestra di un'app con ffmpeg su Windows).
- Tema scuro e chiaro, italiano, English, русский. Palette comandi con `Ctrl K`, tasti `1`-`5`.

![Storico](docs/img/history.png)

Boost, scene, programmi, filtro e storico sono fatti dal server, non dal recuperatore: funzionano finché il server è acceso. I dati stanno in `scripts/vortice_dashboard/data/` (esclusi da git).

Opzioni: `--camera-rtsp URL`, `--camera-window "titolo finestra" --camera-crop auto`, `--data-dir CARTELLA`, `--host` e `--device-port` per puntare al simulatore (`python scripts/vortice_dashboard/sim_device.py`).

Test (52 controlli contro il simulatore):

```
python scripts/vortice_dashboard/test_dashboard.py
```

### La demo online

La pagina su GitHub Pages usa gli stessi file dell'interfaccia vera. Cambia una cosa: `demo.js` sostituisce il server con un recuperatore simulato dentro il browser, con le stesse automazioni. Nessun dato lascia la pagina; programmi e storico restano nel `localStorage`. Si costruisce con `python scripts/build_demo.py _site` e si aggiorna da sola a ogni push (workflow `pages.yml`).

## Home Assistant

Copia `custom_components/vortice_hrw` nella cartella `config/custom_components/` di Home Assistant, oppure aggiungi questa repo come repository personalizzato in HACS. Poi riavvia e aggiungi l'integrazione "Vortice HRW".

L'integrazione si collega **direttamente** a `10.77.99.1:5555`, quindi l'istanza di Home Assistant deve essere nella rete del recuperatore. Espone un ventilatore (velocità, in modalità `assumed_state`) e un selettore per la modalità.

### Su un Raspberry Pi

Il recuperatore non esce su internet né sulla tua LAN: il Pi deve stare sempre collegato alla sua rete.

- Ethernet sulla LAN di casa, WiFi (`wlan0`) sul recuperatore. Se il WiFi ti serve per casa, usa una chiavetta USB.
- Con NetworkManager (attenzione agli spazi finali):

  ```
  nmcli con add type wifi ifname wlan0 con-name vortice ssid "VORTICE_HRW " wifi-sec.key-mgmt wpa-psk wifi-sec.psk "12345678    " ipv4.never-default yes
  ```

  `never-default` evita che il Pi provi a uscire su internet da quella rete.
- Il recuperatore accetta poche connessioni insieme (MAX_CONN 4): Pi, app e PC contano tutti.

## English summary

Local control and reverse engineering of the Vortice VORT HRW 30 MONO EVO HCS WiFi heat-recovery ventilator. The unit runs a painlessMesh 1.4.2 network (SSID `VORTICE_HRW ` with a trailing space, TCP 5555 on 10.77.99.1). Broadcast commands `S1`-`S5` (speed) and `M0`-`M3` (mode) are confirmed on the unit's LEDs. The unit never echoes commands, and power, auto modes and filter counter have no known network command. This repo has a web dashboard (dark/light, IT/EN/RU, boost, scenes, schedules, history), a Home Assistant integration, and the protocol analysis. [Live demo](https://eliseyrotar.github.io/vortice-hrw/) runs the same UI against a simulated unit in your browser.

## Avvertenze

Progetto indipendente, non affiliato a Vortice. Usalo solo su un dispositivo tuo. Le prove sono state fatte su un solo esemplare, quindi altri modelli o versioni di firmware possono comportarsi in modo diverso. Il materiale grezzo (APK e manuali del produttore, catture di rete, registrazioni della telecamera) non è incluso.

## Licenza

[MIT](LICENSE)
