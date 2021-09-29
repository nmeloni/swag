import os
from webgen import website, bibentry, element, constants


class Page:
    def __init__(self,site,meta):
        self.site = site
        self.meta = dict(meta)
        self.id = meta['id'][0]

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
            temp = os.path.join(constants.DEFAULT,constants.CONTAINER)
        else:
            temp = os.path.join(self.site.theme, el['template'][0])
            if (temp not in self.site.template):
                temp = temp = os.path.join(constants.DEFAULT, el['template'][0])
                if (temp not in self.site.template):
                    temp = os.path.join(constants.DEFAULT,constants.CONTAINER)

        el['template']=temp
        if 'contact' in temp:
            self.containers.append(element.Contact(self.site,el))
        elif 'publicationlist' in temp:
            self.containers.append(element.Publication(self.site,el))
        elif 'recentpublication' in temp:
            self.containers.append(element.RecentPublication(self.site,el))
        else:
            self.containers.append(element.Element(self.site,el))
            
    def build(self):
        self.containers = sorted(self.containers,key=lambda el: el.weight)
        i=0
        page_content = self.site.template[os.path.join(constants.DEFAULT,constants.CONTAINER)].substitute(id=self.id, html=self.md_html)
        container_num = 0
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
            page_content+= self.site.template[os.path.join(constants.DEFAULT,constants.CONTAINER)].substitute(id=self.id+str(container_num),html=html)
            container_num +=1
        # build page using the website structure
        self.html =  self.template.substitute(link=self.site.link,
                                              tab=self.site.tab,
                                              header=self.site.header,
                                              navbar=self.site.navbar,
                                              html=page_content,
                                              footer = self.site.footer )  
            
