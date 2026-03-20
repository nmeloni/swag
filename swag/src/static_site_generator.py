#!/usr/bin/env python3
"""
Générateur de site statique SWAG
"""

import json
import re
import shutil
from datetime import datetime
from pathlib import Path

from .markdown_parser import MarkdownParser
from .template_engine import TemplateEngine

# Répertoire des assets SWAG (relatif à ce fichier)
SWAG_ASSETS_DIR = Path(__file__).parent.parent.parent / 'assets'


class StaticSiteGenerator:
    """Générateur de site statique principal"""

    def __init__(self, configini, base_path='', data_output_dir=None,
                 alt_base_path=None, skip_data=False):
        # Chemins du projet
        self.content_dir = Path(configini['PATHS']['content'])
        self.output_dir = Path(configini['PATHS']['output'])
        self.output_assets_dir = self.output_dir / 'assets'
        self.output_data_dir = Path(data_output_dir) if data_output_dir else self.output_dir / 'data'
        self.static_data_dir = Path(configini.get('PATHS', 'data', fallback='data'))

        # Mode dual-thème
        self.base_path = base_path        # ex: '/v1' ou ''
        self.alt_base_path = alt_base_path  # ex: '/v2' ou None
        self.skip_data = skip_data

        # Thème
        theme = configini.get('GENERAL', 'theme', fallback='default')
        self.theme_dir = SWAG_ASSETS_DIR / 'themes' / theme
        self.template_dir = self.theme_dir / 'templates'
        self.theme_css_dir = self.theme_dir / 'css'
        self.shared_css_dir = SWAG_ASSETS_DIR / 'css'
        self.shared_js_dir = SWAG_ASSETS_DIR / 'js'

        # Index JSON à générer automatiquement : { nom_section: fichier.json }
        self.json_indexes = {}
        if configini.has_section('JSON_INDEXES'):
            for section_dir, json_file in configini['JSON_INDEXES'].items():
                self.json_indexes[section_dir.strip()] = json_file.strip()

        # Moteurs
        self.parser = MarkdownParser()
        self.template_engine = TemplateEngine(self.template_dir)

        # Métadonnées globales du site
        self.site_metadata = {
            'favicon':            configini.get('GENERAL', 'favicon',            fallback=''),
            'tab':                configini.get('GENERAL', 'tab',                fallback=''),
            'titre':              configini.get('GENERAL', 'titre',              fallback=''),
            'soustitre':          configini.get('GENERAL', 'soustitre',          fallback=''),
            'hal_id':             configini.get('GENERAL', 'hal_id',             fallback=''),
            'default_highlightcss': configini.get('GENERAL', 'default_highlightcss', fallback='vs.css'),
            'date_generation':    datetime.now().strftime('%d/%m/%Y à %H:%M'),
            'univ':               configini.get('LOGOS',   'univ',               fallback=''),
            'univimg':            configini.get('LOGOS',   'univimg',            fallback=''),
            'univhref':           configini.get('LOGOS',   'univhref',           fallback=''),
            'lab':                configini.get('LOGOS',   'lab',                fallback=''),
            'labimg':             configini.get('LOGOS',   'labimg',             fallback=''),
            'labhref':            configini.get('LOGOS',   'labhref',            fallback=''),
            'email':              configini.get('CONTACT', 'email',              fallback=''),
            'telephone':          configini.get('CONTACT', 'telephone',          fallback=''),
            'adresse':            configini.get('CONTACT', 'adresse',            fallback=''),
            'bureau':             configini.get('CONTACT', 'bureau',             fallback=''),
        }

        self.site_metadata['menu'] = self._generate_menu()
        self.site_metadata['footer'] = self._generate_footer()

    # ------------------------------------------------------------------ #
    # Front matter
    # ------------------------------------------------------------------ #

    def _extract_frontmatter(self, content):
        """
        Extrait le front matter (---\\nclé: valeur\\n---) d'un fichier markdown.

        Returns:
            tuple: (dict metadata, str remaining_content)
        """
        if not content.startswith('---'):
            return {}, content

        parts = content.split('---', 2)
        if len(parts) < 3:
            return {}, content

        metadata = {}
        for line in parts[1].strip().split('\n'):
            line = line.strip()
            if ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()

        return metadata, parts[2].strip()

    def _read_frontmatter_only(self, md_file):
        """Lit uniquement le front matter d'un fichier markdown (sans parser le contenu)."""
        try:
            content = Path(md_file).read_text(encoding='utf-8')
            metadata, _ = self._extract_frontmatter(content)
            return metadata
        except Exception:
            return {}

    # ------------------------------------------------------------------ #
    # Menu et footer
    # ------------------------------------------------------------------ #

    def _generate_menu(self):
        """
        Génère le HTML du menu à partir des sous-dossiers contenant un index.md.
        L'ordre est déterminé par le champ `menu_order` du front matter de l'index.md
        (défaut 999, tri alphabétique en cas d'égalité).
        """
        if not self.content_dir.exists():
            return f'<ul><li><a href="{self.base_path}/index.html">Home</a></li></ul>'

        items = []
        for d in self.content_dir.iterdir():
            if not d.is_dir():
                continue
            index_md = d / 'index.md'
            if not index_md.exists():
                continue
            meta = self._read_frontmatter_only(index_md)
            label = meta.get('titre', d.name.capitalize())
            order = int(meta.get('menu_order', 999))
            items.append((order, d.name, label))

        items.sort(key=lambda x: (x[0], x[1]))

        html = f'<ul><li><a href="{self.base_path}/index.html">Home</a></li>'
        for _, name, label in items:
            html += f'<li><a href="{self.base_path}/{name}/index.html">{label}</a></li>'
        html += '</ul>'
        return html

    def _generate_footer(self):
        """Génère le HTML du footer."""
        return (
            '<p>Powered by <a href="https://plmlab.math.cnrs.fr/melon359/swag"><b>SWAG</b></a></p>\n'
            f'<p>MaJ {self.site_metadata["date_generation"]}</p>'
        )

    # ------------------------------------------------------------------ #
    # Copie des assets statiques
    # ------------------------------------------------------------------ #

    def _copy_if_newer(self, source, destination):
        """Copie source → destination seulement si source est plus récent."""
        source, destination = Path(source), Path(destination)
        if not source.exists():
            return False
        if not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            return True
        if source.stat().st_mtime > destination.stat().st_mtime:
            shutil.copy2(source, destination)
            return True
        return False

    def _copy_static_assets(self):
        """Copie les assets statiques : CSS du thème, JS partagé, données du site."""
        print('\n=== Copie des assets ===')

        # CSS du thème + shared.css → output/assets/css/style.css
        theme_css  = self.theme_css_dir / 'style.css'
        shared_css = self.shared_css_dir / 'shared.css'
        dest = self.output_assets_dir / 'css' / 'style.css'
        if theme_css.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            content = theme_css.read_text(encoding='utf-8')
            if shared_css.exists():
                content += '\n' + shared_css.read_text(encoding='utf-8')
            dest.write_text(content, encoding='utf-8')
            print(f'✓ Généré  : CSS thème ({self.theme_dir.name}) + shared.css → {dest}')
        else:
            print(f'⚠ CSS du thème introuvable : {theme_css}')

        # CSS de coloration syntaxique (tous les fichiers du dossier codehighlight/)
        hl_dir = self.shared_css_dir / 'codehighlight'
        if hl_dir.exists():
            for css_file in hl_dir.glob('*.css'):
                dest = self.output_assets_dir / 'css' / css_file.name
                copied = self._copy_if_newer(css_file, dest)
                if copied:
                    print(f'✓ Copié  : {css_file.name}')

        # Tous les JS partagés → output/assets/js/
        if self.shared_js_dir.exists():
            for js_file in self.shared_js_dir.glob('*.js'):
                dest = self.output_assets_dir / 'js' / js_file.name
                copied = self._copy_if_newer(js_file, dest)
                if copied:
                    print(f'✓ Copié  : {js_file.name}')

        # Favicon à la racine de output/
        favicon = self.site_metadata.get('favicon', '')
        if favicon:
            fav_path = Path(favicon)
            if fav_path.exists():
                dest = self.output_dir / fav_path.name
                copied = self._copy_if_newer(fav_path, dest)
                if copied:
                    print(f'✓ Copié  : favicon')

        # Données statiques du site (images, PDFs, etc.)
        if self.skip_data:
            print('⤼ Données statiques : ignorées (déjà copiées)')
        elif self.static_data_dir.exists():
            for f in self.static_data_dir.glob('**/*'):
                if f.is_file() and not f.name.endswith('~'):
                    rel = f.relative_to(self.static_data_dir)
                    dest = self.output_data_dir / rel
                    copied = self._copy_if_newer(f, dest)
                    if copied:
                        print(f'✓ Copié  : data/{rel}')

    # ------------------------------------------------------------------ #
    # Génération automatique des index JSON
    # ------------------------------------------------------------------ #

    def _generate_json_indexes(self):
        """
        Génère automatiquement les fichiers JSON d'index depuis les front matters.

        Pour chaque section configurée dans [JSON_INDEXES], scanne les fichiers .md
        (hors index.md), extrait le front matter et ajoute un champ 'url' calculé.
        """
        if not self.json_indexes:
            return

        print('\n=== Génération des index JSON ===')
        json_dir = self.output_data_dir / 'json'
        json_dir.mkdir(parents=True, exist_ok=True)

        for section_name, json_filename in self.json_indexes.items():
            section_dir = self.content_dir / section_name
            if not section_dir.exists():
                print(f'⚠ Section introuvable : {section_dir}')
                continue

            items = []
            for md_file in sorted(section_dir.glob('*.md')):
                if md_file.name == 'index.md':
                    continue
                meta = self._read_frontmatter_only(md_file)
                if not meta:
                    continue
                item = dict(meta)
                item['url'] = md_file.stem + '.html'
                items.append(item)

            output_path = json_dir / json_filename
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(items, f, ensure_ascii=False, indent=2)
            print(f'✓ {json_filename} généré ({len(items)} entrées)')

    # ------------------------------------------------------------------ #
    # Bouton de changement de thème (mode dual-thème)
    # ------------------------------------------------------------------ #

    def _render_switcher(self):
        """Génère le bouton flottant de changement de thème."""
        from_path = self.base_path
        to_path = self.alt_base_path
        return (
            f'<div id="swag-theme-switcher">'
            f'<button onclick="(function(){{'
            f'var p=window.location.pathname;'
            f'localStorage.setItem(\'swag_theme\',\'{to_path.lstrip("/")}\');'
            f'window.location.href=p.replace(\'{from_path}/\',\'{to_path}/\');'
            f'}})()">⬡</button>'
            f'</div>'
        )

    # ------------------------------------------------------------------ #
    # Traitement des pages markdown
    # ------------------------------------------------------------------ #

    def process_file(self, input_file):
        """
        Traite un fichier markdown et génère le HTML correspondant.

        Returns:
            bool: True si le fichier a été traité (ou était à jour), False en cas d'erreur.
        """
        input_path = Path(input_file)
        output_path = Path(
            str(input_path)
            .replace(str(self.content_dir), str(self.output_dir))
            .replace('.md', '.html')
        )

        # Build incrémental : skip si la destination est plus récente que la source
        if output_path.exists():
            if input_path.stat().st_mtime <= output_path.stat().st_mtime:
                print(f'✓ À jour  : {input_path.relative_to(self.content_dir)}')
                return True

        try:
            raw_content = input_path.read_text(encoding='utf-8')
        except Exception as e:
            print(f'✗ Erreur lecture {input_path}: {e}')
            return False

        metadata, markdown_content = self._extract_frontmatter(raw_content)

        # Template
        template_name = metadata.get('template') or 'default.html'

        # Parsing markdown
        parsed = self.parser.parse_content(markdown_content)
        if not parsed:
            print(f'✗ Erreur parsing markdown : {input_path}')
            return False

        # CSS de coloration syntaxique (seulement si du code est présent)
        highlight_tag = ''
        if '<pre>' in parsed['html'] or '<code' in parsed['html']:
            hl_css = metadata.get('highlightcss') or self.site_metadata['default_highlightcss']
            highlight_tag = f'<link rel="stylesheet" href="/assets/css/{hl_css}">'

        # JS de la page
        js_path = ''
        js_file = metadata.get('js', '').strip()
        if js_file:
            js_path = f'{self.base_path}/assets/js/{js_file}'

        # Assemblage des variables : site + page (la page écrase le site en cas de conflit)
        variables = {
            **self.site_metadata,
            **metadata,
            'css':          f'{self.base_path}/assets/css/style.css',
            'js':           js_path,
            'highlightcss': highlight_tag,
            'content':      parsed['html'],
            'contenu':      parsed['html'],   # alias pour les templates existants
            'toc':          parsed['toc'],
        }

        html_output = self.template_engine.render_template(template_name, variables)
        if html_output is None:
            print(f'✗ Erreur rendu template pour {input_path}')
            return False

        if self.alt_base_path:
            html_output = html_output.replace('</body>', self._render_switcher() + '\n</body>', 1)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html_output, encoding='utf-8')
        print(f'✓ Généré  : {input_path.relative_to(self.content_dir)} → {output_path.relative_to(self.output_dir)}')
        return True

    # ------------------------------------------------------------------ #
    # Build principal
    # ------------------------------------------------------------------ #

    def build(self):
        """Génère l'intégralité du site."""
        if not self.content_dir.exists():
            print(f'✗ Dossier content introuvable : {self.content_dir}')
            return 0

        print(f'=== Génération du site SWAG ===')
        print(f'Source  : {self.content_dir}')
        print(f'Thème   : {self.theme_dir.name}')
        print(f'Sortie  : {self.output_dir}')

        self._copy_static_assets()
        self._generate_json_indexes()

        print('\n=== Traitement des pages markdown ===')
        success_count = 0
        for md_file in sorted(self.content_dir.glob('**/*.md')):
            if self.process_file(md_file):
                success_count += 1

        print(f'\n=== Terminé : {success_count} fichiers traités ===')
        return success_count


if __name__ == '__main__':
    pass
