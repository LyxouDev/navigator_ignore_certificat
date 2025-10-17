import argparse
import sys

DEFAULT_URL = "http://192.168.1.65"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Afficher une adresse web dans une fenêtre dédiée"
    )
    parser.add_argument(
        "--url",
        "-u",
        default=DEFAULT_URL,
        help="URL à afficher (défaut: %s)" % DEFAULT_URL,
    )
    parser.add_argument(
        "--title",
        "-t",
        default="Py Navigator",
        help="Titre de la fenêtre",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=1200,
        help="Largeur de la fenêtre en pixels",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=800,
        help="Hauteur de la fenêtre en pixels",
    )
    parser.add_argument(
        "--fullscreen",
        action="store_true",
        help="Ouvrir la fenêtre en plein écran",
    )
    return parser.parse_args()


def main():
    try:
        import webview
    except ImportError:
        print(
            "Le module 'pywebview' n'est pas installé. Installez-le avec: \n"
            "    python -m pip install pywebview",
            file=sys.stderr,
        )
        sys.exit(1)

    args = parse_args()

    window = webview.create_window(
        args.title,
        args.url,
        width=args.width,
        height=args.height,
        fullscreen=args.fullscreen,
    )
    # Démarre la boucle d'événements et affiche la fenêtre dédiée
    webview.start()


if __name__ == "__main__":
    main()