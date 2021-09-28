import os
from webgen import website, bibentry, element, constants


class Page:
    def __init__(self,site,meta):
        self.site = site
        self.meta = dict(meta)


        if ('template' not in meta):
            temp_name = os.path.join(constants.DEFAULT,constants.PAGE)
            self.template = self.site.template[temp_name]
        else:
            temp_name = os.path.join(self.site.theme,meta['template'][0])
            if temp_name in self.site.template:
                self.template = self.site.template[temp_name]
            else:
                temp_name = os.path.join(constants.DEFAULT,constants.PAGE)
                self.template = self.site.template[temp_name]
                
        self.address = meta['path'].replace(self.site.content_d,
                                            self.site.output_d).replace('.md','.html')
        self.containers = []
        self.md_html = meta['html']

    def add_element(self, el):
        if ('template' not in el):
            el['template'] = [os.path.join(constants.DEFAULT,constants.CONTAINER)]
        if (el['template'][0] not in self.site.template):
            el['template'] = [os.path.join(constants.DEFAULT,constants.CONTAINER)]

        if 'contact' in el['template'][0]:
            self.containers.append(element.Contact(self.site,el))
        elif 'publicationlist' in el['template'][0]:
            self.containers.append(element.Publication(self.site,el))
        elif 'recentpublication' in el['template'][0]:
            self.containers.append(element.RecentPublication(self.site,el))
        else:
            self.containers.append(element.Element(self.site,el))
            
    def build(self):
        self.containers = sorted(self.containers,key=lambda el: el.weight)
        i=0
        page_content = self.site.template[os.path.join(constants.DEFAULT,constants.CONTAINER)].substitute(html=self.md_html)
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
            page_content+= self.site.template[os.path.join(constants.DEFAULT,constants.CONTAINER)].substitute(html=html)
        # build page using the website structure
        self.html =  self.template.substitute(link=self.site.link,
                                              tab=self.site.tab,
                                              header=self.site.header,
                                              navbar=self.site.navbar,
                                              html=page_content,
                                              footer = self.site.footer )  
            
