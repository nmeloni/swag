#!/usr/bin/env python3
"""
Script principal du programme SW@G
"""

from src import static_site_generator
from pathlib import Path
import getopt, sys, os, configparser, copy


def usage():
    print("""usage: swag [option] ...
  -h | --help        : afficher cette aide
  -q | --quickstart  : initialisation interactive guidée (projet complet)
  -i | --init        : créer un fichier config.ini dans le répertoire courant
  -b | --build       : générer le site dans le répertoire output/
  -s | --serve       : lancer un serveur de développement local
  -p | --port N      : port du serveur (défaut : 8000)
  --themes           : lister les thèmes disponibles""")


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
theme_alt:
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


def _ask(prompt, default=''):
    """Pose une question avec valeur par défaut."""
    display = f'{prompt} [{default}] : ' if default else f'{prompt} : '
    answer = input(display).strip()
    return answer if answer else default


def _ask_yn(prompt, default=True):
    """Pose une question oui/non."""
    default_str = 'o' if default else 'n'
    answer = input(f'{prompt} (o/n) [{default_str}] : ').strip().lower()
    if not answer:
        return default
    return answer in ('o', 'oui', 'y', 'yes')


def quickstart():
    # Vérification de l'état du répertoire
    if Path('config.ini').exists() or Path('content').exists():
        print("Attention : ce répertoire semble déjà initialisé (config.ini ou content/ détecté).")
        if not _ask_yn("Continuer quand même ?", default=False):
            print("Annulé.")
            return

    print("\n=== SWAG — Initialisation rapide ===\n")

    # --- Informations personnelles ---
    print("--- Informations personnelles ---")
    nom       = _ask("Votre nom             ", "Mon Nom")
    poste     = _ask("Votre poste           ", "Maître de conférences")
    email     = _ask("Votre email           ", "prenom.nom@univ.fr")
    telephone = _ask("Téléphone (optionnel) ", "")
    bureau    = _ask("Bureau (optionnel)    ", "")

    # --- Université et laboratoire ---
    print("\n--- Université et laboratoire ---")
    univ      = _ask("Nom de l'université   ", "Mon université")
    univhref  = _ask("URL de l'université   ", "https://")
    lab       = _ask("Nom du laboratoire    ", "Mon laboratoire")
    labhref   = _ask("URL du laboratoire    ", "https://")
    adresse   = _ask("Adresse postale       ", "")

    # --- Configuration du site ---
    print("\n--- Configuration du site ---")
    hal_id    = _ask("Identifiant HAL       ", "")

    # Thèmes disponibles
    themes_dir = Path(__file__).parent.parent / 'assets' / 'themes'
    available = [t.name for t in sorted(themes_dir.iterdir()) if t.is_dir()] if themes_dir.exists() else ['default', 'minimal']
    theme     = _ask(f"Thème ({'/'.join(available)})", "default")
    if theme not in available:
        print(f"Thème inconnu, utilisation de 'default'.")
        theme = 'default'

    # --- Sections à créer ---
    print("\n--- Sections à créer ---")
    do_enseignement = _ask_yn("Section Enseignement ?", default=True)
    do_blog         = _ask_yn("Section Blog ?        ", default=True)
    do_recherche    = _ask_yn("Section Recherche ?   ", default=True)
    do_software     = _ask_yn("Section Software ?    ", default=False)

    # Calcul des menu_order
    menu_order = {}
    order = 1
    for section, enabled in [('enseignement', do_enseignement), ('blog', do_blog),
                               ('recherche', do_recherche), ('software', do_software)]:
        if enabled:
            menu_order[section] = order
            order += 1

    # --- Génération de config.ini ---
    json_indexes = []
    if do_enseignement:
        json_indexes.append("enseignement: cours.json")
    if do_blog:
        json_indexes.append("blog: blog.json")
    if do_software:
        json_indexes.append("software: software.json")

    config_content = f"""\
[GENERAL]
tab: {nom}
titre: {nom}
soustitre: {poste}, {univ}
auteur: {nom}
favicon: favicon.ico
theme: {theme}
default_highlightcss: vs.css
hal_id: {hal_id}

[LOGOS]
univ: {univ}
univimg: /data/img/logo_univ.png
univhref: {univhref}
lab: {lab}
labimg: /data/img/logo_lab.png
labhref: {labhref}

[CONTACT]
email: {email}
telephone: {telephone}
adresse: {adresse}
bureau: {bureau}

[PATHS]
content: content
output: output
data: data

[JSON_INDEXES]
{chr(10).join(json_indexes)}
"""

    with open('config.ini', 'w') as f:
        f.write(config_content)

    # --- Création de l'arborescence ---
    created = []

    Path('data/img').mkdir(parents=True, exist_ok=True)
    created.append('data/img/')

    Path('content').mkdir(exist_ok=True)
    index_md = """\
---
template: accueil.html
js: accueil.js
idimg: /data/img/photo.jpg
---

Complétez ici votre présentation (quelques phrases sur vous, vos thèmes de recherche...).

Votre photo doit être placée dans `data/img/photo.jpg`.
"""
    Path('content/index.md').write_text(index_md)
    created.append('content/index.md')

    if do_enseignement:
        Path('content/enseignement').mkdir(exist_ok=True)
        Path('content/enseignement/index.md').write_text(f"""\
---
titre: Enseignement
menu_order: {menu_order['enseignement']}
js: enseignement.js
---

# Enseignement

Liste de mes cours et TD.
""")
        Path('content/enseignement/exemple-cours.md').write_text("""\
---
title: Titre du cours
year: 2026
thumbnail: /data/img/cours.png
---

# Titre du cours

Description du cours.

Pour ajouter un cours, créez un fichier .md dans ce dossier
avec les champs title, year et thumbnail dans le front matter.
""")
        created.append('content/enseignement/')

    if do_blog:
        Path('content/blog').mkdir(exist_ok=True)
        Path('content/blog/index.md').write_text(f"""\
---
titre: Blog
menu_order: {menu_order['blog']}
js: blog.js
---

# Blog

Mes articles et billets.
""")
        Path('content/blog/premier-article.md').write_text("""\
---
title: Mon premier article
date: 19/03/2026
---

# Mon premier article

Écrivez le contenu de votre article ici en Markdown.

Pour ajouter un nouvel article, créez un fichier .md dans ce dossier
avec les champs title et date dans le front matter.
""")
        created.append('content/blog/')

    if do_recherche:
        Path('content/recherche').mkdir(exist_ok=True)
        Path('content/recherche/index.md').write_text(f"""\
---
titre: Recherche
menu_order: {menu_order['recherche']}
js: recherche.js
---

# Recherche

Mes travaux et publications.
""")
        created.append('content/recherche/')

    if do_software:
        Path('content/software').mkdir(exist_ok=True)
        Path('content/software/index.md').write_text(f"""\
---
titre: Logiciels
menu_order: {menu_order['software']}
js: software.js
---

# Logiciels

Mes projets logiciels.
""")
        Path('content/software/exemple-logiciel.md').write_text("""\
---
title: Mon logiciel
year: 2026
thumbnail: /data/img/logiciel.png
---

# Mon logiciel

Description du logiciel.

Pour ajouter un logiciel, créez un fichier .md dans ce dossier
avec les champs title, year et thumbnail dans le front matter.
""")
        created.append('content/software/')

    # --- Message final ---
    print("\n=== Site initialisé ! ===\n")
    print("Répertoires et fichiers créés :")
    for item in created:
        print(f"  {item}")
    print()
    print("Prochaines étapes :")
    print("  1. Ajoutez votre photo dans   data/img/photo.jpg")
    print("  2. Éditez                     content/index.md")
    print("  3. Buildez le site :          swag --build")
    print("  4. Prévisualisez :            swag --serve")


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


def _make_config_copy(configini, overrides):
    """Crée une copie d'un ConfigParser avec des valeurs surchargées."""
    cfg = configparser.ConfigParser()
    for section in configini.sections():
        cfg.add_section(section)
        for key, value in configini.items(section):
            cfg.set(section, key, value)
    for section, pairs in overrides.items():
        if not cfg.has_section(section):
            cfg.add_section(section)
        for key, value in pairs.items():
            cfg.set(section, key, value)
    return cfg


def _generate_switcher_index(output_base, theme_main, theme_alt):
    """Génère output/index.html qui redirige selon la préférence stockée."""
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Chargement...</title>
<script>
var pref = localStorage.getItem('swag_theme') || 'v1';
window.location.replace('/' + pref + '/index.html');
</script>
<style>
body {{ font-family: sans-serif; text-align: center; padding: 3rem; color: #555; }}
a {{ margin: 0 1rem; color: inherit; }}
</style>
</head>
<body>
<p>Chargement...</p>
<p><a href="/v1/index.html">Thème {theme_main}</a> | <a href="/v2/index.html">Thème {theme_alt}</a></p>
</body>
</html>"""
    index_path = Path(output_base) / 'index.html'
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(html, encoding='utf-8')
    print(f'✓ Généré  : index.html (redirecteur dual-thème)')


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

    theme_alt = configini.get('GENERAL', 'theme_alt', fallback='').strip()

    if not theme_alt:
        swag = static_site_generator.StaticSiteGenerator(configini)
        swag.build()
        return

    theme_main = configini.get('GENERAL', 'theme', fallback='default')
    output_base = Path(configini.get('PATHS', 'output', fallback='output'))
    data_output = output_base / 'data'

    print(f'\n=== Build dual-thème : {theme_main} (v1) + {theme_alt} (v2) ===')

    # Build v1 (thème principal)
    cfg1 = _make_config_copy(configini, {'PATHS': {'output': str(output_base / 'v1')}})
    swag1 = static_site_generator.StaticSiteGenerator(
        cfg1, base_path='/v1', data_output_dir=data_output, alt_base_path='/v2'
    )
    swag1.build()

    # Build v2 (thème alternatif) — données déjà copiées
    cfg2 = _make_config_copy(configini, {
        'GENERAL': {'theme': theme_alt},
        'PATHS': {'output': str(output_base / 'v2')},
    })
    swag2 = static_site_generator.StaticSiteGenerator(
        cfg2, base_path='/v2', data_output_dir=data_output, alt_base_path='/v1', skip_data=True
    )
    swag2.build()

    _generate_switcher_index(output_base, theme_main, theme_alt)
    print(f'\n=== Terminé. Site dans {output_base}/ ===')


def main():
    try:
        opts, args = getopt.getopt(
            sys.argv[1:], "hqibsp:",
            ["help", "quickstart", "init", "build", "serve", "port=", "themes"]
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
        elif o in ("-q", "--quickstart"):
            quickstart()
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
