from py import website,bibentry, element

class Page:
    def __init__(self,site,meta):
        self.site = site
        self.meta = dict(meta)
        if 'template' in meta:
            self.template = site.template[meta['template'][0]]
        else:
            self.template = site.template['default_page']
        self.address = meta['path'].replace(self.site.content_d,
                                            self.site.output_d).replace('.md','.html')
        self.containers = []
        self.md_html = meta['html']

    def add_element(self, el):
        if ('template' not in el):
            el['template'] = ['default_container']
        if (el['template'][0] not in self.site.template):
            el['template'] = ['default_container']

        if el['template'][0] == 'contact':
            self.containers.append(element.Contact(self,el))
        elif el['template'][0] == 'publicationlist':
            self.containers.append(element.Publication(self,el))
        elif el['template'][0] == 'recentpublication':
            self.containers.append(element.RecentPublication(self,el))
        else:
            self.containers.append(element.Element(self,el))
            
    def build(self):
        self.containers = sorted(self.containers,key=lambda el: el.weight)
        i=0
        page_content = self.site.template['container'].substitute(html=self.md_html)
        while i<len(self.containers):
            html = ""
            container = []
            current_weight = self.containers[i].weight
            # append all elements of a given weight into
            # a common container
            while i<len(self.containers) and self.containers[i].weight==current_weight:
                container.append(self.containers[i])
                i+=1
            # sort elements of that container according to their `id` 
            container = sorted(container,key=lambda el: el.id)
            for el in container:
                el.build()
                html += el.html
            page_content+= self.site.template['container'].substitute(html=html)
        # build page using the website structure
        self.html =  self.template.substitute(link=self.site.style["link"],
                                              mycss=self.site.style["css"],
                                              myjs=self.site.style["js"],
                                              tab=self.site.tab,
                                              header=self.site.header,
                                              navbar=self.site.navbar,
                                              html=page_content,
                                              footer = self.site.footer )  
            
