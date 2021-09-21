class Element:
    def __init__(self,page,data):
        self.page = page
        self.path = data['path']
        self.md_html = data['html']
        self.main = True if 'main' in data else False
        self.id = data['id'][0]
        self.template = data['template'][0]
        self.weight = int(data['weight'][0]) if 'weight' in data else 0
        self.root = data['root'] if 'root' in data else ""

    def build(self):        
        self.html = self.page.site.template[self.template].substitute(html=self.md_html)

class Contact(Element):
    def __init__(self,page,data):
        Element.__init__(self,page,data)
        
    def build(self):
        contact = self.page.site.contact
        self.html = self.page.site.template[self.template].substitute(html=self.md_html,
                                                                      mail=contact['mail'],
                                                                      phone=contact['phone'],
                                                                      address=contact['address'],
                                                                      office=contact['office'])
        
class Publication(Element):
    def __init__(self,page,data):
        Element.__init__(self,page,data)
        self.key = []
        self.number = 0
        self.sort = False
        self.options = data['options'][0].split()
        for o in self.options:
            if o == 'year':
                self.key += ['year']
                self.sort = True
            if o == 'type':
                self.key += ['type']
                self.sort = True
            if o.isnumeric():
                self.number = int(o)
            
                
    def build(self):
        self.html = self.md_html
        publi = self.page.site.publications
        if len(self.key)==2:
            if self.key[0] == 'year':
                publi = sorted(publi, key = lambda entry: (-entry.key[self.key[0]],
                                                           entry.key[self.key[1]]))
            else:
                publi = sorted(publi, key = lambda entry: (entry.key[self.key[0]],
                                                           -entry.key[self.key[1]]))
        elif len(self.key)==1 and self.key[0]=='year':
                publi = sorted(publi, key = lambda entry: -entry.key[self.key[0]])
                
        for entry in publi:
            entry.build()
            self.html += entry.html

class RecentPublication(Publication):
    def __init__(self,page,data):
        Publication.__init__(self,page,data)
        
    def build(self):
        
        publi = self.page.site.publications
        publi = sorted(publi, key = lambda entry: -entry.key['year'])
        html = ''
        for entry in publi[:self.number]:
            entry.build()
            html += entry.html
        self.html = self.page.site.template['recentpublication'].substitute(title=self.md_html,html = html)
