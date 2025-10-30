import argparse
import base64
import hashlib
import os
import shutil
import socket
import ssl
import subprocess
import sys
import configparser
from urllib.parse import urlparse

try:
    import winreg
except Exception:
    winreg = None

DEFAULT_URL = "https://supervision-pc/WebClient"


def get_base_dir():
    # Répertoire du script ou de l’exécutable PyInstaller
    try:
        return os.path.dirname(os.path.abspath(sys.argv[0]))
    except Exception:
        return os.path.dirname(os.path.abspath(__file__))


def load_config(config_path: str | None):
    cfg = {
        "browser": None,
        "mode": None,
        "url": None,
        "fullscreen": None,
        "ignore_cert": None,
        "spki_auto": None,
        "user_data_dir": None,
    }
    if not config_path:
        # Chemin par défaut à côté du script/exe
        config_path = os.path.join(get_base_dir(), "config.ini")
    if not os.path.isfile(config_path):
        return cfg
    parser = configparser.ConfigParser()
    try:
        parser.read(config_path, encoding="utf-8")
        section = "navigator"
        if parser.has_section(section):
            if parser.has_option(section, "browser"):
                cfg["browser"] = parser.get(section, "browser").strip()
            if parser.has_option(section, "mode"):
                cfg["mode"] = parser.get(section, "mode").strip()
            if parser.has_option(section, "url"):
                cfg["url"] = parser.get(section, "url").strip()
            if parser.has_option(section, "fullscreen"):
                cfg["fullscreen"] = parser.getboolean(section, "fullscreen")
            if parser.has_option(section, "ignore_cert"):
                cfg["ignore_cert"] = parser.getboolean(section, "ignore_cert")
            if parser.has_option(section, "spki_auto"):
                cfg["spki_auto"] = parser.getboolean(section, "spki_auto")
            if parser.has_option(section, "user_data_dir"):
                cfg["user_data_dir"] = parser.get(section, "user_data_dir").strip()
    except Exception as e:
        print(f"Lecture config.ini échouée: {e}", file=sys.stderr)
    return cfg


def parse_args():
    parser = argparse.ArgumentParser(description="Lance Edge/Chrome en mode dédié (plein écran optionnel).")
    parser.add_argument("--browser", choices=["edge", "chrome"], default="edge", help="Navigateur à utiliser")
    parser.add_argument("--mode", choices=["app", "window", "kiosk"], default="app", help="Mode d'ouverture")
    parser.add_argument("--url", default=DEFAULT_URL, help="URL à ouvrir")
    parser.add_argument("--no-ignore-cert", dest="ignore_cert", action="store_false", help="Ne pas ignorer les erreurs de certificat")
    parser.add_argument("--fullscreen", dest="fullscreen", action="store_true", help="Activer le plein écran")
    parser.add_argument("--no-fullscreen", dest="fullscreen", action="store_false", help="Désactiver le plein écran")
    parser.add_argument("--spki-auto", action="store_true", help="Calculer et appliquer l’empreinte SPKI pour ignorer l’avertissement SSL")
    parser.add_argument("--user-data-dir", default=None, help="Spécifier un répertoire de profil navigateur isolé")
    parser.add_argument("--config", default=None, help="Chemin vers le fichier de configuration INI")
    parser.set_defaults(ignore_cert=True, fullscreen=False)
    return parser.parse_args()


def cli_provided(option_name: str) -> bool:
    # Vérifie si l’option a été explicitement fournie en ligne de commande
    tokens = set(sys.argv[1:])
    return any(t.startswith(f"--{option_name}") for t in tokens) or (
        option_name in {"no-fullscreen", "no-ignore-cert"} and any(t.startswith(f"--{option_name}") for t in tokens)
    )


def _reg_app_path(exe_name: str):
    if not winreg:
        return None
    subkey = "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\App Paths\\" + exe_name
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(hive, subkey) as key:
                value, _ = winreg.QueryValueEx(key, None)  # Valeur par défaut
                if value and os.path.isfile(value):
                    return value
        except OSError:
            pass
    return None


def _common_paths():
    localappdata = os.environ.get("LOCALAPPDATA", os.path.expandvars(r"%USERPROFILE%\AppData\Local"))
    return [
        os.path.join("C:\\Program Files", "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join("C:\\Program Files (x86)", "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(localappdata, "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join("C:\\Program Files", "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join("C:\\Program Files (x86)", "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(localappdata, "Google", "Chrome", "Application", "chrome.exe"),
    ]


def find_browser_executable(browser: str):
    exe = "msedge.exe" if browser == "edge" else "chrome.exe"
    path = shutil.which(exe)
    if path:
        return path
    path = _reg_app_path(exe)
    if path:
        return path
    for p in _common_paths():
        if p.lower().endswith(exe) and os.path.isfile(p):
            return p
    return None


def parse_host_port_from_url(url: str):
    parsed = urlparse(url)
    host = parsed.hostname
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    return host, port, parsed.scheme


def compute_spki_fingerprint(host: str, port: int = 443, timeout: float = 3.0):
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                der_cert = ssock.getpeercert(True)
        try:
            from cryptography import x509
            from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
            cert = x509.load_der_x509_certificate(der_cert)
            spki = cert.public_key().public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo)
            fp = base64.b64encode(hashlib.sha256(spki).digest()).decode("ascii")
            return fp
        except Exception as e:
            print(f"SPKI: échec du calcul via cryptography: {e}", file=sys.stderr)
            return None
    except Exception as e:
        print(f"SPKI: échec de récupération du certificat sur {host}:{port} ({e})", file=sys.stderr)
        return None


def build_command(path: str, browser: str, url: str, mode: str, ignore_cert: bool, fullscreen: bool, spki_fp: str | None, user_data_dir: str | None):
    cmd = [path]

    if user_data_dir:
        cmd.append(f"--user-data-dir={user_data_dir}")

    if ignore_cert:
        cmd.append("--ignore-certificate-errors")
        if spki_fp:
            cmd.append(f"--ignore-certificate-errors-spki-list={spki_fp}")

    if mode == "kiosk":
        if browser == "edge":
            cmd.extend(["--kiosk", url])
            if fullscreen:
                cmd.append("--edge-kiosk-type=fullscreen")
        else:  # chrome
            cmd.extend(["--kiosk", f"--app={url}"])
    elif mode == "app":
        cmd.append(f"--app={url}")
        if fullscreen:
            cmd.append("--start-fullscreen")
    else:  # window
        cmd.append(url)
        if fullscreen:
            cmd.append("--start-fullscreen")

    return cmd


def launch(cmd):
    try:
        subprocess.Popen(cmd)
        return True
    except Exception as e:
        print(f"Erreur de lancement: {e}", file=sys.stderr)
        return False


def open_default(url: str):
    try:
        os.startfile(url)
        return True
    except Exception as e:
        print(f"Impossible d'ouvrir l'URL via le navigateur par défaut: {e}", file=sys.stderr)
        return False


def main():
    args = parse_args()
    base_dir = get_base_dir()
    cfg = load_config(args.config)

    # Fusion config + CLI (CLI prioritaire si fourni)
    browser = args.browser if cli_provided("browser") else (cfg["browser"] or args.browser)
    mode = args.mode if cli_provided("mode") else (cfg["mode"] or args.mode)
    url = args.url if cli_provided("url") else (cfg["url"] or args.url)
    fullscreen = args.fullscreen if (cli_provided("fullscreen") or cli_provided("no-fullscreen")) else (
        cfg["fullscreen"] if cfg["fullscreen"] is not None else args.fullscreen
    )
    ignore_cert = args.ignore_cert if cli_provided("no-ignore-cert") else (
        cfg["ignore_cert"] if cfg["ignore_cert"] is not None else args.ignore_cert
    )
    spki_auto = args.spki_auto if cli_provided("spki-auto") else (
        cfg["spki_auto"] if cfg["spki_auto"] is not None else args.spki_auto
    )
    user_data_dir = args.user_data_dir if cli_provided("user-data-dir") else (
        cfg["user_data_dir"] if cfg["user_data_dir"] is not None else args.user_data_dir
    )
    if not user_data_dir:
        user_data_dir = os.path.join(base_dir, "browser_profile")
    elif not os.path.isabs(user_data_dir):
        user_data_dir = os.path.join(base_dir, user_data_dir)

    path = find_browser_executable(browser)

    spki_fp = None
    if spki_auto:
        host, port, scheme = parse_host_port_from_url(url)
        if host and scheme == "https":
            spki_fp = compute_spki_fingerprint(host, port=port)
            if spki_fp:
                print(f"SPKI calculé: {spki_fp}")
        else:
            print("SPKI: URL non-HTTPS ou hôte invalide; contournement SPKI ignoré.")

    if path:
        cmd = build_command(path, browser, url, mode, ignore_cert, fullscreen, spki_fp, user_data_dir)
        ok = launch(cmd)
        if not ok:
            print("Ouverture via le navigateur par défaut…", file=sys.stderr)
            open_default(url)
    else:
        print("Navigateur demandé introuvable, ouverture via le navigateur par défaut.")
        open_default(url)


if __name__ == "__main__":
    main()