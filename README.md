# Py Navigator — Afficher une URL dans une fenêtre dédiée

Ce projet permet d’ouvrir une adresse web (par défaut `https://192.168.1.65`) dans une fenêtre dédiée, avec plein écran optionnel, tout en contournant l’avertissement lié aux certificats auto‑signés.

## Prérequis
- Windows 10/11
- Microsoft Edge ou Google Chrome installé (navigateur Chromium)
- Python (utilise l’environnement virtuel présent dans `.env`) — non requis sur le poste cible si vous utilisez l’exécutable

## Installation
Dans le dossier du projet (`py_navigator`):

- Option rapide (utiliser le venv existant):
  - `.\.env\Scripts\python.exe -m pip install cryptography`
  - (Optionnel, non recommandé pour certifs auto‑signés) `.\.env\Scripts\python.exe -m pip install pywebview`

> Remarque: `requirements.txt` peut ne pas lister toutes les dépendances. La commande ci‑dessus installe la librairie nécessaire au contournement SPKI.

## Distribution sans Python (exécutable)
- Générer l’exécutable:
  - `.\build_exe.bat` (sans console) ou `.\build_exe.bat console` (avec console)
  - Produit: `dist\PyNavigator.exe`
- Déployer sur un poste cible:
  - Copiez `dist\PyNavigator.exe` (Edge ou Chrome doit être installé sur le poste).
- Utilisation:
  - `.\PyNavigator.exe --browser edge --mode app --url "https://192.168.1.65" --spki-auto`
  - `.\PyNavigator.exe --browser edge --mode kiosk --url "https://192.168.1.65" --spki-auto`
  - Profil isolé: `.\u200bPyNavigator.exe --user-data-dir ".\browser_profile"`

## Fichier de paramétrage (`config.ini`)
- Emplacement: à côté de `launch_browser.py` ou de l’exécutable `PyNavigator.exe`.
- Exemple (section `[navigator]`):
  ```ini
  [navigator]
  browser = edge
  mode = app
  url = https://192.168.1.65
  fullscreen = false
  ignore_cert = true
  spki_auto = true
  user_data_dir = browser_profile
  ```
- Priorité des paramètres:
  - Les options de la ligne de commande priment sur `config.ini` si elles sont fournies.
  - À défaut, les valeurs de `config.ini` sont utilisées; sinon, les valeurs par défaut du programme.

## Lancement recommandé (contourner l’avertissement SSL)
- Double‑clic: `start_navigator_spki.bat`
  - Ouvre Edge en mode application, plein écran
  - Ignore l’avertissement de certificat auto‑signé via `--ignore-certificate-errors` et liste SPKI
  - Utilise un profil isolé (`browser_profile`) pour éviter les politiques/profils existants

### Lancement via Python
- Edge, mode app, plein écran, SPKI auto:
  - `.\.env\Scripts\python.exe launch_browser.py --browser edge --mode app --url "https://192.168.1.65" --spki-auto`
- Kiosque (plein écran sans UI, fermeture via `Alt+F4`):
  - `.\.env\Scripts\python.exe launch_browser.py --browser edge --mode kiosk --url "https://192.168.1.65" --spki-auto`
- Chrome:
  - `.\.env\Scripts\python.exe launch_browser.py --browser chrome --mode app --url "https://192.168.1.65" --spki-auto`

## Options utiles (`launch_browser.py`)
- `--browser {edge|chrome}`: choisir le navigateur Chromium
- `--mode {app|window|kiosk}`: type de fenêtre
- `--url <URL>`: adresse à ouvrir (défaut: `https://192.168.1.65`)
- `--spki-auto`: calcule l’empreinte SPKI du certificat et la whiteliste
- `--user-data-dir <chemin>`: répertoire de profil isolé (par défaut `browser_profile`)
- `--fullscreen`: activer le plein écran
- `--no-fullscreen`: désactiver le plein écran
- `--no-ignore-cert`: ne pas ignorer les erreurs de certificat (sécurisé, mais avertissement possible)

## Personnalisation
- URL par défaut:
  - Modifier `DEFAULT_URL` dans `launch_browser.py`, ou 
  - Adapter le paramètre `--url` dans `start_navigator_spki.bat`
- Navigateur par défaut: remplacer `--browser edge` par `--browser chrome` dans le `.bat`
- Mode par défaut: remplacer `--mode app` par `--mode kiosk` pour un affichage plein écran sans UI

## Sécurité
- Le contournement via `--ignore-certificate-errors` et SPKI est destiné à des environnements contrôlés. Il réduit la protection offerte par la validation SSL standard.
- Pour une solution pérenne, installez l’autorité de certification racine du serveur dans Windows (“Autorités de certification racines de confiance”) ou utilisez un certificat public valide.

## Dépannage
- “Votre connexion n’est pas sécurisée” persiste:
  - Vérifiez que `--spki-auto` est utilisé (voir batch ou commande)
  - Assurez‑vous que le serveur répond bien en HTTPS sur `192.168.1.65`
  - Politiques d’entreprise: certaines politiques peuvent bloquer ces options; utilisez un profil isolé (`--user-data-dir`) ou installez la CA racine du serveur
- Edge/Chrome introuvable:
  - Le script détecte via registre/chemins usuels. Essayez `--browser chrome` si Edge n’est pas disponible
- Fenêtre non plein écran:
  - Mode `app`: utilise `--start-fullscreen`; mode `kiosk`: plein écran sans UI
  - Désactivez avec `--no-fullscreen` si besoin
- Profil isolé: pour repartir de zéro, supprimez le dossier `browser_profile` (il sera régénéré au prochain lancement)

## Fichiers du projet
- `launch_browser.py`: lance Edge/Chrome en mode dédié, plein écran par défaut, contournement SSL par SPKI
- `start_navigator_spki.bat`: batch de démarrage (double‑clic) avec SPKI auto
- `build_exe.bat`: script de build PyInstaller (génère `dist\PyNavigator.exe`)
- `PyNavigator.spec`: configuration PyInstaller (générée, modifiable si besoin)
- `webview_window.py`: alternative via `pywebview` (peut afficher des avertissements SSL)
- `requirements.txt`: dépendances (peut être incomplet selon vos besoins)

## Exemples rapides
- Double‑clic: `start_navigator_spki.bat`
- Ligne de commande:
  - `.\.env\Scripts\python.exe launch_browser.py --browser edge --mode app --url "https://192.168.1.65" --spki-auto`
  - `.\.env\Scripts\python.exe launch_browser.py --browser edge --mode kiosk --url "https://192.168.1.65" --spki-auto`

---
Si vous souhaitez un `.bat` supplémentaire (mode kiosk par défaut, navigateur Chrome, URL personnalisée), indiquez vos préférences et je l’ajoute.