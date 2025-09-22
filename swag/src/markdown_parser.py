#!/usr/bin/env python3
"""
Parser Markdown basique utilisant la bibliothèque markdown de Python
Phase 1 - Item 1 du générateur de site statique
"""

import markdown
import os
from pathlib import Path

class MarkdownParser:
    """Convertisseur Markdown vers HTML"""
    
    def __init__(self):
        # Configuration du convertisseur markdown
        self.md = markdown.Markdown(
            extensions=[
                'extra',      # Support tables, footnotes, etc.
                'codehilite', # Coloration syntaxique
                'toc'         # Table des matières
            ],
            extension_configs={
                'codehilite': {
                    'use_pygments': True,
                    'css_class': 'codehilite',
                    'linenums': False,
                    'guess_lang': True  # Détection automatique du langage
                }
            }
        )
    
    def parse_file(self, file_path):
        """
        Convertit un fichier markdown en HTML
        
        Args:
            file_path (str): Chemin vers le fichier markdown
            
        Returns:
            dict: Dictionnaire contenant le HTML et les métadonnées
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return self.parse_content(content)
            
        except FileNotFoundError:
            print(f"Erreur : Fichier '{file_path}' non trouvé")
            return None
        except Exception as e:
            print(f"Erreur lors de la lecture de '{file_path}' : {e}")
            return None
    
    def parse_content(self, markdown_content):
        """
        Convertit le contenu markdown en HTML
        
        Args:
            markdown_content (str): Contenu markdown brut
            
        Returns:
            dict: Dictionnaire avec le HTML généré
        """
        # Reset du parser pour éviter les conflits entre fichiers
        self.md.reset()
        
        # Conversion markdown → HTML
        html_content = self.md.convert(markdown_content)
        
        return {
            'html': html_content,
            'toc': getattr(self.md, 'toc', ''),  # Table des matières si disponible
            'toc_tokens': getattr(self.md, 'toc_tokens', [])
        }
    
    def batch_parse(self, directory_path):
        """
        Traite tous les fichiers .md dans un répertoire
        
        Args:
            directory_path (str): Chemin vers le répertoire
            
        Returns:
            dict: Dictionnaire {nom_fichier: contenu_html}
        """
        results = {}
        directory = Path(directory_path)
        
        if not directory.exists():
            print(f"Erreur : Répertoire '{directory_path}' non trouvé")
            return results
        
        # Rechercher tous les fichiers .md
        md_files = directory.glob('**/*.md')
        
        for md_file in md_files:
            print(f"Traitement de : {md_file}")
            result = self.parse_file(md_file)
            
            if result:
                # Utiliser le nom relatif comme clé
                relative_path = md_file.relative_to(directory)
                results[str(relative_path)] = result
        
        return results


if __name__ == "__main__":
    pass
