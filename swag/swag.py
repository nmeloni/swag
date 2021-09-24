#! /usr/bin/python
# coding=utf8

###############################################
#  SWAG: Static Website for Academics Generator
#
#  Author: Nicolas Méloni
#  Uptade: 21-09-2021
#
###############################################


import getopt, sys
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

def usage():
    print("""

    """)
    
def main():
    try:
        opts, args = getopt.getopt(sys.argv[1:], "ho:v", ["help", "output="])
    except getopt.GetoptError as err:
        # print help information and exit:
        print(err)  # will print something like "option -a not recognized"
        usage()
        sys.exit(2)
    output = None
    verbose = False
    for o, a in opts:
        if o == "-v":
            verbose = True
        elif o in ("-h", "--help"):
            usage()
            sys.exit()
        elif o in ("-o", "--output"):
            output = a
        else:
            assert False, "unhandled option"
    # ...

if __name__ == "__main__":
    main()
        

    
