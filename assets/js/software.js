import { createCardSection } from '/assets/js/utils.js';

(async () => {
    const main = document.querySelector('main') ?? document.querySelector('.content') ?? document.body;
    if (!main) return;

    const container = document.createElement('div');
    container.id = 'liste-software';
    main.appendChild(container);

    try {
        const response = await fetch('/data/json/software.json');
        const data = await response.json();
        data.sort((a, b) => b.year - a.year);

        const softwareSection = createCardSection(data, 'software', ['grid-section']);
        container.appendChild(softwareSection);
    } catch (error) {
        console.error('Erreur chargement software.json :', error);
        container.innerHTML = '<p>Impossible de charger les logiciels.</p>';
    }
})();
