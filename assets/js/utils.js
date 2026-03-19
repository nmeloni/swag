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

// Ordre d'affichage et libellés des types de documents HAL
export const TYPE_ORDER = ['ART', 'COMM', 'PROCEEDINGS', 'COUV', 'CHAP', 'BOOK', 'THESE', 'HDR', 'REPORT', 'OTHER'];

const TYPE_LABELS = {
    ART:         'Articles de revue',
    COMM:        'Communications en conférence',
    PROCEEDINGS: 'Actes de conférence',
    COUV:        'Ouvrages collectifs',
    CHAP:        "Chapitres d'ouvrage",
    BOOK:        'Ouvrages',
    THESE:       'Thèses',
    HDR:         'Habilitations à diriger des recherches',
    REPORT:      'Rapports',
    OTHER:       'Autres',
};

// Traduction courte des types (pour les badges)
export function traduireType(type) {
    const map = {
        "ART":        "Article",
        "PROCEEDINGS":"Actes",
        "COMM":       "Conférence",
        "THESE":      "Thèse",
        "HDR":        "Habilitation",
        "REPORT":     "Rapport",
        "BOOK":       "Ouvrage",
        "CHAP":       "Chapitre",
        "COUV":       "Ouvrage collectif",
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
        if (!response.ok) throw new Error("Erreur HAL.");
        const data = await response.json();
        const publications = data.response?.docs;
        if (!publications || publications.length === 0) {
            console.warn("Aucune publication trouvée pour cet identifiant HAL.");
            return [];
        }
        publications.sort((a, b) =>
            (b.producedDate_tdate || '').localeCompare(a.producedDate_tdate || '')
        );
        return publications;
    } catch (error) {
        console.error("Erreur lors du chargement des publications HAL :", error);
        return [];
    }
}

// Construit et ajoute une <ul> de publications dans un conteneur DOM donné
function _buildPubList(publications, container, thumbnail = true) {
    const list = document.createElement('ul');
    list.className = 'pub-list';
    publications.forEach(pub => {
        const title      = pub.title_s?.[0] || '(Sans titre)';
        const authors    = pub.authFullName_s?.join(', ') || 'Auteur inconnu';
        const year       = pub.producedDate_tdate?.substring(0, 4) || '';
        const citationref= pub.citationRef_s || '';
        const doctype    = pub.docType_s || 'OTHER';
        const badgeClass = getTypeBadgeClass(doctype);
        const typeTraduit= traduireType(doctype);
        const url        = pub.uri_s || `https://hal.archives-ouvertes.fr/${pub.docid}`;

        let imageHtml = '';
        if (thumbnail) {
            const thumbId = pub.thumbId_i || null;
            imageHtml = thumbId
                ? `<a href="${url}/document" target="_blank"><img src="https://thumb.ccsd.cnrs.fr/${thumbId}/thumb" class="pub-thumb" alt="thumbnail"></a>`
                : `<div class="pub-thumb placeholder"></div>`;
        }

        const li = document.createElement('li');
        li.className = 'pub-item';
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
    container.appendChild(list);
}

// Affiche les publications dans un conteneur selon le mode choisi :
//   'date' → liste plate triée par date (ordre fourni)
//   'type' → sections groupées par type dans l'ordre TYPE_ORDER
export function renderPublications(publications, container, mode = 'date', thumbnail = true) {
    container.innerHTML = '';
    if (mode === 'date') {
        _buildPubList(publications, container, thumbnail);
        return;
    }
    // Groupement par type
    const groups = {};
    publications.forEach(pub => {
        const type = pub.docType_s || 'OTHER';
        (groups[type] = groups[type] || []).push(pub);
    });
    TYPE_ORDER.forEach(type => {
        if (!groups[type]) return;
        const section = document.createElement('div');
        section.className = 'pub-group';
        const h3 = document.createElement('h3');
        h3.className = 'pub-group-title';
        h3.textContent = `${TYPE_LABELS[type] || type} (${groups[type].length})`;
        section.appendChild(h3);
        _buildPubList(groups[type], section, thumbnail);
        container.appendChild(section);
    });
}

// Compatibilité ascendante : utilisé par accueil.js (liste dans #publiHAL, sans barre de tri)
export function createPublicationHTML(publications, thumbnail = true, size = '') {
    const div = document.getElementById("publiHAL");
    if (!div) { console.error("Élément #publiHAL introuvable."); return; }
    const slice = size ? publications.slice(0, size) : publications;
    renderPublications(slice, div, 'date', thumbnail);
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
