#!/usr/bin/env python3
"""
Système de templates minimal pour le générateur de site statique
Phase 1 - Item 2
"""

import re
import os
from pathlib import Path
from datetime import datetime

class TemplateEngine:
    """Moteur de templates simple avec remplacement de variables"""
    
    def __init__(self, template_dir="templates"):
        """
        Initialise le moteur de templates
        
        Args:
            template_dir (str): Répertoire contenant les templates
        """
        self.template_dir = Path(template_dir)
        self.template_cache = {}
    
    def load_template(self, template_name):
        """
        Charge un template depuis le système de fichiers
        
        Args:
            template_name (str): Nom du fichier template (ex: "base.html")
            
        Returns:
            str: Contenu du template ou None si erreur
        """
        template_path = self.template_dir / template_name

        # Vérifier le cache
        if template_name in self.template_cache:
            return self.template_cache[template_name]
        
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Mettre en cache
            self.template_cache[template_name] = content
            return content
            
        except FileNotFoundError:
            print(f"Erreur : Template '{template_name}' non trouvé dans '{self.template_dir}'")
            return None
        except Exception as e:
            print(f"Erreur lors du chargement de '{template_name}' : {e}")
            return None
    
    def render(self, template_content, variables):
        """
        Remplace les variables dans un template
        
        Args:
            template_content (str): Contenu du template
            variables (dict): Variables à remplacer
            
        Returns:
            str: Template avec variables remplacées
        """
        if not template_content:
            return ""
        
        result = template_content
        
        # Remplacer les variables {{variable}}
        for key, value in variables.items():
            placeholder = f"{{{{{key}}}}}"
            result = result.replace(placeholder, str(value))
        
        # Optionnel : nettoyer les variables non remplacées
        result = self._clean_unused_variables(result)
        
        return result
    
    def render_template(self, template_name, variables):
        """
        Charge et rend un template avec des variables
        
        Args:
            template_name (str): Nom du template
            variables (dict): Variables à injecter
            
        Returns:
            str: HTML rendu ou None si erreur
        """
        template_content = self.load_template(template_name)
        
        if template_content is None:
            return None
        
        return self.render(template_content, variables)
    
    def _clean_unused_variables(self, content):
        """
        Nettoie les variables non utilisées (optionnel)
        
        Args:
            content (str): Contenu avec potentielles variables non remplacées
            
        Returns:
            str: Contenu nettoyé
        """
        # Remplacer les {{variable}} restantes par une chaîne vide
        return re.sub(r'\{\{[^}]+\}\}', '', content)
    
    def list_templates(self):
        """
        Liste tous les templates disponibles
        
        Returns:
            list: Liste des noms de templates
        """
        if not self.template_dir.exists():
            return []
        
        templates = []
        for file in self.template_dir.glob("*.html"):
            templates.append(file.name)
        
        return templates

def create_sample_templates():
    """Crée des templates d'exemple pour les tests"""
    
    templates_dir = Path("templates")
    templates_dir.mkdir(exist_ok=True)
    
    # Template de base
    base_template = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{titre}} - Mon Site</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            line-height: 1.6;
        }
        header {
            border-bottom: 2px solid #333;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }
        .meta {
            color: #666;
            font-size: 0.9em;
            margin-bottom: 20px;
        }
        footer {
            border-top: 1px solid #ccc;
            margin-top: 40px;
            padding-top: 20px;
            text-align: center;
            color: #666;
        }
        h1, h2, h3 { color: #333; }
        code {
            background: #f4f4f4;
            padding: 2px 4px;
            border-radius: 3px;
        }
        pre {
            background: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }
        blockquote {
            border-left: 4px solid #ddd;
            margin: 0;
            padding-left: 20px;
            color: #666;
        }
    </style>
</head>
<body>
    <header>
        <h1>{{titre}}</h1>
        {{#date}}<div class="meta">Publié le {{date}}</div>{{/date}}
    </header>
    
    <main>
        {{contenu}}
    </main>
    
    <footer>
        <p>Généré le {{date_generation}} - {{auteur}}</p>
    </footer>
</body>
</html>"""
    
    # Template article simple
    article_template = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>{{titre}}</title>
    <style>
        body { font-family: Georgia, serif; max-width: 700px; margin: 0 auto; padding: 20px; }
        .article-header { text-align: center; margin-bottom: 30px; }
        .article-meta { color: #888; font-size: 0.9em; }
    </style>
</head>
<body>
    <article>
        <div class="article-header">
            <h1>{{titre}}</h1>
            <div class="article-meta">{{date}} par {{auteur}}</div>
        </div>
        <div class="content">
            {{contenu}}
        </div>
    </article>
</body>
</html>"""
    
    # Écrire les templates
    with open(templates_dir / "base.html", 'w', encoding='utf-8') as f:
        f.write(base_template)
    
    with open(templates_dir / "article.html", 'w', encoding='utf-8') as f:
        f.write(article_template)
    
    print("Templates d'exemple créés dans le dossier 'templates/'")

def test_template_system():
    """Teste le système de templates"""
    
    # Créer les templates d'exemple
    create_sample_templates()
    
    # Initialiser le moteur
    engine = TemplateEngine()
    
    print("=== Test du système de templates ===\n")
    
    # Lister les templates disponibles
    templates = engine.list_templates()
    print(f"Templates disponibles : {templates}\n")
    
    # Variables de test
    variables = {
        'titre': 'Mon Premier Article',
        'contenu': '''<h2>Introduction</h2>
<p>Ceci est un <strong>article de test</strong> pour valider le système de templates.</p>
<h2>Contenu</h2>
<p>Le système de templates fonctionne en remplaçant les variables <code>{{variable}}</code> par les valeurs fournies.</p>
<blockquote>
<p>Ceci est une citation de test pour vérifier le style CSS.</p>
</blockquote>''',
        'date': '2 septembre 2025',
        'auteur': 'Développeur Python',
        'date_generation': datetime.now().strftime('%d/%m/%Y à %H:%M')
    }
    
    # Test 1: Template de base
    print("--- Test template 'base.html' ---")
    result_base = engine.render_template('base.html', variables)
    
    if result_base:
        # Sauvegarder le résultat
        with open('test_base.html', 'w', encoding='utf-8') as f:
            f.write(result_base)
        print("✓ Template 'base.html' rendu avec succès → test_base.html")
    else:
        print("✗ Erreur lors du rendu de 'base.html'")
    
    # Test 2: Template article
    print("\n--- Test template 'article.html' ---")
    result_article = engine.render_template('article.html', variables)
    
    if result_article:
        with open('test_article.html', 'w', encoding='utf-8') as f:
            f.write(result_article)
        print("✓ Template 'article.html' rendu avec succès → test_article.html")
    else:
        print("✗ Erreur lors du rendu de 'article.html'")
    
    # Test 3: Template inline
    print("\n--- Test template inline ---")
    inline_template = "<h1>{{titre}}</h1><p>{{description}}</p>"
    inline_vars = {'titre': 'Test Inline', 'description': 'Template défini directement dans le code'}
    
    result_inline = engine.render(inline_template, inline_vars)
    print(f"Résultat inline : {result_inline}")
    
    print("\n" + "="*50)
    print("Tests terminés ! Vérifiez les fichiers HTML générés.")

if __name__ == "__main__":
    test_template_system()
