import { createCardSection } from '/assets/js/utils.js';

function AnneeAcademique() {
    const date = new Date();
    const annee = date.getFullYear();
    const mois = date.getMonth();
    
    if (mois >= 7) return annee + 1;
    else return annee;
}

//Produit le html des cours contenu dans les donnees json stockees à l'adresse <url>
async function createCourseHTML( url ){
    try{
	const response = await fetch(url);
	const data = await response.json(); 
	data.sort((a,b) => { return b.annee - a.annee; });//On trie par date
	const mainContainer = document.getElementById("liste-des-cours");
	const annee = AnneeAcademique();
	const currentData = data.filter( item => item.annee == annee );
	const currentSection = createCardSection( currentData, "current-course",['grid-section']);
	mainContainer.appendChild(currentSection);
	currentSection.insertAdjacentHTML("afterbegin", `<h1> Cours de l'année ${annee-1}-${annee}</h1>`);
	
	const pastData = data.filter( item => item.annee != annee );
	const archiveSection = createCardSection( pastData, "archive-course",['grid-section','archive']);
	mainContainer.appendChild(archiveSection);
	archiveSection.insertAdjacentHTML("afterbegin", `<h1> Cours archivés</h1>`);
    } catch(error) {
	console.error(error);
    }
    
}

createCourseHTML( '/data/json/cours.json' );
