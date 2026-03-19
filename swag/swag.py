#!/usr/bin/env python3
"""
Script principal du programme SW@G
"""

from src import static_site_generator
from pathlib import Path
import getopt, sys, os, configparser


def usage():
    print("""usage: swag [option] ...
  -h | --help    : afficher cette aide
  -i | --init    : créer un fichier config.ini dans le répertoire courant
  -b | --build   : générer le site dans le répertoire output/
  -s | --serve   : lancer un serveur de développement local
  -p | --port N  : port du serveur (défaut : 8000)
  --themes       : lister les thèmes disponibles""")


def init():
    if Path('config.ini').exists():
        print("config.ini existe déjà.")
        return

    assets_dir = Path(__file__).parent.absolute() / 'assets'
    with open('config.ini', 'w') as f:
        f.write("""\
[GENERAL]
tab: Titre de l'onglet
titre: Mon Nom
soustitre: Mon poste, Mon université
auteur: Mon Nom
favicon: favicon.ico
theme: default
default_highlightcss: vs.css
hal_id:

[LOGOS]
univ: Mon université
univimg: /data/img/logo_univ.png
univhref: https://www.mon-univ.fr
lab: Mon laboratoire
labimg: /data/img/logo_lab.png
labhref: https://mon-labo.fr

[CONTACT]
email: prenom.nom@univ.fr
telephone:
adresse:
bureau:

[PATHS]
content: content
output: output
data: data

[JSON_INDEXES]
blog: blog.json
enseignement: cours.json
software: software.json
""")
    print("config.ini créé. Éditez-le puis lancez : swag --build")


def list_themes():
    themes_dir = Path(__file__).parent.parent / 'assets' / 'themes'
    if not themes_dir.exists():
        print("Aucun thème trouvé.")
        return
    print("Thèmes disponibles :")
    for theme in sorted(themes_dir.iterdir()):
        if theme.is_dir():
            print(f"  - {theme.name}")


def serve_site(port=8000):
    """Lance un serveur de développement depuis output/."""
    import http.server
    import socketserver

    output_dir = Path("output")
    if not output_dir.exists():
        print("Aucun site généré. Lancez d'abord : swag --build")
        sys.exit(1)

    os.chdir(output_dir)
    try:
        with socketserver.TCPServer(("", port), http.server.SimpleHTTPRequestHandler) as httpd:
            print(f"Serveur démarré sur http://localhost:{port}")
            print("Ctrl+C pour arrêter")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServeur arrêté")
    except OSError as e:
        print(f"Erreur serveur : {e}")
        sys.exit(1)


def build():
    if not Path('config.ini').exists():
        print("config.ini introuvable. Lancez d'abord : swag --init")
        sys.exit(2)

    configini = configparser.ConfigParser()
    try:
        configini.read("config.ini")
    except configparser.Error as err:
        print(err)
        sys.exit(2)

    swag = static_site_generator.StaticSiteGenerator(configini)
    swag.build()


def main():
    try:
        opts, args = getopt.getopt(
            sys.argv[1:], "hibsp:",
            ["help", "init", "build", "serve", "port=", "themes"]
        )
    except getopt.GetoptError as err:
        print(err)
        usage()
        sys.exit(2)

    port = 8000

    for o, a in opts:
        if o in ("-p", "--port"):
            port = int(a)

    for o, a in opts:
        if o in ("-h", "--help"):
            usage()
            sys.exit()
        elif o in ("-i", "--init"):
            init()
        elif o in ("-b", "--build"):
            build()
        elif o in ("-s", "--serve"):
            serve_site(port)
        elif o == "--themes":
            list_themes()
        elif o in ("-p", "--port"):
            pass  # déjà traité


if __name__ == '__main__':
    main()
