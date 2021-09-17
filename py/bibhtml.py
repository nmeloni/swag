from string import Template
from py import bibparser as parser



def create_publi_list(bibtex, sort_key="year", hal= True):
    """Create a publication list in html from a bibtex file given as a string """
    
    bibpy = parser.bibtex_to_python(bibtex)
    if sort_key == "year":
        bibpy = sorted(bibpy, key=lambda entry: -int(entry[sort_key]) if (sort_key in entry) else 0)

    html = ""
    current_year = None
      
    left_temp = Template(left_bib_cell_template)
    right_temp = Template(right_bib_cell_template)
    entry_temp = Template(bib_entry_template)
    icon_temp = Template(bib_icons_template)

    i = 0    
    while i < len(bibpy):
        current_year = bibpy[i]["year"]
        html += """<hr><div class="w3-container">"""
        html += left_temp.substitute(left = """<h3>{}</h3>""".format(current_year))
        html += """<div class="w3-container w3-cell">"""
        while (i<len(bibpy)) and (bibpy[i]["year"] == current_year):
            if bibpy[i]["type"] in publication_type:
                publication = bibpy[i][publication_type[bibpy[i]["type"]]]
            else:
                publication = ""
            publication += ", {}".format(bibpy[i]["year"])
            fielddata = entry_temp.substitute(author=bibpy[i]["author"],
                                              title=bibpy[i]["title"],
                                              publi=publication)
            icons = ""
            if 'url' in bibpy[i]:
                icons += icon_temp.substitute(href=bibpy[i]['url'],icon=type_to_icon['url'])
            if 'pdf' in bibpy[i]:
                icons += icon_temp.substitute(href=bibpy[i]['pdf'],icon=type_to_icon['pdf'])
            if 'doi' in bibpy[i]:
                icons += icon_temp.substitute(href=doi_prefix+bibpy[i]['doi'],icon=type_to_icon['doi'])
            if hal==True and ('url' in bibpy[i]):
                icons += icon_temp.substitute(href=bibpy[i]['url']+'/bibtex',icon=type_to_icon['bib'])                   
        
            html += right_temp.substitute(fielddata=fielddata, icons=icons)
            i+= 1
        html +="</div>"
        html +="</div>"
    return html
