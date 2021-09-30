import os

from webgen import constants
from bibparser import bibparser


publication_type = {"article":"journal",
                    "book": "publisher",
                    "inproceedings":"booktitle",
                    "inbook": "chapter",
                    "conference":"booktitle",
                    "phdthesis":"school",
                    "techreport":"institution"
}

class BibEntry:
    def __init__(self,site,data):
        self.site = site
        self.data = dict(data)
        self.key = dict()
        self.key['year'] = int(data['year'])
        self.key['type'] = data['type']
        self.template = None

        self.bibentrytemplate=self.site.template[os.path.join(constants.DEFAULT,constants.BIBENTRY)]
        self.bibicontemplate=self.site.template[os.path.join(constants.DEFAULT,constants.BIBICON)]
        self.bibcelltemplate=self.site.template[os.path.join(constants.DEFAULT,constants.BIBCELL)]

        for temp in self.site.template:
            if (self.site.theme in temp) and (constants.BIBENTRY in temp):
                self.bibentrytemplate = self.site.template[temp]
            elif (self.site.theme in temp) and (constants.BIBICON in temp):
                self.bibicontemplate = self.site.template[temp]
            elif (self.site.theme in temp) and (constants.BIBCELL in temp):
                self.bibcelltemplate = self.site.template[temp]
                
    def build(self):
        self.html = ''
        if self.data["type"] in publication_type:
            publication = self.data[publication_type[self.data["type"]]]
        else:
            publication = ""
        publication += ", {}".format(self.data["year"])
        entry = self.bibentrytemplate.substitute(publitype=self.data['type'],
                                                 author=self.data["author"],
                                                 title=self.data["title"],
                                                 publi=publication)
        type_to_icon = self.site.style['type_to_icon']
        icons = ""
        if 'url' in self.data:
            icons += self.bibicontemplate.substitute(href=self.data['url'],
                                                     icon=type_to_icon['url'],
                                                     icontype='url')
        if 'pdf' in self.data:
            icons += self.bibicontemplate.substitute(href=self.data['pdf'],
                                                     icon=type_to_icon['pdf'],
                                                     icontype='pdf')
        if 'doi' in self.data:
            icons += self.bibicontemplate.substitute(href=bibparser.doi_prefix+self.data['doi'],
                                                     icon=type_to_icon['doi'],
                                                     icontype='doi')
        if self.site.hal==True and ('url' in self.data):
            icons += self.bibicontemplate.substitute(href=self.data['url']+'/bibtex',
                                                     icon=type_to_icon['bib'],
                                                     icontype='bib')                   
        self.html = self.bibcelltemplate.substitute(publitype=self.data['type'],fielddata=entry, icons=icons)
