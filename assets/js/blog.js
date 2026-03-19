import { parseDate } from '/assets/js/utils.js';

(async () => {
    const main = document.querySelector('main') ?? document.querySelector('.content') ?? document.body;
    if (!main) return;

    const container = document.createElement('ul');
    container.id = 'liste-articles';
    main.appendChild(container);

    try {
        const response = await fetch('/data/json/blog.json');
        const data = await response.json();
        data.sort((a, b) => parseDate(b.date) - parseDate(a.date));

        if (data.length === 0) {
            container.innerHTML = '<li>Aucun article pour le moment.</li>';
            return;
        }

        data.forEach(article => {
            const li = document.createElement('li');
            li.className = 'blog-item';
            li.innerHTML = `
              <span class="blog-date">${article.date}</span>
              <a class="blog-titre" href="${article.url}">${article.title}</a>
            `;
            container.appendChild(li);
        });
    } catch (error) {
        console.error('Erreur chargement blog.json :', error);
        container.innerHTML = '<li>Impossible de charger les articles.</li>';
    }
})();
