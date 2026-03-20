# SW@G — Static Website Academic Generator

**SWAG** est un générateur de sites statiques écrit en Python, conçu pour les enseignants-chercheurs et académiques souhaitant publier leur site personnel simplement, sans infrastructure serveur ni base de données.

Un fichier Markdown → une page HTML. Un dossier → un site complet.

---

## Fonctionnalités

- **Conversion Markdown → HTML** avec extensions (tableaux, code, notes de bas de page)
- **Coloration syntaxique** du code via [Pygments](https://pygments.org/)
- **20 thèmes visuels** prêts à l'emploi, facilement interchangeables
- **Mode dual-thème** : générez deux versions du site et basculez de l'une à l'autre via un bouton flottant
- **Génération automatique des index JSON** à partir du front matter (blog, cours, logiciels)
- **Intégration HAL** : les publications récentes sont chargées automatiquement via l'API HAL
- **Initialisation interactive** (`swag --quickstart`) pour créer un projet complet en quelques secondes
- **Serveur de développement** intégré pour prévisualiser le site localement
- Aucune dépendance JavaScript côté serveur — tout est statique

---

## Prérequis

- Python 3.8+
- pip

---

## Installation

```bash
git clone https://github.com/votre-compte/swag.git
cd swag
python3 setup.py
```

Le script `setup.py` vérifie les dépendances Python (`markdown`, `pygments`), les installe si nécessaire, et crée un lien symbolique `swag` dans `~/.local/bin`.

Vérifiez que `~/.local/bin` est dans votre `PATH` :

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Vérification :

```bash
swag --help
```

---

## Démarrage rapide

La commande `--quickstart` crée un projet complet de façon interactive :

```bash
mkdir mon-site && cd mon-site
swag --quickstart
```

Elle pose une série de questions (nom, poste, université, laboratoire, identifiant HAL, thème, sections à activer) puis génère automatiquement :

- `config.ini` — configuration complète du site
- `content/index.md` — page d'accueil
- `content/blog/`, `content/enseignement/`, `content/recherche/`, `content/software/` — selon les sections choisies, avec des fichiers exemples commentés
- `data/img/` — dossier pour les images

```
=== SWAG — Initialisation rapide ===

--- Informations personnelles ---
Votre nom              [Mon Nom] :
Votre poste            [Maître de conférences] :
...
```

Puis buildez et prévisualisez :

```bash
swag --build
swag --serve
# Ouvrir http://localhost:8000
```

---

## Commandes

| Commande | Description |
|---|---|
| `swag --quickstart` | Initialisation interactive guidée (projet complet) |
| `swag --init` | Génère uniquement un `config.ini` vide |
| `swag --build` | Compile le site dans `output/` |
| `swag --serve` | Lance un serveur local sur le port 8000 |
| `swag --serve -p 8080` | Serveur sur un port personnalisé |
| `swag --themes` | Liste les thèmes disponibles |
| `swag --help` | Affiche l'aide |

---

## Structure d'un projet

```
mon-site/
├── config.ini              ← configuration du site
├── content/                ← sources Markdown
│   ├── index.md            ← page d'accueil (template: accueil.html)
│   ├── blog/
│   │   ├── index.md        ← liste des articles
│   │   └── mon-article.md
│   ├── enseignement/
│   │   ├── index.md
│   │   └── mon-cours.md
│   ├── recherche/
│   │   └── index.md
│   └── software/
│       ├── index.md
│       └── mon-logiciel.md
├── data/                   ← assets statiques (images, PDF...)
│   └── img/
│       ├── photo.jpg       ← photo de profil (nom configurable)
│       ├── logo_univ.png
│       └── logo_lab.png
└── output/                 ← site généré (déployez ce dossier)
```

En mode dual-thème (avec `theme_alt` défini), la structure de `output/` devient :

```
output/
├── index.html          ← redirige automatiquement selon la préférence stockée
├── v1/                 ← site complet avec le thème principal
│   ├── index.html
│   ├── blog/
│   └── assets/
├── v2/                 ← site complet avec le thème alternatif
│   ├── index.html
│   ├── blog/
│   └── assets/
└── data/               ← images, PDFs — une seule copie partagée entre v1 et v2
    └── img/
```

---

## Configuration (`config.ini`)

```ini
[GENERAL]
tab: Prénom Nom              # titre de l'onglet navigateur
titre: Prénom Nom            # nom affiché dans le header
soustitre: Maître de conférences, Mon université
auteur: Prénom Nom
favicon: favicon.ico
theme: default               # nom du thème principal (voir liste ci-dessous)
theme_alt:                   # thème alternatif (optionnel — active le mode dual-thème)
default_highlightcss: vs.css # thème de coloration syntaxique
hal_id: dupont-marie         # identifiant HAL (laisser vide si aucun)

[LOGOS]
univ: Mon université
univimg: /data/img/logo_univ.png
univhref: https://www.mon-univ.fr
lab: Mon laboratoire
labimg: /data/img/logo_lab.png
labhref: https://mon-labo.fr

[CONTACT]
email: prenom.nom@univ.fr
telephone: +33 4 XX XX XX XX
adresse: Bâtiment X, 123 rue de l'Université, 00000 Ville
bureau: Bureau X.XXX

[PATHS]
content: content
output: output
data: data

[JSON_INDEXES]
blog: blog.json              # index JSON généré automatiquement
enseignement: cours.json
software: software.json
```

---

## Front matter

Les fichiers Markdown utilisent un en-tête YAML entre `---` pour configurer la page.

### Page d'accueil (`content/index.md`)

```markdown
---
template: accueil.html
js: accueil.js
idimg: /data/img/photo.jpg   # chemin de la photo de profil (nom libre, tous formats)
---

Texte de présentation en Markdown...
```

La photo de profil peut avoir n'importe quel nom et format supporté par le navigateur (`.jpg`, `.png`, `.webp`, `.svg`...) — seul le champ `idimg` doit être mis à jour.

### Article de blog (`content/blog/mon-article.md`)

```markdown
---
title: Titre de l'article
date: 25/03/2026
---

Contenu en Markdown...
```

### Cours (`content/enseignement/mon-cours.md`)

```markdown
---
title: Algorithmique avancée
year: 2026
thumbnail: /data/img/algo.png
---

Description du cours...
```

### Logiciel (`content/software/mon-logiciel.md`)

```markdown
---
title: Mon logiciel
year: 2024
thumbnail: /data/img/logiciel.png
---

Description...
```

### Options communes

| Champ | Description |
|---|---|
| `template` | Template HTML à utiliser (`default.html` par défaut, `accueil.html` pour la home) |
| `js` | Module JavaScript à charger (`blog.js`, `enseignement.js`, `recherche.js`, `software.js`) |
| `titre` | Libellé dans le menu de navigation |
| `menu_order` | Ordre d'apparition dans le menu (entier, plus petit = plus à gauche) |
| `highlightcss` | Thème de coloration syntaxique pour cette page uniquement |

---

## Index JSON automatiques

La section `[JSON_INDEXES]` dans `config.ini` indique quelles sections doivent générer un index JSON. À chaque `swag --build`, SWAG scanne les fichiers `.md` de la section (sauf `index.md`), extrait leur front matter et génère un fichier JSON dans `output/data/json/`.

Ces JSON sont consommés par les modules JavaScript pour afficher les listes de cours, articles, logiciels.

> **Ne modifiez jamais ces fichiers JSON manuellement** — ils sont regénérés à chaque build. Éditez les front matters des fichiers `.md` à la place.

---

## Intégration HAL

Si `hal_id` est renseigné dans `config.ini`, il est injecté dans les templates sous forme de balise meta :

```html
<meta name="hal-id" content="dupont-marie">
```

Les modules `accueil.js` et `recherche.js` lisent cette balise et interrogent l'API HAL pour afficher automatiquement les publications récentes, sans aucune intervention manuelle.

---

## Coloration syntaxique

Le champ `default_highlightcss` dans `config.ini` définit le thème Pygments global. Les thèmes disponibles sont dans `assets/css/codehighlight/` :

| Thème | Style |
|---|---|
| `vs.css` | Visual Studio (clair) — défaut |
| `monokai.css` | Monokai (sombre) |
| `zenburn.css` | Zenburn (sombre, doux) |
| `github.css` | GitHub (clair) |
| `solarized.css` | Solarized |

Chaque page peut surcharger le thème global avec `highlightcss: monokai.css` dans son front matter.

---

## Mode dual-thème

SWAG peut générer deux versions visuellement distinctes du même site et les relier par un bouton de bascule.

### Activation

Ajoutez `theme_alt` dans `config.ini` :

```ini
[GENERAL]
theme: default
theme_alt: dos
```

`swag --build` génère alors :

- `output/v1/` — site avec le thème principal (`default`)
- `output/v2/` — site avec le thème alternatif (`dos`)
- `output/data/` — images et PDFs partagés (une seule copie)
- `output/index.html` — page de redirection qui envoie le visiteur vers sa version préférée

### Fonctionnement

Un bouton flottant `⬡` apparaît en bas à droite de chaque page. Il bascule vers la même page dans l'autre version et retient la préférence dans `localStorage`.

Lors de la première visite, `output/index.html` redirige automatiquement vers `v1/`. Les visites suivantes respectent le choix de l'utilisateur.

### Déploiement

Déployez le contenu de `output/` normalement — aucune configuration serveur particulière n'est requise.

> **Note :** sans `theme_alt`, le comportement est identique à avant : le site est généré directement dans `output/` (aucune régression).

---

## Galerie des thèmes

Pour changer de thème : `theme: nom_du_theme` dans `config.ini`.

> Les captures d'écran sont à placer dans `docs/themes/<nom_du_theme>.png`.

<table>

<tr><td colspan="3" align="center"><strong>── Modernes et polyvalents ──</strong></td></tr>
<tr>
  <td width="33%" align="center">
    <img src="docs/themes/default.png" width="100%"><br>
    <code>default</code><br>
    <sub>Inter, bleu ardoise, épuré</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/minimal.png" width="100%"><br>
    <code>minimal</code><br>
    <sub>Georgia serif, sobre</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/nordic.png" width="100%"><br>
    <code>nordic</code><br>
    <sub>Outfit, scandinave, très aéré</sub>
  </td>
</tr>
<tr>
  <td width="33%" align="center">
    <img src="docs/themes/slate.png" width="100%"><br>
    <code>slate</code><br>
    <sub>Inter, violet/gris, style Notion</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/dark.png" width="100%"><br>
    <code>dark</code><br>
    <sub>Fira Code, fond noir, GitHub Dark</sub>
  </td>
  <td width="33%"></td>
</tr>

<tr><td colspan="3" align="center"><strong>── Colorés et chaleureux ──</strong></td></tr>
<tr>
  <td width="33%" align="center">
    <img src="docs/themes/coral.png" width="100%"><br>
    <code>coral</code><br>
    <sub>Poppins, rose→violet, dynamique</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/sunset.png" width="100%"><br>
    <code>sunset</code><br>
    <sub>Nunito, terracotta, tons chauds</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/ocean.png" width="100%"><br>
    <code>ocean</code><br>
    <sub>Nunito, dégradé bleu marin</sub>
  </td>
</tr>
<tr>
  <td width="33%" align="center">
    <img src="docs/themes/forest.png" width="100%"><br>
    <code>forest</code><br>
    <sub>Lato, vert forêt, naturel</sub>
  </td>
  <td width="33%"></td>
  <td width="33%"></td>
</tr>

<tr><td colspan="3" align="center"><strong>── Classiques et typographiques ──</strong></td></tr>
<tr>
  <td width="33%" align="center">
    <img src="docs/themes/vintage.png" width="100%"><br>
    <code>vintage</code><br>
    <sub>Playfair Display, crème/bordeaux</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/paper.png" width="100%"><br>
    <code>paper</code><br>
    <sub>Libre Baskerville, journal académique</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/newspaper.png" width="100%"><br>
    <code>newspaper</code><br>
    <sub>Playfair Display, presse écrite</sub>
  </td>
</tr>

<tr><td colspan="3" align="center"><strong>── Technique et monospace ──</strong></td></tr>
<tr>
  <td width="33%" align="center">
    <img src="docs/themes/mono.png" width="100%"><br>
    <code>mono</code><br>
    <sub>JetBrains Mono, fond clair, prompt <code>&gt;</code></sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/retro.png" width="100%"><br>
    <code>retro</code><br>
    <sub>VT323, phosphore vert, CRT</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/ibm.png" width="100%"><br>
    <code>ibm</code><br>
    <sub>Share Tech Mono, phosphore ambre, IBM terminal</sub>
  </td>
</tr>
<tr>
  <td width="33%" align="center">
    <img src="docs/themes/dos.png" width="100%"><br>
    <code>dos</code><br>
    <sub>Interface Norton Commander, fenêtres DOS, bleu CGA</sub>
  </td>
  <td width="33%"></td>
  <td width="33%"></td>
</tr>

<tr><td colspan="3" align="center"><strong>── Design original ──</strong></td></tr>
<tr>
  <td width="33%" align="center">
    <img src="docs/themes/blueprint.png" width="100%"><br>
    <code>blueprint</code><br>
    <sub>Exo 2, plan technique, grille bleue</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/magazine.png" width="100%"><br>
    <code>magazine</code><br>
    <sub>Playfair Display, mise en page éditoriale</sub>
  </td>
  <td width="33%" align="center">
    <img src="docs/themes/polaroid.png" width="100%"><br>
    <code>polaroid</code><br>
    <sub>Caveat, liège, photos épinglées</sub>
  </td>
</tr>

<tr><td colspan="3" align="center"><strong>── Thème institutionnel ──</strong></td></tr>
<tr>
  <td width="33%" align="center">
    <img src="docs/themes/utln.png" width="100%"><br>
    <code>utln</code><br>
    <sub>Bandeau image, palette bleue UTLN</sub>
  </td>
  <td width="33%"></td>
  <td width="33%"></td>
</tr>

</table>

---

## Ajouter du contenu

### Nouvel article de blog

```bash
# Créer le fichier
cat > content/blog/mon-article.md << 'EOF'
---
title: Mon article
date: 25/03/2026
---

Contenu en Markdown.
EOF

# Rebuilder
swag --build
```

### Nouveau cours

Créer `content/enseignement/mon-cours.md` avec `title`, `year`, `thumbnail` dans le front matter. `swag --build` met à jour automatiquement `cours.json`.

### Nouveau logiciel

Créer `content/software/mon-logiciel.md` avec `title`, `year`, `thumbnail`. Même principe.

---

## Déploiement

Le dossier `output/` contient le site complet, prêt à être déployé sur n'importe quel hébergeur de fichiers statiques :

```bash
swag --build

# Exemples de déploiement
rsync -av output/ user@serveur:/var/www/html/
# ou
scp -r output/* user@serveur:/var/www/html/
# ou simplement copier output/ sur un serveur web
```

---

## Crédits

Ce projet a été développé avec l'assistance de [Claude](https://claude.ai) (Anthropic), qui est intervenu sur : l'implémentation de la commande `--quickstart`, la création des thèmes (`blueprint`, `magazine`, `polaroid`, `retro`, `ibm`, `dos`, et plusieurs autres), l'intégration HAL avec tri par date/type, le mode dual-thème avec bouton de bascule, et la rédaction de ce README.

---

## Licence

SWAG est distribué sous licence libre — voir le fichier [COPYING](COPYING).
