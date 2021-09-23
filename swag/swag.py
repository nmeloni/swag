#! /usr/bin/python
# coding=utf8

###############################################
#  SWAG: Static Website for Academics Generator
#
#  Author: Nicolas Méloni
#  Uptade: 21-09-2021
#
###############################################

from webgen import website

myconfig = {"tab":"Nicolas Méloni homepage",
            "title": "Nicolas Méloni",
            "subtitle": "Maître de conférences en informatique, Université de Toulon",
            "contact": {"mail":"nicolas.meloni@uinv-tln.fr",
                        "phone":"+33(0)4 94 14 66 61",
                        "address":"Université de Toulon, Avenue de l'Université, BP20132 83957 LA GARDE CEDEX - FRANCE",
                        "office": "Bâtiment M - bureau 145"
                        },
            "bibtex": "content/static/publi/nmeloni.bib",
            "hal":True,
            "content": "content",
            "output": "output",
            "static": "content/static",
            "index":"index.md",
            "theme": "theme/teal",
}


        
if __name__ == "__main__":
    www = website.WebSite()
    www.build()
