from py import bibparser

class BibEntry:
    def __init__(self,site,data):
        self.site = site
        self.data = dict(data)
        self.html = ''
        self.key = dict()
        self.key['year'] = int(data['year'])
        self.key['type'] = data['type']
        
    def build(self):
        if self.data["type"] in bibparser.publication_type:
            publication = self.data[bibparser.publication_type[self.data["type"]]]
        else:
            publication = ""
        publication += ", {}".format(self.data["year"])
        entry = self.site.template['bibentry'].substitute(author=self.data["author"],
                                                         title=self.data["title"],
                                                         publi=publication)
        type_to_icon = self.site.style['type_to_icon']
        icons = ""
        if 'url' in self.data:
            icons += self.site.template['bibicon'].substitute(href=self.data['url'],icon=type_to_icon['url'])
        if 'pdf' in self.data:
            icons += self.site.template['bibicon'].substitute(href=self.data['pdf'],icon=type_to_icon['pdf'])
        if 'doi' in self.data:
            icons += self.site.template['bibicon'].substitute(href=bibparser.doi_prefix+self.data['doi'],icon=type_to_icon['doi'])
        if self.site.hal==True and ('url' in self.data):
            icons += self.site.template['bibicon'].substitute(href=self.data['url']+'/bibtex',icon=type_to_icon['bib'])                   
        self.html = self.site.template['bibcell'].substitute(fielddata=entry, icons=icons)
