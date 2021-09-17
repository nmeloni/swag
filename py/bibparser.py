import re

bibfields = ["address", "annote", "author", "booktitle", "Email", "chapter", "crossref", "doi", "edition", "editor", "howpublished", "institution", "journal", "key", "month", "note", "number", "organization", "pages", "publisher","school", "series", "title", "type", "volume", "year"]
halfields = ["hal_id", "hal_local_reference", "hal_version", "pdf", "url" ]
fields = bibfields+halfields
re_fieldname = '|'.join( '{}'.format(field) for field in fields )
re_fielddata = r'(.*),'
re_field  = r'\s*[^\S]+({})\s*=\s*{}'.format(re_fieldname,re_fielddata)
doi_prefix = "https://dx.doi.org/"
publication_type = {"article":"journal",
                    "book": "publisher",
                    "inproceedings":"booktitle",
                    "inbook": "chapter",
                    "conference":"booktitle",
                    "phdthesis":"school",
                    "techreport":"institution"
}

bibtypes = ["article", "book", "booklet", "conference", "inbook", "incollection", "inproceedings", "manual", "mastersthesis", "misc", "phdthesis", "proceedings", "techreport", "unpublished"]
re_type = '|'.join( '{}'.format(typ) for typ in bibtypes)
re_ref = r'\S+'
re_entrydata = r'@({}){{({}),'.format(re_type,re_ref)

re_author = r'\S+'

replacement_char = { "\\'a":"a","\\`a":"à","\\^a":"â","\\¨a":"ä",
                     "\\'e":"é","\\`e":"è","\\^e":"ê","\\¨e":"ë",
                     "\\'i":"i","\\`i":"i","\\^i":"î","\\¨i":"ï",
                     "\\'o":"o","\\`o":"o","\\^o":"ô","\\¨o":"ö",
                     "\\'u":"u","\\`u":"ù","\\^a":"û","\\¨a":"ü",
                     "{":"","}":"",",":""
}
replacement_regex = r"\\[\'\`\^\¨][aeiou]|[\{\},]"

def replace_authors(entry):
    author_list = re.findall(re_author,entry["author"])
    authors = ""
    i,start,end=0,0,0
    while i<len(author_list):
        start = i
        while i<len(author_list) and author_list[i]!="and":
            i+=1
        end = i
        for s in author_list[start:end][::-1]:
            authors += s +" "
        authors = authors[:-1]+", "
        i+=1
    return authors[:-2]+":" 

def bibtex_to_python(bibtex):
    biblio = []
    anchors = [(match.start(), match.end(),match.group(1),match.group(2)) for match in re.finditer(re_entrydata,bibtex,re.I)]

    for i in range(len(anchors)-1):
        start, end, typ, ref = anchors[i]
        entry = dict()
        entry["ref"] = ref
        entry["type"] = typ
        entry["start"] =  start
        entry["end"] = anchors[i+1][0]
    
        data = bibtex[end:anchors[i+1][0]-1]
        for fieldname, fielddata in re.findall(re_field,data,re.I):
            entry[fieldname.lower()] = re.sub( replacement_regex, lambda x: replacement_char[x.group(0)], fielddata)
            if fieldname.lower() == "author":
                entry["author"] = replace_authors(entry)
        biblio.append(entry)    
        
    start, end, typ, ref = anchors[-1]
    entry = dict()
    entry["ref"] = ref
    entry["type"] = typ
    entry["start"] =  start
    entry["end"] = len(bibtex)

    data = bibtex[end:]
    for fieldname, fielddata in re.findall(re_field,data,re.I):
        entry[fieldname.lower()] = re.sub( replacement_regex, lambda x: replacement_char[x.group(0)], fielddata)
        if fieldname.lower() == "author":
            entry["author"] = replace_authors(entry)
    biblio.append(entry)
    return biblio



