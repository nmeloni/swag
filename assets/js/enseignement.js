import { createCardSection } from '/assets/js/utils.js';

function anneeAcademique() {
    const date = new Date();
    return date.getMonth() >= 7 ? date.getFullYear() + 1 : date.getFullYear();
}

(async () => {
    const main = document.querySelector('main') ?? document.querySelector('.content') ?? document.body;
    if (!main) return;

    const container = document.createElement('div');
    container.id = 'liste-des-cours';
    main.appendChild(container);

    try {
        const response = await fetch('/data/json/cours.json');
        const data = await response.json();
        data.sort((a, b) => b.year - a.year);

        const annee = anneeAcademique();

        const currentData = data.filter(item => item.year == annee);
        const currentSection = createCardSection(currentData, 'current-course', ['grid-section']);
        currentSection.insertAdjacentHTML('afterbegin', `<h2>Cours de l'année ${annee - 1}–${annee}</h2>`);
        container.appendChild(currentSection);

        const pastData = data.filter(item => item.year != annee);
        if (pastData.length > 0) {
            const archiveSection = createCardSection(pastData, 'archive-course', ['grid-section', 'archive']);
            archiveSection.insertAdjacentHTML('afterbegin', '<h2>Cours archivés</h2>');
            container.appendChild(archiveSection);
        }
    } catch (error) {
        console.error('Erreur chargement cours.json :', error);
        container.innerHTML = '<p>Impossible de charger les cours.</p>';
    }
})();
