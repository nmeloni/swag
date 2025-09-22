#!/usr/bin/env python3
"""
Script principal du programme SW@G
"""

from src import static_site_generator
from pathlib import Path
from datetime import datetime
import getopt, sys, os, configparser


def usage():
    print("""usage: swag [option] ... [-h | -i | -b | -q ] ...
-h|--help       : print help
-i|--init       : create `config.ini` file
-b|--build      : build website in `output` directory
-q|--quick-start: create a basic website structure in `content` directory""")


def init():
    currentdir = Path('.')
    if Path('config.ini') not in currentdir.iterdir():
        with open('config.ini','w') as f:
            f.write("""[GENERAL]
tab: homepage
titre: homepage title
soustitre: homemage subtitle            
auteur: mon nom
default_template: default.html
default_css: default.css
default_highlightcss: vs.css
[LOGOS]
univ: mon université
univimg: 
univhref: 
lab: mon labo
labimg: 
labhref: 
[CONTACT]
mail: my.email@address.foo
phone: 12 34 56 78
address: my address
office: office number
[PATHS]
local_assets: {}
content: content
output: output
template: templates
assets: assets            
data: data
utils_js:
""".format(Path(__file__).parent.absolute() /'assets' ) )


def serve_site(port=8000):
    """Lance un serveur de développement"""
    import http.server
    import socketserver
    import webbrowser
    
    output_dir = Path("output")
    
    if not output_dir.exists():
        print("❌ Aucun site généré trouvé. Lancez d'abord 'swag generate'")
        sys.exit(1)
    
    os.chdir(output_dir)
    
    try:
        with socketserver.TCPServer(("", port), http.server.SimpleHTTPRequestHandler) as httpd:
            url = f"http://localhost:{port}"
            print(f"🌐 Serveur démarré sur {url}")
            print("📂 Serving depuis output/")
            print("   Ctrl+C pour arrêter")
            
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\n👋 Serveur arrêté")
    except OSError as e:
        print(f"❌ Erreur serveur : {e}")
        sys.exit(1)


            
def build():
    configini = configparser.ConfigParser()
    if Path('config.ini') not in Path('.').iterdir():
        print("[build err] 'config.ini' could not be found\nrun\tswag --init")
        sys.exit(2)
        
    try:
        configini.read("config.ini")
    except configparser.Error as err:
        print(err)
        sys.exit(2)

    swag = static_site_generator.StaticSiteGenerator(configini)
    swag.build()
    
def main():
    try:
        opts, args = getopt.getopt(sys.argv[1:], "hibqp:s", ["help", "init","build","quick-start","PORT", "serve"])
    except getopt.GetoptError as err:
        # print help information and exit:
        print(err)  # will print something like "option -a not recognized"
        usage()
        sys.exit(2)
    port = 8000
    
    for o, a in opts:
        if o in ("-i", "--init"):
            init()
        elif o in ("-h", "--help"):
            usage()
            sys.exit()
        elif o in ("-b", "--build"):
            build()
        #elif o in ("-q", "--quick-start"):
        #    quickstart()
        elif o in ("-s", "--serve"):
            print(opts)
            for opt, arg in opts:
                if opt in ("-p","--PORT"):
                    port = int(arg)
            serve_site(port)
        else:
            print( o, ": unhandled option" )
            sys.exit(1)

if __name__ == '__main__':
    main()
    
