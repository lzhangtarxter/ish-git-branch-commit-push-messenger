# Azure DevOps Ticket Git Helper

Sprache: [English](README.md) | [中文](README.zh-CN.md) | Deutsch

Leichtgewichtiges Flet-Desktop-Tool, das Azure-DevOps-Ticketdaten in gebraeuchliche Git-Texte umwandelt.

## Funktionen

- Eingabe von `Ticket-ID` und `Ticket-Titel`
- Automatisches Extrahieren der Ticket-ID aus einer Azure-DevOps-Ticket-URL
- Optionales Abrufen des Titels per PAT
- Integrierte UI-Sprachen: Chinesisch, Englisch und Deutsch mit automatischer Systemsprach-Erkennung
- Option zum Speichern von Login-Daten, letzter URL, PAT und relevanten Einstellungen
- Schaltflaeche zum Testen der Verbindung zur Azure-DevOps-API
- Automatische Generierung von Branch-Name, Commit-Nachricht und Push-Befehl
- Alle erzeugten Ausgaben lassen sich per Klick kopieren

## Branch-Regeln

- Sonderzeichen werden entfernt, Buchstaben, Ziffern, Leerzeichen, Unterstriche und Bindestriche bleiben erhalten
- Leerzeichen werden durch Unterstriche ersetzt
- Mehrere Unterstriche hintereinander werden zu einem zusammengefasst

## Voraussetzungen

- Python 3.10+
- Pipenv oder pip

## Lokal ausfuehren

Mit Pipenv:

```bash
pipenv install
pipenv run python main.py
```

Mit pip:

```bash
pip install flet
python main.py
```

## Automatisches Azure-DevOps-Lesen

- Die Anwendung kann eine Ticket-ID aus einer eingefuegten URL extrahieren
- Fuer das automatische Laden des Titels wird in der Regel ein PAT benoetigt
- Wenn "Login-Daten merken" aktiviert ist, werden URL, PAT und Einstellungen lokal gespeichert
- In Unternehmens-VPN- oder Zertifikat-Intercept-Umgebungen kann ein `CA-Zertifikatspfad` angegeben werden
- Die SSL-Pruefung kann in eingeschraenkten Umgebungen deaktiviert werden, sicherer ist jedoch ein korrektes CA-Zertifikat
- Optionale HTTP-Debug-Ausgaben zeigen Anfrage- und Antwortdetails im Terminal

> Das PAT sollte nur mit den minimal noetigen Rechten versehen werden, z. B. Work-Items-Leserechte.

## Paketierung

Mit Flet bauen:

```bash
pip install flet
flet build macos -v
flet build windows -v
```

Mit PyInstaller bauen:

```bash
pip install pyinstaller
pyinstaller --windowed --name TicketGitHelper main.py
```

Artefakte liegen typischerweise in:

- `build/macos/`
- `build/windows/`
- `dist/TicketGitHelper.app`
- `dist/TicketGitHelper.exe`
