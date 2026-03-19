///////////////////////////
// Parseur de dates
///////////////////////////
export function parseDate(dateStr) {
    // "15/01/2025" → Date object
    const [jour, mois, annee] = dateStr.split('/');
    return new Date(annee, mois - 1, jour);
}

///////////////////////////
// Gestion des publications HAL
///////////////////////////

// Traduction des types de documents HAL
export function traduireType(type) {
    const map = {
        "ART":        "Article",
        "PROCEEDINGS":"Proceedings",
        "COMM":       "Proceedings",
        "THESE":      "Thèse",
        "HDR":        "Habilitation",
        "REPORT":     "Rapport",
        "BOOK":       "Ouvrage",
        "CHAP":       "Chapitre d'ouvrage",
        "COUV":       "Proceedings",
        "OTHER":      "Autre",
    };
    return map[type] || type;
}

export function getTypeBadgeClass(type) {
    return `type-${type.toLowerCase()}`;
}

// Récupère la liste des publications depuis l'API HAL, triées par date décroissante
export async function loadPublicationsFromHAL(IdHal) {
    const url = `https://api.archives-ouvertes.fr/search/?q=authIdHal_s:${IdHal}&wt=json&rows=100&fl=title_s,authFullName_s,producedDate_tdate,journalTitle_s,bookTitle_s,conferenceTitle_s,docType_s,citationRef_s,thumbId_i,uri_s`;
    try {
        const response = await fetch(url);
        if (!response.ok) {
            throw new Error("Erreur lors de la récupération des données HAL.");
        }
        const data = await response.json();
        const publications = data.response?.docs;
        if (!publications || publications.length === 0) {
            console.warn("Aucune publication trouvée pour cet identifiant HAL.");
            return [];
        }
        publications.sort((a, b) => {
            const dateA = a.producedDate_tdate || '';
            const dateB = b.producedDate_tdate || '';
            return dateB.localeCompare(dateA);
        });
        return publications;
    } catch (error) {
        console.error("Erreur lors du chargement des publications HAL :", error);
        return [];
    }
}

export function createPublicationHTML(publications, thumbnail = true, size = '') {
    const div = document.getElementById("publiHAL");
    if (!div) {
        console.error("Élément #publiHAL introuvable dans le DOM.");
        return;
    }
    const list = document.createElement('ul');
    list.style.listStyle = 'none';
    list.style.padding = '0';
    div.appendChild(list);

    publications
        .slice(0, size ? size : publications.length)
        .forEach(pub => {
            const title = pub.title_s?.[0] || '(Sans titre)';
            const authors = pub.authFullName_s?.join(', ') || 'Auteur inconnu';
            const year = pub.producedDate_tdate?.substring(0, 4) || '';
            const citationref = pub.citationRef_s || '';
            const doctype = pub.docType_s || '';
            const badgeClass = getTypeBadgeClass(doctype);
            const typeTraduit = traduireType(doctype);

            let imageHtml = '';
            if (thumbnail) {
                const thumbId = pub.thumbId_i || null;
                imageHtml = thumbId
                    ? `<a href="${pub.uri_s}/document" target="_blank"><img src="https://thumb.ccsd.cnrs.fr/${thumbId}/thumb" class="pub-thumb" alt="thumbnail"></a>`
                    : `<div class="pub-thumb placeholder"></div>`;
            }

            const url = pub.uri_s || `https://hal.archives-ouvertes.fr/${pub.docid}`;
            const li = document.createElement('li');
            li.classList.add('pub-item');
            li.innerHTML = `
              ${imageHtml}
              <div class="pub-content">
                <div class="pub-title"><a href="${url}" target="_blank">${title}</a></div>
                <div class="pub-authors">${authors}</div>
                <div class="pub-ref">${citationref}</div>
                <div>
                  <span class="pub-type ${badgeClass}">${typeTraduit}</span>
                  <span class="pub-year">${year}</span>
                </div>
              </div>
            `;
            list.appendChild(li);
        });
}

///////////////////////////
// Grille de cards
///////////////////////////

// Crée une section avec une grille de cards à partir d'un tableau de données.
// Chaque item doit avoir les champs : title, url, thumbnail
export function createCardSection(data, gridId, classList = [], cardId = '') {
    const sectionGrid = document.createElement('section');
    sectionGrid.id = gridId;
    classList.forEach(className => sectionGrid.classList.add(className));

    const div = document.createElement('div');
    div.classList.add("grid");
    if (cardId) div.id = cardId;
    sectionGrid.appendChild(div);

    data.forEach(item => {
        div.insertAdjacentHTML("beforeend", `
<div class="grid-card" style="background-image: url(${item.thumbnail});">
  <a href="${item.url}">${item.title}</a>
</div>
`);
    });
    return sectionGrid;
}
