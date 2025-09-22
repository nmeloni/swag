#!/usr/bin/env python3
"""
Générateur de site statique - Phase 1 Item 3
Combine parser Markdown + système de templates
"""

import markdown
import re
import os
import shutil
from pathlib import Path
from datetime import datetime
from .markdown_parser import MarkdownParser
from .template_engine import TemplateEngine


class StaticSiteGenerator:
    """Générateur de site statique principal"""
    
    def __init__(self, configini):
        """
        Initialise le générateur
        
        Args:
            Structure de donnée issue d'un fichier de config.ini
        """
        self.content_dir = Path(configini["PATHS"]["content"] )
        self.local_assets_dir = Path(configini["PATHS"]["local_assets"] )
        self.assets_dir = Path(configini["PATHS"]["assets"] )
        self.output_dir = Path(configini["PATHS"]["output"] )
        
        self.template_dir = self.local_assets_dir / configini["PATHS"]["template"]
        self.static_data_dir = self.content_dir / configini["PATHS"]["data"]
        
        self.output_assets_dir = self.output_dir / configini["PATHS"]["assets"]
        self.output_data_dir = self.output_dir / configini["PATHS"]["data"]

        self.css_files = set()
        jsfiles = configini["PATHS"]['utils_js'].split(' ')
        self.js_files = set(jsfiles)
        
        # Initialiser les composants
        self.parser = MarkdownParser()
        self.template_engine = TemplateEngine(self.template_dir)
        
        # Métadonnées par défaut
        self.default_metadata = {
            'favicon': configini['GENERAL']['favicon'],
            'tab': configini['GENERAL']['tab'],
            'titre': configini['GENERAL']['titre'],
            'soustitre': configini['GENERAL']['soustitre'],
            'default_template': configini['GENERAL']['default_template'],
            'default_css': configini['GENERAL']['default_css'],
            'default_highlightcss': configini['GENERAL']['default_highlightcss'],
            'date_generation': datetime.now().strftime('%d/%m/%Y à %H:%M'),
            'univ': configini['LOGOS']['univ'],
            'univimg': configini['LOGOS']['univimg'],
            'univhref': configini['LOGOS']['univhref'],
            'lab' :configini['LOGOS']['lab'],
            'labimg': configini['LOGOS']['labimg'],
            'labhref': configini['LOGOS']['labhref'],
            'email': configini['CONTACT']['email'],
            'telephone' :configini['CONTACT']['telephone'],
            'adresse': configini['CONTACT']['adresse'],
            'bureau': configini['CONTACT']['bureau']
        }
        
        #on ajoute les css et js par default aux fichiers à copier
        self.css_files.add(self.default_metadata['default_css'])

        #on génère le menu à par des sous répertoires
        self.default_metadata['menu'] = self.generate_menu()
        self.default_metadata['footer'] = self.generate_footer()
            
    def generate_menu(self, capitalize = True):
        """
        Génère le html pour le menu principal du site à partir des
        dossiers contenant un fichier index.md

        Args:
           capitalize: True-> Affiche le titre de la page référencé en majuscule
                       False->Affiche exactement le nom du répertoire référencé
        
        Returns:
           str: le html du menu
        """
        html = '<ul><li><a href="/index.html">Home</a></li>'
        subdirs = [p for p in self.content_dir.iterdir() if p.is_dir()]
        
        for d in subdirs[::-1]:
            if list(d.glob('index.md')):
                html+= '<li><a href="/{nom}/index.html">{titre}</a></li>'.format(nom=d.name, titre=d.name.capitalize() if capitalize else d.name)
        html+='</ul>'
        return html

    def generate_footer(self):
        """
        Génère le html du footer des pages web
        """
        html = f"""<p>Powered by <a href="https://plmlab.math.cnrs.fr/melon359/swag"><b>SWAG</b></a></p>
<p>MaJ {self.default_metadata['date_generation']}</p>
        """
        return html
        
    def extract_metadata(self, content):
        """
        Extrait les métadonnées du contenu markdown (front matter simple)
        
        Args:
            content (str): Contenu du fichier markdown
            
        Returns:
            tuple: (metadata_dict, remaining_content)
        """
        metadata = {}
        
        # Chercher un front matter simple (pas YAML complet)
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                front_matter = parts[1].strip()
                remaining_content = parts[2].strip()
                
                # Parser les lignes clé: valeur
                for line in front_matter.split('\n'):
                    line = line.strip()
                    if ':' in line:
                        key, value = line.split(':', 1)
                        metadata[key.strip()] = value.strip()
                        
                return metadata, remaining_content
            
        # Pas de front matter trouvé
        return metadata, content
    
    def process_file(self, input_file, output_file=None, template_name=None):
        """
        Traite un fichier markdown et génère le HTML
        
        Args:
            input_file (str|Path): Fichier markdown source
            output_file (str|Path): Fichier HTML de sortie (optionnel)
            template_name (str): Template à utiliser (optionnel)
            
        Returns:
            bool: True si succès, False sinon
        """
        input_path = Path(input_file)

        #On teste si les fichiers sources sont plus récents que les fichier destination
        src, dest = input_file, str(input_path).replace(str(self.content_dir),str(self.output_dir)).replace(".md",".html")
        source = Path(src)
        destination = Path(dest)
    
          
        # Si destination existe on compare les dates de mise à jour
        if destination.exists():
            # Comparer les dates de modification
            source_mtime = source.stat().st_mtime
            dest_mtime = destination.stat().st_mtime
            if source_mtime <= dest_mtime:
                print(f"✓ À jour  : {src} → {dest}")
                return
            
        # Lire le fichier source
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                raw_content = f.read()
        except Exception as e:
            print(f"Erreur lecture '{input_path}' : {e}")
            return False
        
        # Extraire métadonnées et contenu
        metadata, markdown_content = self.extract_metadata(raw_content)

        
        # Si aucun template on utilise le template par default
        if ('template' not  in metadata) or (not metadata['template']):
            metadata['template'] = self.default_metadata['default_template']
        
        # Si aucun style css on utilise le style par défault
        if ('css' not  in metadata) or (not metadata['css']):
            metadata['css'] = self.default_metadata['default_css']
        elif metadata['css']:
            self.css_files.add(metadata['css'])
        metadata['css'] = Path('/') / self.assets_dir / 'css' / metadata['css']

        if 'js' in metadata and metadata['js']:
            self.js_files.add(metadata['js'])
            metadata['js'] = Path('/') / self.assets_dir / 'js' / metadata['js']
            
        # Fusionner avec métadonnées par défaut
        variables = {**self.default_metadata, **metadata}
        
        # Utiliser le template spécifié ou celui des métadonnées
        if template_name:
            variables['template'] = template_name
           
        # Parser le markdown
        parsed = self.parser.parse_content(markdown_content)
        if not parsed:
            print(f"Erreur parsing markdown pour '{input_path}'")
            return False
        
        # Ajouter le contenu HTML aux variables
        variables['contenu'] = parsed['html']
        variables['toc'] = parsed['toc']


        # Gestion des css pour l'affichage du code
        if '<pre>' in parsed['html'] or '<code' in parsed['html']:
            if ('highlightcss' not  in metadata) or (not metadata['highlightcss']):
                metadata['highlightcss'] = self.default_metadata['default_highlightcss']
            self.css_files.add(metadata['highlightcss'])
            hl_path = Path('/') / self.assets_dir / 'css' / metadata['highlightcss']
            variables['highlightcss']=f'<link rel="stylesheet" href="{hl_path}">\n'
        else:
            variables['highlightcss']=''
        
        # Générer le titre par défaut si manquant
        if 'titre' not in variables:
            variables['titre'] = input_path.stem.replace('_', ' ').replace('-', ' ').title()

        # Rendre le template
        html_output = self.template_engine.render_template(variables['template'], variables)
        
        if html_output is None:
            print(f"Erreur rendu template pour '{input_path}'")
            return False
        
        # Déterminer le fichier de sortie
        
        if output_file is None:
            output_path = str(input_path).replace(str(self.content_dir),str(self.output_dir)).replace(".md",".html")
            output_file = Path(output_path)
        else:
            output_file = Path(output_file)

        # Créer le dossier de sortie si nécessaire
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Écrire le fichier HTML
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_output)
            
            print(f"✓ Généré : {input_path} → {output_file}")
            return True
            
        except Exception as e:
            print(f"Erreur écriture '{output_file}' : {e}")
            return False

    def find_css_file(self, base_path, css_file):
        """
        Cherche le fichier 'css' dans le répertoire 'path' puis
        dans tous les sous répertoires.

        Args:
            base_path: répertoire pathlib
            css_file :  str
        Returns:
            path: chemin vers le fichier, None sinon
        """
        
        direct_file = base_path / css_file
        if direct_file.is_file():
            return direct_file

        # Recherche récursive dans les sous-dossiers
        for path in base_path.rglob(css_file):
            if path.is_file():
                return path

        return None


    def copy_if_newer(self,source, destination):
        """
        Copie un fichier seulement s'il est plus récent que la destination
        
        Returns:
            bool: True si copie effectuée, False sinon
        """
        source = Path(source)
        destination = Path(destination)
    
        # Si source n'existe pas
        if not source.exists():
            return False
    
        # Si destination n'existe pas, toujours copier
        if not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)  # copy2 préserve les métadonnées
            return True
    
        # Comparer les dates de modification
        source_mtime = source.stat().st_mtime
        dest_mtime = destination.stat().st_mtime
    
        if source_mtime > dest_mtime:
            shutil.copy2(source, destination)
            return True
        
        return False
    
    def copy_static_data(self):
        """
        Copie l'ensemble des fichiers statiques dans les
        répertoires appropriés (css, json, js et tout le répertoire
        des données du sites)
        
        Returns:
            int: Nombre de fichiers traités avec succès

        """

        self.output_assets_dir.mkdir(parents=True, exist_ok=True)
        
        print(' = Copie des données du site = ')
        if 'favicon' in self.default_metadata:
            try:
                copie = self.copy_if_newer(self.default_metadata['favicon'], self.output_dir )
            except FileNotFoundError:
                print(f"X fichier {self.default_metadata['favicon']} introuvable")
            else:
                if copie:
                    print(f"✓ Copié  : {self.default_metadata['favicon']}")
                else:
                    print(f"✓ À jour  : {self.default_metadata['favicon']}")
        
        # copie des css
        css_path = Path(self.output_assets_dir /'css')
        css_path.mkdir(parents=True, exist_ok=True)
        for css in self.css_files:
            if not (css_file_path := self.find_css_file(self.local_assets_dir /'css', css)):
                continue            
            try:
                dest = self.output_assets_dir/'css'/css
                copie = self.copy_if_newer(css_file_path,  dest)
            except FileNotFoundError:
                print(f"X fichier {css} introuvable")
            else:
                if copie:
                    print(f"✓ Copié  : {dest}")
                else:
                    print(f"✓ À jour  : {dest}")
            
        # copie du js par défaut
        js_path = Path(self.output_assets_dir /'js')
        js_path.mkdir(parents=True, exist_ok=True)
        
        for js in self.js_files:
            try:
                dest = self.output_assets_dir /'js'/js
                copie = self.copy_if_newer(self.local_assets_dir / 'js'/js, self.output_assets_dir /'js'/js)
            except FileNotFoundError:
                print(f"\u2717 fichier <{js}> introuvable")
            else:
                if copie:
                    print(f"✓ Copié  : {dest}")
                else:
                    print(f"✓ À jour  : {dest}")

            
        # copie des données statiques du site web
        
        if self.static_data_dir.exists():
            for f in self.static_data_dir.glob('**/*'):
                if f.is_file():
                    if f.name[-1] == '~':
                        continue
                    file_path = Path(str(f.parent).replace(str(self.static_data_dir),
                                                      str(self.output_data_dir)))
                    file_path.mkdir(parents=True, exist_ok=True)
                    copie = self.copy_if_newer(f, file_path / f.name)
                    if copie:
                        print(f"✓ Copié  : {file_path / f.name}")
                    else:
                        print(f"✓ À jour  : {file_path / f.name}")
                    
    def build(self):
        """
        Génère l'intégralité du site
        
        Returns:
            int: Nombre de fichiers traités avec succès
        """
        if not self.content_dir.exists():
            print(f"Erreur : Dossier content '{self.content_dir}' inexistant")
            return 0
        
        print(f"=== Génération du site statique ===")
        print(f"Source : {self.content_dir}")
        print(f"Templates : {self.template_dir}")
        print(f"Sortie : {self.output_dir}")
        
        success_count = 0

        print()
        print(' = Traitement des fichiers markdown = ')
        # Traiter tous les fichiers .md
        for md_file in self.content_dir.glob('**/*.md'):
            if self.process_file(md_file):
                success_count += 1
                
        self.copy_static_data()
        
        print(f"\n=== Génération terminée ===")
        print(f"Fichiers mis à jour : {success_count}")
        
        return success_count


    
if __name__ == '__main__':
    pass
