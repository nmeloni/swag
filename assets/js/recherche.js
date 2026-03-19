import { loadPublicationsFromHAL, renderPublications } from '/assets/js/utils.js';

(async () => {
    const halId = document.querySelector('meta[name="hal-id"]')?.content;
    if (!halId) return;

    const main = document.querySelector('main') ?? document.querySelector('.content') ?? document.body;
    if (!main) return;

    // Barre de tri
    const bar = document.createElement('div');
    bar.className = 'pub-sort-bar';
    bar.innerHTML = `
      <span class="pub-sort-label">Trier par :</span>
      <button class="pub-sort-btn active" data-sort="date">Date</button>
      <button class="pub-sort-btn" data-sort="type">Type</button>
    `;

    // Conteneur des publications
    const container = document.createElement('div');
    container.id = 'publiHAL';

    main.appendChild(bar);
    main.appendChild(container);

    // Chargement
    const publications = await loadPublicationsFromHAL(halId);
    let currentMode = 'date';
    renderPublications(publications, container, currentMode);

    // Gestion des boutons
    bar.querySelectorAll('.pub-sort-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            if (btn.dataset.sort === currentMode) return;
            bar.querySelectorAll('.pub-sort-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentMode = btn.dataset.sort;
            renderPublications(publications, container, currentMode);
        });
    });
})();
