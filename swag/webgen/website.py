import sys
import os
import getopt
import markdown
import datetime
import importlib
import shutil

from string import Template
from webgen import webpage, bibentry, element, constants
from bibparser import bibparser


"""Web site class.

It is responsible for configuring the output directory and creating
all webpages. 

 """

class WebSite:
    def __init__(self, config ):
        """Load up the style and templates for the website that should be
        commun to all pages

        """
        
        self.style = constants.DEFAULT_STYLE

        self.content_d= config["PATHS"]["content"] 
        self.output_d = config["PATHS"]["output"]
        self.theme_d = config["PATHS"]["theme_d"]
        self.theme = config["PATHS"]["theme"]
        self.pygments_css_d = config["PATHS"]["pygments_css_d"]
        self.pygments_theme = config["PATHS"]["pygments_theme"]
        self.static_d = config["PATHS"]["static"]
        self.mycss_d = config["PATHS"]["mycss"]
        self.myjs_d = config["PATHS"]["myjs"]
        self.tab = config["GENERAL"]["tab"] 
        self.title = config["GENERAL"]["title"] 
        self.subtitle = config["GENERAL"]["subtitle"] 
        self.contact = config["CONTACT"] 
        self.bibtex = config["TEX"]["bibtex"] 
        self.hal = bool(config["TEX"]["hal"])
        self.builddate = datetime.date.today().strftime("%B %d, %Y")
        
        self.md = markdown.Markdown(extensions = ['meta','codehilite'])

        self.pages = dict()
        self.publications = []
        self.template = dict()
        self.css = []
        self.js = []
        
    def build(self):
        """Build the website !!"""
        self.configure() 
        
        for name, page in self.pages.items():
            page.build()
            with open(page.address,"w") as f:
                f.write(page.html)

    def configure(self):
        """configures the website skeleton and the pages <header> <navbar> and
        <footer>
        """

        ### create the output directories
        self.configure_output()
        ### create template for html elements
        self.load_theme(self.theme)
        self.load_theme(constants.DEFAULT)
        self.load_pygment_theme(self.pygments_theme)
        self.build_links()
        ### congiure the publication entries
        self.configure_publications()
        ### configure general header, navbar and footer
        self.configure_header()
        self.configure_navbar()
        self.configure_footer()
        ### configure all html elements from `content` directory
        self.configure_elements()
        
    def configure_output(self):
        """deletes all previous output directories and files
        and creates the output directory.

        cc/ j/ and static/ dir are fully copied
        as well as all other subdir containing a file with the `main` metatag

        """
        if not os.path.isdir(self.output_d):
            os.mkdir(self.output_d)
        else:
            shutil.rmtree(self.output_d)
            os.mkdir(self.output_d)
        ### create  css, js and static directories and copy existing data
        css_d = os.path.join(self.output_d,'css')
        os.mkdir(css_d)
        if os.path.isdir(self.mycss_d):
            for f in os.listdir(self.mycss_d):
                if f.endswith('.css'):
                    path_to_file = os.path.join(self.mycss_d,f)
                    path_to_dest = os.path.join(css_d,f)
                    shutil.copyfile(path_to_file, path_to_dest)
                    self.css.append(os.path.join('/css',f))
            
        
        js_d = os.path.join(self.output_d,'js')
        os.mkdir(js_d)
        if os.path.isdir(self.myjs_d):
            for f in os.listdir(self.myjs_d):
                if f.endswith('.js'):
                    path_to_file = os.path.join(self.myjs_d,f)
                    path_to_dest = os.path.join(js_d,f)
                    shutil.copyfile(path_to_file, path_to_dest)
                    self.css.append(os.path.join('/js',f))
                
        static_d = os.path.join(self.output_d,'static')
        if os.path.isdir(self.static_d):
            shutil.copytree(self.static_d, static_d)
            
        ### create for directory in output for every directory in content
        ### containing a '.md' file with the 'index' metadata
        for root, subdir, files in os.walk(self.content_d, topdown=True):
            if root == self.content_d:
                continue
            
            for f in files:
                if f.endswith('.md'):
                    index = open(os.path.join(root,f)).read()
                    self.md.convert(index)
                    if 'main' in self.md.Meta:
                       os.mkdir(root.replace(self.content_d, self.output_d))
                       break

    def load_templates(self, path_to_templates,theme_name):
        """Loads all templates from given directory in the self.template
        dictionnary
        
        Each template should be name `template_name.html`
        `theme_name/template_name` will be used as key 

        """
        for f in os.listdir(path_to_templates):
            if f.endswith(".html"):
                key = f[:-5]
                for special in ['header','navbar','navlink','footer']:
                    if special in key:
                        key = special
                template = open(os.path.join(path_to_templates,f)).read()
                self.template[os.path.join(theme_name,key)] = Template(template)
        
        
    def load_theme(self,theme_name):
        """Loads style and compile all theme templates into Template objects
        """
        path_to_theme = os.path.join(self.theme_d,theme_name)        
        for d in os.listdir(path_to_theme):
            path_to_d = os.path.join(path_to_theme,d)
            if d=='css' and os.path.isdir(path_to_d):
                path_to_css = os.path.join(path_to_theme,d)
                for f in os.listdir(path_to_css):
                    if f.endswith('.css'):
                        path_to_file = os.path.join(path_to_css,f)
                        path_to_dest = os.path.join(self.output_d,os.path.join('css',f))
                        shutil.copyfile(path_to_file, path_to_dest)
                        self.css.append(os.path.join('/css',f))
            elif d=='js' and os.path.isdir(path_to_d):
                path_to_js = os.path.join(path_to_theme,d)
                for f in os.listdir(path_to_js):
                    if f.endswith('.js'):
                        path_to_file = os.path.join(path_to_js,f)
                        path_to_dest = os.path.join(self.output_d,os.path.join('js',f))
                        shutil.copyfile(path_to_file, path_to_dest)
                        self.js.append(os.path.join('/js',f))
            elif d=='templates'and os.path.isdir(path_to_d):
                self.load_templates(path_to_d,theme_name)

    def load_pygment_theme(self,theme_name):
        """Adds the corresponding Pytgments theme .css file to the /css final
        directory

        """
        for f in os.listdir(self.pygments_css_d):
            if f == theme_name+".css":
                path_to_css = os.path.join(self.pygments_css_d,f)
                path_to_dest = os.path.join(self.output_d,os.path.join('css',f))
                shutil.copyfile(path_to_css, path_to_dest)
                self.css.append(os.path.join('/css',f))

    def build_links(self):
        # lists are reversed so personnal css/js files are loaded last
        html = ''
        for link in self.js[::-1]+self.css[::-1]:
            html += """<link rel="stylesheet" href="{}">\n""".format(link)
        self.link= html+self.style["link"]
               
        
    def configure_header(self):
        header = os.path.join(self.theme,constants.HEADER)
        # check in current theme has a header file if not use DEFAULT theme
        if header not in self.template:
            header = os.path.join(constants.DEFAULT,constants.HEADER)
        if "header.md" in os.listdir(self.content_d):
            with open(os.path.join(self.content_d, "header.md") )as mdfile:
                text = mdfile.read()
                html = self.md.convert(text)
        else:
            html = ''
            
        self.header = self.template[header].substitute(title = self.title,
                                                       subtitle = self.subtitle,
                                                       html = html)
        
            


    def configure_footer(self):
        footer = os.path.join(self.theme,constants.FOOTER)
        # check in current theme has a footer file if not use DEFAULT theme
        if footer not in self.template:
            footer = os.path.join(constants.DEFAULT,constants.FOOTER)
        self.footer = self.template[footer].substitute(html="")

    
    def configure_navbar(self):
        itemlist = [constants.HOME]
        subdir = [ d for d in os.listdir(self.content_d) if os.path.isdir(os.path.join(self.content_d,d))]
        for d in subdir:
            path_to_d = os.path.join(self.content_d,d)
            for f in os.listdir(path_to_d):
                if f.endswith('.md'):
                    index = open(os.path.join(path_to_d,f)).read()
                    
                    self.md.convert(index)
                    if 'main' in self.md.Meta and 'navbarname' in self.md.Meta:
                        itemlist.append( {'href':'/'+os.path.join(d,f).replace('.md','.html'),
                                                 'name':self.md.Meta['navbarname'][0] } )
                        if 'weight' in self.md.Meta:
                            itemlist[-1]['weight'] = int(self.md.Meta['weight'][0])
                        else:
                            itemlist[-1]['weight'] = -1
                        
        navbaritems = ""
        navlink = os.path.join(self.theme,constants.NAVLINK)
        # check in current theme has a navlink file if not use DEFAULT theme
        if navlink not in self.template:
            navlink = os.path.join(constants.DEFAULT,constants.NAVLINK)
        for item in (sorted(itemlist,key=lambda item:item["weight"])):
            navbaritems += self.template[navlink].substitute(href=item['href'],
                                                             html=item['name'])

        navbar = os.path.join(self.theme,constants.NAVBAR)
        # check in current theme has a navbar file if not use DEFAULT theme
        if navbar not in self.template:
            navbar = os.path.join(constants.DEFAULT,constants.NAVBAR)
        self.navbar = self.template[navbar].substitute(html=navbaritems)
                                                         


    def configure_elements(self):
        """Analyses recursively all files in the `content_d` directory and
        constructs stores each page with all its elements in a
        dictionnary

        """

        for root, subdir, files in os.walk(self.content_d, topdown=True):
            pages, elements = [],[]
            for f in files:
                # deals only with .md files
                if not f.endswith('.md'):
                    continue
                path_to_file = os.path.join(root,f)
                try:
                    with open(path_to_file) as mdfile:
                        text = mdfile.read()
                except OSError:
                    print("Can not open file {}".format(path_to_file))
                html = self.md.convert(text)
                el = dict(self.md.Meta)
                el['html'] = html
                el['path'] = path_to_file
                if 'id' not in el:
                    el['id'] = [path_to_file]

                if 'main' in el:
                    pages.append(dict(el))
                else:
                    if 'root' not in el:
                        print("[Warning] could not find root metadata for element '{}'".format(el['path']))
                    else:
                        elements.append(dict(el))

            # add every pages to the self.pages dictionnary
            for page in pages:
                self.pages[page['id'][0]] = webpage.Page(self,page)

            # link every elements to the pages it belongs to
            # one element can belong to several pages
            for el in elements:
                roots = el['root'][0].split()
                # if element `el` has no roots simply skip
                if not roots:
                    print("[Warning] element '{}' has no root file".format(el['path']))
                    continue
                
                for r in roots:
                    if r not in self.pages or r=='':
                        print("[Warning] could not find root file '{}' for element '{}'".format(r,el['path']))
                    else:
                        self.pages[r].add_element(dict(el))
       
    def configure_publications(self):
        """ Configure the publication entries and sort then by year
        """
        if self.bibtex == '':
            return
        
        try:
            with open(self.bibtex) as f:
                bibtex = f.read()
        except OSError:
            print("could not open file '{}'".format(self.bibtex))
            return
            
        bibpy = bibparser.bibtex_to_python(bibtex)                        
        for entry in bibpy:
            self.publications.append(bibentry.BibEntry(self,entry))

                
