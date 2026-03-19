import { parseDate } from '/assets/js/utils.js';

async function createBlogHTML(url) {
    try {
        const response = await fetch(url);
        const data = await response.json();
        data.sort((a, b) => parseDate(b.date) - parseDate(a.date));

        const mainContainer = document.getElementById("liste-articles");
        const blogSection = document.createElement('ul');
        data.forEach(article => {
            const li = document.createElement('li');
            li.classList.add('blog-item');
            li.innerHTML = `
              <span class="blog-date">${article.date} :</span>
              <span class="blog-titre"><a href="${article.url}">${article.title}</a></span>
            `;
            blogSection.appendChild(li);
        });
        mainContainer.appendChild(blogSection);
    } catch (error) {
        console.error(error);
    }
}

createBlogHTML('/data/json/blog.json');
