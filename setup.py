#!/usr/bin/env python3
"""
Setup simple pour SWAG - Vérifications et création du lien symbolique
"""

import sys
import os
import subprocess
from pathlib import Path

def check_python_version():
    """Vérifier la version Python"""
    required = (3, 8)
    current = sys.version_info[:2]
    
    if current >= required:
        print(f"✓ Python {current[0]}.{current[1]} OK")
        return True
    else:
        print(f"❌ Python {current[0]}.{current[1]} insuffisant (requis: {required[0]}.{required[1]}+)")
        return False

def check_package(package_name, min_version=None):
    """Vérifier qu'un package est installé avec la bonne version"""
    try:
        import importlib
        module = importlib.import_module(package_name)
        
        if hasattr(module, '__version__'):
            version = module.__version__
            print(f"✓ {package_name} {version} installé")
            
            if min_version and version < min_version:
                print(f"⚠️  Version {min_version}+ recommandée")
            
        else:
            print(f"✓ {package_name} installé (version non détectable)")
        
        return True
        
    except ImportError:
        print(f"❌ {package_name} non installé")
        return False

def install_missing_packages():
    """Installer les packages manquants"""
    packages_to_install = []
    
    if not check_package('markdown'):
        packages_to_install.append('markdown')
    
    if not check_package('pygments'):
        packages_to_install.append('pygments')
    
    if packages_to_install:
        print(f"\n📦 Installation des packages manquants: {', '.join(packages_to_install)}")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + packages_to_install)
            print("✓ Installation terminée")
            return True
        except subprocess.CalledProcessError:
            print("❌ Échec de l'installation automatique")
            print(f"Installez manuellement: pip install {' '.join(packages_to_install)}")
            return False
    return True

def create_symlink():
    """Créer un lien symbolique vers swag.py"""
    
    # Chemin actuel du script swag.py
    current_dir = Path(__file__).parent.absolute()
    swag_script = current_dir / 'swag/swag.py'
    
    if not swag_script.exists():
        print("❌ swag.py non trouvé dans le dossier courant")
        return False
    
    # Rendre le script exécutable
    os.chmod(swag_script, 0o755)
    
    # Vérifier les dossiers bin usuels
    bin_dirs = [
        Path.home() / '.local' / 'bin',  # ~/.local/bin (recommandé)
        Path('/usr/local/bin'),          # /usr/local/bin (système)
    ]
    
    # Choisir le premier dossier accessible
    target_dir = None
    for bin_dir in bin_dirs:
        if bin_dir.exists() and os.access(bin_dir, os.W_OK):
            target_dir = bin_dir
            break
        elif bin_dir == bin_dirs[0]:  # Créer ~/.local/bin si nécessaire
            try:
                bin_dir.mkdir(parents=True, exist_ok=True)
                target_dir = bin_dir
                break
            except PermissionError:
                continue
    
    if not target_dir:
        print("❌ Aucun dossier bin accessible trouvé")
        print("Essayez avec sudo ou ajoutez ~/.local/bin à votre PATH")
        return False
    
    # Créer le lien symbolique
    swag_link = target_dir / 'swag'
    
    try:
        # Supprimer l'ancien lien s'il existe
        if swag_link.exists() or swag_link.is_symlink():
            swag_link.unlink()
        
        # Créer le nouveau lien
        swag_link.symlink_to(swag_script)
        print(f"✓ Lien créé : {swag_link} → {swag_script}")
        
        # Vérifier que le dossier est dans le PATH
        path_dirs = os.environ.get('PATH', '').split(':')
        if str(target_dir) not in path_dirs:
            print(f"⚠️  Ajoutez {target_dir} à votre PATH:")
            print(f"   echo 'export PATH=\"{target_dir}:$PATH\"' >> ~/.bashrc")
            print(f"   source ~/.bashrc")
        
        return True
        
    except PermissionError:
        print(f"❌ Permission refusée pour créer le lien dans {target_dir}")
        print("Relancez avec sudo ou utilisez ~/.local/bin")
        return False
    except Exception as e:
        print(f"❌ Erreur lors de la création du lien : {e}")
        return False

def main():
    """Installation principale"""
    print("🚀 Installation de SWAG")
    print("=" * 40)
    
    # Vérifications
    print("\n1. Vérification des prérequis...")
    
    if not check_python_version():
        sys.exit(1)
    
    print("\n2. Vérification des packages...")
    
    check_package('markdown')
    check_package('pygments')
    
    # Installation automatique des packages manquants
    if not install_missing_packages():
        print("\n⚠️  Installez manuellement les packages manquants et relancez setup.py")
    
    print("\n3. Création du lien symbolique...")
    
    if create_symlink():
        print("\n" + "=" * 40)
        print("✅ Installation réussie !")
        print("\nUtilisation :")
        print("   swag --help")
        print("   swag generate")
        print("\nPour désinstaller :")
        print("   rm ~/.local/bin/swag")
    else:
        print("\n❌ Échec de l'installation")
        sys.exit(1)

if __name__ == "__main__":
    main()
