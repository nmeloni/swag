class Element:
    """Most common class in a webpage

    Any fancy element should be derived from it
    
    `site`: the site the element belongs to
    `data`: the metadata parsed from the source .md file of the element

    """
    def __init__(self,site,data):
        self.site = site
        self.path = data['path']
        self.md_html = data['html']
        self.main = True if 'main' in data else False
        self.id = data['id'][0]
        self.template = data['template']
        self.weight = int(data['weight'][0]) if 'weight' in data else 0
        self.root = data['root'] if 'root' in data else ""
        
    def build(self):
        self.html = self.site.template[self.template].substitute(id=self.id,
                                                                 html=self.md_html)

        
class Contact(Element):
    """Contact element

    Use the contact attributes of the website to build the html
    
    """
    def __init__(self,site,data):
        Element.__init__(self,site,data)
        
    def build(self):
        contact = self.site.contact
        self.html = self.site.template[self.template].substitute(id=self.id,
                                                                 html=self.md_html,
                                                                 mail=contact['mail'],
                                                                 phone=contact['phone'],
                                                                 address=contact['address'],
                                                                 office=contact['office'])
        
class Publication(Element):
    """List of publication

    Use the bitex of the website to generate a publication list.
    The metadata `options` can take several cumulative values:

    - 'year': sort final list by year
    - 'type': sort final list by type of plublication
    - int n: an integer used by derived classes
    
    if to sorting criteria are given, the first one will be the main
    one

    """
    def __init__(self,site,data):
        Element.__init__(self,site,data)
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
        publi = self.site.publications
        if len(self.key)==2:
            if self.key[0] == 'year':
                publi = sorted(publi, key = lambda entry: (-entry.key[self.key[0]],
                                                           entry.key[self.key[1]]))
            else:
                publi = sorted(publi, key = lambda entry: (entry.key[self.key[0]],
                                                           -entry.key[self.key[1]]))
        elif len(self.key)==1 and self.key[0]=='year':
                publi = sorted(publi, key = lambda entry: -entry.key[self.key[0]])

        html =''
        for entry in publi:
            entry.build()
            html += entry.html

        self.html = self.site.template[self.template].substitute(id=self.id,
                                                                 html = html)

class RecentPublication(Publication):
    """Publication list of recent publication

    build a list of the `n` latest publication 
    with `n` an integer given with the metada 
    `options`
    
    """
    def __init__(self,site,data):
        Publication.__init__(self,site,data)
        for temp in self.site.template:
            if 'recentpublication' in temp:
                self.publitemplate = self.site.template[temp]
        
    def build(self):
        publi = self.site.publications
        publi = sorted(publi, key = lambda entry: -entry.key['year'])
        html = ''
        for entry in publi[:self.number]:
            entry.build()
            html += entry.html
        self.html = self.publitemplate.substitute(id=self.id,
                                                  title=self.md_html,
                                                  html = html)
