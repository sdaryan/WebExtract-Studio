# WebExtract Studio 1.0.0 · Deutsch

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md)

## Daten aus freigegebenen Seiten extrahieren

Wählen Sie in der persischen Oberfläche Zeilen statischer HTML-Tabellen oder Listen aus. Prüfen Sie die Vorschau und exportieren Sie nach Excel, CSV oder JSONL. SQLite speichert den Fortschritt seitenweise und verhindert Duplikate. Zeitpläne laufen nur bei geöffneter Anwendung.

## Installation und Probelauf

**1.** Laden Sie den Quellcode aus einem vertrauenswürdigen Repository und entpacken Sie ihn. Erstellen Sie im Projektverzeichnis eine virtuelle Umgebung mit Python 3.11.

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

Aktivieren Sie die Umgebung und installieren Sie die festgelegten Abhängigkeiten und den Browser. Der erste Download benötigt Internet. Verwenden Sie ein neues Ausgabeverzeichnis.

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** Das lokale Beispiel erzeugt drei eindeutige Datensätze. Der erste Befehl öffnet die Oberfläche. Der zweite setzt nur einen unterbrochenen Lauf mit unverändertem Projekt und gleichem Verzeichnis fort.

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

Beachten Sie Zugriffsrechte und robots-Regeln. Sicherungen sind unverschlüsselt. Die Weitergabe an externe Modelle erfordert ausdrückliche Zustimmung. Die Windows-Abnahme steht aus.

> [!WARNING]
> ⚠️ **Haftung und kommerzielle Nutzung:**
> Dieses unabhängige persönliche Projekt dient ausschließlich Lehre, Wissenschaft und Forschung. Jede kommerzielle Nutzung, industrielle Vervielfältigung oder Verwendung in gewinnorientierten Systemen erfordert die vorherige ausdrückliche schriftliche Genehmigung des ursprünglichen Herausgebers und des Eigentümers der Quellen. Der Autor haftet nicht für forschungsfremde Nutzung oder unbefugte Vermarktung.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
