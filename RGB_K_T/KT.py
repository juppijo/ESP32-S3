from pathlib import Path

src = Path("/mnt/data/Kerze_T_4LEDs_v2.html")
dst = Path("/mnt/data/Kerze_T_4LEDs_v2_LED-Speicherung.html")

html = src.read_text(encoding="utf-8")

old = """\tfunction applyState(s, force) {
\t\tmodel = s;
\t\tsetGlow(s.out / 255);
\t\tif (force) { if (window.loadZeit) window.loadZeit(); if (window.syncAllLedPins) window.syncAllLedPins(); }
\t\tif (!force && Date.now() - lastTouch < 2500) {     // Nutzer bedient gerade: Regler nicht überschreiben
\t\t\tif (s.mode === 'fade') readout(s);
\t\t\treturn;
\t\t}
\t\trender(s);
\t\tupdateSleep(s);
\t\tupdateAlarm(s);
\t\tif (Array.isArray(s.leds) && window.syncLedPin) {
\t\t\t[13, 14, 15, 16].forEach((p, idx) => window.syncLedPin(p, s.leds[idx] > 0 ? 1 : 0));
\t\t} else if (s.led !== undefined && window.syncLedPin) {
\t\t\twindow.syncLedPin(13, s.led > 0 ? 1 : 0);
\t\t}
\t}
"""
new = """\tasync function applyState(s, force) {
\t\tmodel = s;
\t\tsetGlow(s.out / 255);
\t\t// Beim ersten Verbinden zuerst die lokal gespeicherten LED-Zustände
\t\t// einzeln an den ESP32 übertragen. Die Zeitschaltungen werden weiterhin
\t\t// wie bisher direkt vom ESP32 geladen.
\t\tif (force) {
\t\t\tif (window.loadZeit) await window.loadZeit();
\t\t\tif (window.syncAllLedPins) await window.syncAllLedPins();
\t\t}
\t\tif (!force && Date.now() - lastTouch < 2500) {     // Nutzer bedient gerade: Regler nicht überschreiben
\t\t\tif (s.mode === 'fade') readout(s);
\t\t\treturn;
\t\t}
\t\trender(s);
\t\tupdateSleep(s);
\t\tupdateAlarm(s);
\t\t// Den ESP32-Zustand erst bei späteren Statusabfragen übernehmen.
\t\t// Beim ersten Verbinden haben die lokal gespeicherten Zustände Vorrang.
\t\tif (!force && Array.isArray(s.leds) && window.syncLedPin) {
\t\t\t[13, 14, 15, 16].forEach((p, idx) => window.syncLedPin(p, s.leds[idx] > 0 ? 1 : 0));
\t\t} else if (!force && s.led !== undefined && window.syncLedPin) {
\t\t\twindow.syncLedPin(13, s.led > 0 ? 1 : 0);
\t\t}
\t}
"""
if old not in html:
    raise RuntimeError("Der erwartete applyState-Abschnitt wurde nicht gefunden; Datei wurde nicht geändert.")
html = html.replace(old, new, 1)

old2 = """\t\tasync function syncPinsFromStatus() {
\t\t\ttry {
\t\t\t\tconst r = await fetch(getBase() + '/status', { mode: 'cors', cache: 'no-store' });
\t\t\t\tif (!r.ok) return;
\t\t\t\tconst data = await r.json();
\t\t\t\tif (Array.isArray(data.pins)) {
\t\t\t\t\tdata.pins.forEach(item => {
\t\t\t\t\t\tif (item.pin in state) {
\t\t\t\t\t\t\tstate[item.pin] = item.value ? 1 : 0;
\t\t\t\t\t\t\trenderBtn(item.pin);
\t\t\t\t\t\t}
\t\t\t\t\t});
\t\t\t\t\tsaveLocal();
\t\t\t\t}
\t\t\t} catch {}
\t\t}
"""
new2 = """\t\tasync function restorePinsToEsp32() {
\t\t\t// Jeder Pin wird separat gesetzt, damit die vier LEDs unabhängig bleiben.
\t\t\t// Die Zustände stammen aus localStorage und werden nicht voneinander abgeleitet.
\t\t\tfor (const pin of pins) {
\t\t\t\ttry {
\t\t\t\t\tawait call(`/set?pin=${pin}&state=${state[pin]}`, 3000);
\t\t\t\t} catch (e) {
\t\t\t\t\tsetOnline(false);
\t\t\t\t\tshowStatus(friendlyError(e), false);
\t\t\t\t\treturn;
\t\t\t\t}
\t\t\t}
\t\t}
"""
if old2 not in html:
    raise RuntimeError("Der erwartete syncPinsFromStatus-Abschnitt wurde nicht gefunden; Datei wurde nicht geändert.")
html = html.replace(old2, new2, 1)

html = html.replace("window.syncAllLedPins = syncPinsFromStatus;", "window.syncAllLedPins = restorePinsToEsp32;", 1)
html = html.replace("applyState(s, firstSync);", "await applyState(s, firstSync);", 1)

dst.write_text(html, encoding="utf-8")
print(f"Fertig erstellt: {dst}")
print(f"Dateigröße: {dst.stat().st_size:,} Bytes")
