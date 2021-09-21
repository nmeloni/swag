container_template = """<div class="w3-panel">
$html
</div>
"""

default_container_template = """<div class="w3-container">
$html
</div>
"""

default_page_template = """<!DOCTYPE html>
<html lang="fr">
<meta charset="UTF-8">
<title>$tab</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="/css/w3.css">
<link rel="stylesheet" href="/js/w3.js">
$link
$mycss
$myjs

<body>

$header

$navbar
<div class="w3-content w3-margin-top " style="max-width:1400px;">
$html
</div>

$footer

</body>
</html> 
"""

page_template = """<!DOCTYPE html>
<html lang="fr">
<meta charset="UTF-8">
<title>$tab</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="/css/w3.css">
<link rel="stylesheet" href="/js/w3.js">
$link
$mycss
$myjs

<body>

$header

$navbar
<div class="w3-content w3-margin-top " style="max-width:1400px;">
$html
</div>

$footer

</body>
</html> 
"""
header_template = """<header class="w3-container">
<p class="$titlestyle" id="title">$title</p>
<p class="$subtitlestyle" id="subtitle">$subtitle<p>
</header>
"""
navbar_template = """<div class="$navbarstyle">
$navbaritems
</div>
"""
navbaritem_template = """<a href=$href class="w3-bar-item  w3-button"><b>$name</b></a>"""

footer_template = """ <footer class="w3-container $footerstyle">
    <p>Powered by <a><b>SWAG</b></a> and <a href="https://www.w3schools.com/w3css/default.asp" target="_blank">w3.css</a></p>
  </footer>"""

contact_template = """
<div class=" w3-third w3-center">
$html
</div>
<div class="w3-container w3-rest">
<p><i class="material-icons w3-margin-right w3-large w3-text-teal">mail_outline</i>$mail</p>
<p><i class="material-icons w3-margin-right w3-large w3-text-teal">phone</i>$phone</p>
<p><i class="material-icons w3-margin-right w3-large w3-text-teal">place</i>$address</p>
<p><i class="material-icons w3-margin-right w3-large w3-text-teal">meeting_room</i>$office</p>
</div>
"""
publicationlist_template = """<div class="w3-container">
$html
</div>
"""

recentpublication_template = """<div class=" w3-third w3-center w3-margin-top">
$title
</div>
<div class="w3-rest">
$html
</div>
"""
cell_template = """<div class="w3-cell w3-cell-middle">
$html
</div>
"""
bibcell_template = """<div class="w3-container">
<div class="w3-left-align" >
$fielddata
</div>
<div class="w3-container w3-left-align">
$icons
</div>
</div>
<hr>
"""

bibentry_template = """<p class="bibitem" >
<span class="bibauth">$author</span> 
<span class="bibtitle">$title</span>
<span class="pub">$publi</span> 
</p>
"""
bibicon_template = """<a href=$href><i class="material-icons">$icon</i></a>
"""

type_to_icon = {"url": "archive",
                "pdf": "file_download",
                "doi": "menu_book",
                "bib": "format_quote"
}

thirdbox_template = """<div class="w3-third w3-center">
$html
</div>
"""

restbox_template = """<div class="w3-rest">
$html
</div>
"""


templates = {"default_container":default_container_template,
             "default_page":default_page_template,
             "page":page_template,
             "header":header_template,
             "navbar":navbar_template,
             "navbaritem":navbaritem_template,
             "footer":footer_template,
             "contact":contact_template,
             "cell":cell_template,
             "bibcell":bibcell_template,
             "container":container_template,
             "thirdbox":thirdbox_template,
             "restbox":restbox_template,
             "bibentry":bibentry_template,
             "bibicon":bibicon_template,
             "publicationlist":publicationlist_template,
             "recentpublication":recentpublication_template
}

style = {"titlestyle":"w3-xxxlarge w3-text-teal w3-allerta w3-center",
         "subtitlestyle":"w3-text-gray w3-monospace w3-center",
         "navbarstyle":"w3-teal w3-monospace w3-center w3-wide",
         "footerstyle":"w3-teal w3-center w3-margin-top",
         "css":"""<link rel="stylesheet" href="/css/teal.css">""",
         "js":"", 
         "link":"""<link rel="stylesheet" href="https://fonts.googleapis.com/css?family=Allerta+Stencil">
         <link rel="stylesheet" href="https://fonts.googleapis.com/icon?family=Material+Icons">""",
         "type_to_icon":type_to_icon
}
