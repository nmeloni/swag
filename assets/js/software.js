import {  createCardSection } from '/assets/js/utils.js';

async function createSofwareHTML( url ){
    try{
	const response = await fetch(url);
	const data = await response.json(); 
	data.sort((a,b) => { return b.annee - a.annee; });//On trie par date
	const mainContainer = document.getElementById("liste-software");
	const softwareSection = createCardSection( data, "software",['grid-section']);	
	mainContainer.appendChild(softwareSection);
	
    }catch(error) {
	console.error(error);
    }
}

createSofwareHTML('/data/json/software.json');
