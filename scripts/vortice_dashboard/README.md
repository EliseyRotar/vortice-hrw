# Vortice HRW dashboard (v3)

Pannello web locale per il VORT HRW 30 MONO EVO HCS WiFi (codice 12443).
Parla col recuperatore sulla sua rete mesh (10.77.99.1:5555) come un nodo painlessMesh.

## Avvio

```
pip install aiohttp
python server.py --port 8088
```

Poi apri http://localhost:8088 (anche da telefono sulla stessa LAN: http://IP-DEL-PC:8088).

Opzioni utili:

- `--camera-window "Android Emulator - boykeep:5554" --camera-crop auto` prende il video della
  K30 dalla finestra dell'app BoyKeep nell'emulatore (solo Windows, serve ffmpeg).
- `--camera-rtsp URL` per una telecamera con RTSP vero.
- `--data-dir CARTELLA` dove salvare programmi, scene, filtro e storico (default `data/`).
- `--host / --device-port` per puntare al simulatore (`python sim_device.py`, porta 15555).

La porta 8080 su questo PC è già usata da Caddy (image_hosting), per questo il default nei
config è 8088.

## Cosa fa

- Velocità 1-5 e modalità M0-M3 (entrambe verificate sui LED del pannello, sessione 20).
- Animazione del flusso d'aria che segue velocità e modalità, gauge, copia dei LED del pannello.
- Boost a tempo (torna da solo alla velocità di prima), scene, programmi settimanali.
- Contatore filtro (il recuperatore non lo espone in rete: conta i giorni dal cambio che segni).
- Storico velocità/modalità con grafico 6 h / 24 h / 7 giorni, stima m³ ricambiati.
- Telecamera dal vivo con schermo intero e foto.
- Rete mesh: topologia, dati del collegamento, traffico grezzo dei frame, formato comando.
- Tema scuro e chiaro, italiano / English / русский, palette comandi (Ctrl K), tasti 1-5.

Limiti veri: il recuperatore non risponde ai comandi e non manda il suo stato, quindi la velocità
mostrata è "inviata" finché non cambia qualcosa dal pannello. Acceso/spento, auto, umidità,
contatore filtro interno non hanno un comando di rete noto. Timer, scene e programmi girano su
questo server: funzionano solo finché resta acceso.

## Test

```
python test_dashboard.py
```

52 controlli contro il simulatore (comandi, automazioni, persistenza, errori).

## Raspberry Pi con Home Assistant

Sì, il Pi deve stare sempre collegato alla rete `VORTICE_HRW `: il recuperatore non esce su
internet né sulla rete di casa, si parla solo con la sua rete.

- Ethernet del Pi sulla LAN di casa, WiFi del Pi (wlan0) sul recuperatore. Se il Pi usa già il
  WiFi per casa, aggiungi una chiavetta WiFi USB.
- SSID `VORTICE_HRW` con uno spazio finale, password `12345678` con quattro spazi finali.
  Con NetworkManager:
  `nmcli con add type wifi ifname wlan0 con-name vortice ssid "VORTICE_HRW " wifi-sec.key-mgmt wpa-psk wifi-sec.psk "12345678    " ipv4.never-default yes`
  (`never-default` evita che il Pi provi a uscire su internet da lì).
- L'integrazione HA si collega direttamente a 10.77.99.1:5555, non serve questo server.
- Se vuoi anche questa dashboard sul Pi: `python3 server.py --port 8088` come servizio systemd.
  La telecamera via emulatore Android non gira sul Pi.
- Il recuperatore accetta poche connessioni insieme (MAX_CONN 4): Pi, app e PC contano tutti.
