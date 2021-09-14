from string import Template
import bibhtml

teal_style = {"titlestyle":"w3-xxxlarge w3-text-teal w3-allerta w3-center",
              "subtitlestyle":"w3-text-gray w3-monospace w3-center",
              "navbarstyle":"w3-teal w3-monospace w3-center w3-wide",
              "footerstyle":"w3-teal w3-center w3-margin-top",
              "css":"/css/myss"
}

page_template = {"page": """<!DOCTYPE html>
<html lang="fr">
<meta charset="UTF-8">
<title>Nicolas Méloni homepage</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="/css/w3.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css?family=Allerta+Stencil">
<link rel="stylesheet" href="https://fonts.googleapis.com/icon?family=Material+Icons">
$mycss

<body>

$header

$navbar

$body

$footer

</body>
</html> 
""",
                 "header": """<header class="w3-container">
<p class="$titlestyle" id="title" ">$title</p>
<p class="$subtitlestyle" id="subtitle">$subtitle<p>
</header>
""",
                 "navbar": """<div class="$navbarstyle">
$navbaritems
</div>
""",
                 "navbaritem": """<a href=$href class="w3-bar-item  w3-button"><b>$item</b></a>""",

                 "footer": """ <footer class="w3-container $footerstyle">
    <p>Powered by <a><b>SWAG</b></a> and <a href="https://www.w3schools.com/w3css/default.asp" target="_blank">w3.css</a></p>
  </footer>"""
                 }

class Site():
    def __init__(self,style,template):
        """Load up the style and templates for the website that should be
        commun to all pages

        """
        self.header = {"tab": "", "title": "", "titlestyle": style["titlestyle"],
                       "subtitle": "", "subtitlestyle" : style["subtitlestyle"]}
        self.navbar = {"navbaritems": "", "navbarstyle":style["navbarstyle"]}
        self.footer = {"footerstyle":style["footerstyle"]}
        self.css = style["css"]
        self.templates = {"page" : Template(template["page"]),
                          "header":Template(template["header"]),
                          "navbar":Template(template["navbar"]),
                          "navbaritem":Template(template["navbaritem"]),
                          "footer":Template(template["footer"])
        }
        
    def configure(self, config):
        """Create a general template with a header, navbar and footer
        <config> must be a dictionnay with the following fields:
        - 'tab': string
        - 'title' : string
        - 'subtitle': string
        - 'navbar': list of {'href': string , 'name': string}
        - 'footer': string
        """
        
