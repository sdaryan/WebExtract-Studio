# WebExtract Studio 1.0.0 · Français

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md)

## Extraire des données avec autorisation

Sélectionnez les lignes de tableaux ou de listes HTML statiques dans l’interface en persan. Prévisualisez les champs et exportez en Excel, CSV ou JSONL. SQLite enregistre chaque page et élimine les doublons. La planification exige que l’application reste ouverte.

## Installation et essai

**1.** Téléchargez les sources depuis un dépôt fiable et décompressez-les. À la racine du projet, créez un environnement virtuel Python 3.11.

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

Activez-le puis installez les versions fixées et le navigateur. Le premier téléchargement exige Internet. Utilisez un nouveau dossier pour la démonstration locale.

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** Le résultat contient trois enregistrements distincts. La première commande ouvre l’interface. La seconde reprend uniquement une tâche interrompue avec le même projet et le même dossier.

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

Respectez les droits d’accès et les règles robots. Les sauvegardes ne sont pas chiffrées. Tout envoi à un modèle externe exige une autorisation explicite. La validation Windows reste à faire.

> [!WARNING]
> ⚠️ **Responsabilité et utilisation commerciale:**
> Ce projet personnel indépendant est strictement réservé à l’enseignement et à la recherche scientifique et universitaire. Toute exploitation commerciale, reproduction industrielle ou utilisation dans un système lucratif exige l’autorisation écrite, expresse et préalable de l’éditeur d’origine et du propriétaire des sources. L’auteur décline toute responsabilité en cas d’utilisation hors recherche ou de commercialisation non autorisée.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
