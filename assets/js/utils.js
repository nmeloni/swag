///////////////////////////
// Gestion des Menus
///////////////////////////
export function loadMenu() {
    document.addEventListener("DOMContentLoaded", () => {
	const menuContainer = document.getElementById("menu-placeholder");
	if (menuContainer) {
	    fetch("/assets/templates/mainmenu.html")
		.then(response => response.text())
		.then(html => {
		    menuContainer.innerHTML = html;
		})
		.catch(error => {
		    console.error("Erreur lors du chargement du menu :", error);
		});
	}
    }); 
}
///////////////////////////
// Parseur de dates
///////////////////////////
export function parseDate(dateStr) {
    // "15/01/2025" → Date object
    const [jour, mois, annee] = dateStr.split('/');
    return new Date(annee, mois - 1, jour);
}
///////////////////////////
// Getion des publications
///////////////////////////

//Traduction des types de documents de HAL pour l'affichage
export function traduireType(type) {
    const map = {
	"ART": "Article",
	"PROCEEDINGS":"Proceedings",
	"COMM": "Proceedings",
	"THESE": "Thèse",
	"HDR": "Habilitation",
	"REPORT": "Rapport",
	"BOOK": "Ouvrage",
	"CHAP": "Chapitre d’ouvrage",
	"COUV":  "Proceedings", 
	"OTHER": "Autre",
    };
  return map[type] || type;
}

// récupération du type de document sous form de string
export function getTypeBadgeClass(type) {
  return `type-${type.toLowerCase()}`; // ex : "type-art", "type-comm"
}

// récuperation de la liste des publication sur HAL triées par date
export async function loadPublicationsFromHAL( IdHal ) {
    const url = `https://api.archives-ouvertes.fr/search/?q=authIdHal_s:${IdHal}&wt=json&rows=100&fl=title_s,authFullName_s,producedDate_tdate,journalTitle_s,bookTitle_s,conferenceTitle_s,docType_s,citationRef_s,thumbId_i,uri_s`;
    try {
	const response = await fetch(url);
	console.log("Response status:", response.status);

	if (!response.ok) {
	    throw new Error("Erreur lors de la récupération des données HAL.");
	}
	
	const data = await response.json();
	console.log("Données brutes reçues :", data);

	const publications = data.response?.docs;
	if (!publications || publications.length === 0) {
	    console.warn("Aucune publication trouvée pour cet identifiant HAL.");
	    return;
	}
	publications
	 .sort((a, b) => {
		const dateA = a.producedDate_tdate || '';
		const dateB = b.producedDate_tdate || '';
		return dateB.localeCompare(dateA); // Du plus récent au plus ancien
	 });
	return publications;
    }
    catch (error) {
	console.error("Erreur lors du chargement des publications HAL :", error);
    }
}

export function createPublicationHTML( publications, thumbnail = true, size = ''){
    const div = document.getElementById("publiHAL");
	if (!div) {
	    console.error("Élément #publiHAL introuvable dans le DOM.");
	    return;
	}
    const list = document.createElement('ul');
    div.appendChild(list)
    list.innerHTML = '';
    
    publications
	.slice(0, size?size:publications.length)
	.forEach(pub => {
	    const title = pub.title_s?.[0] || '(Sans titre)';
	    const authors = pub.authFullName_s?.join(', ') || 'Auteur inconnu';
	    const year = pub.producedDate_tdate?.substring(0, 4) || '';
	    const journal = pub.journalTitle_s || pub.bookTitle_s || pub.conferenceTitle_s || '';
	    const citationref = pub.citationRef_s;

	    const doctype = pub.docType_s || '';
	    const badgeClass = getTypeBadgeClass(doctype);
	    const typeTraduit = traduireType(doctype);

	    let imageHtml = '';
	    if ( thumbnail  ) {
		const thumbId = pub.thumbId_i || null;
		imageHtml = thumbId
		      ? `<a href="${pub.uri_s}/document" target="_blank"><img src = "https://thumb.ccsd.cnrs.fr/${thumbId}/thumb" class="pub-thumb" alt="thumbnail"></a>`
		    :`<div class="pub-thumb placeholder"></div>`; // ou laisse vide si tu préfères
	    } 
	    
	    const url = pub.uri_s || `https://hal.archives-ouvertes.fr/${pub.docid}`;
	    const li = document.createElement('li');
	    li.classList.add('pub-item');
	    li.innerHTML = `
          ${imageHtml}
          <div class="pub-content">
            <div class="pub-title"><a href="${url}" target="_blank">${title}</a></div>
            <div class="pub-authors">${authors}</div>
            <div class="pub-ref">${citationref}<div>
            <div> <div class="pub-type ${badgeClass}">${typeTraduit}</div> <span class="pub-year">${year}</span> </div>
          </div>
        `;
	    list.appendChild(li);
	});
}

export function createCardSection( data, gridId, classList = [], cardId ='' ){
    const sectionGrid = document.createElement('section');
    sectionGrid.id = gridId;
    classList.forEach( className => {sectionGrid.classList.add(className);} );
    sectionGrid.innerHTML = '';
    const div = document.createElement('div');
    div.classList.add("grid");
    div.id = cardId;
    sectionGrid.appendChild(div);
    data
	.forEach( item => {
	    //console.log(item);
	    div.insertAdjacentHTML("beforeend",  `
<div class="grid-card" style="background-image: url(${item.img});">
<a href= "${item.url}">${item.nom}</a>
</div>
`
				  );
	});
    return sectionGrid;
}


