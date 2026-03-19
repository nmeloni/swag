import { createCardSection } from '/assets/js/utils.js';

async function createSoftwareHTML(url) {
    try {
        const response = await fetch(url);
        const data = await response.json();
        data.sort((a, b) => b.year - a.year);

        const mainContainer = document.getElementById("liste-software");
        const softwareSection = createCardSection(data, "software", ['grid-section']);
        mainContainer.appendChild(softwareSection);
    } catch (error) {
        console.error(error);
    }
}

createSoftwareHTML('/data/json/software.json');
