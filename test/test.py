from webgen import website

test_config = {
    "tab":"homepage",
    "title": "Nicolas Méloni",
    "subtitle": "Maître de conférences en informatique, Université de Toulon",
    "contact":{"mail":"nicolas.meloni@univ-tln.fr",
               "phone":"+33(0)4 94 14 66 61",
               "address":"Avenue de l'Université, BP20132 83957 LA GARDE CEDEX - FRANCE",
               "office": "Batiment M - 145"
    },
    "bibtex":"/home/meloni/Dropbox/www/content/static/publi/nmeloni.bib",
    "hal": True,
    "content": "content",
    "output": "output",
    "static": "/home/meloni/Web/content/static/",
    "theme": "default",
    }

if __name__ == '__main__':
    mysite = website.WebSite(test_config)
    mysite.build()
    print("ok")
