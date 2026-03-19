import { loadPublicationsFromHAL, createPublicationHTML } from '/assets/js/utils.js';

const halId = document.querySelector('meta[name="hal-id"]')?.content;
if (halId) {
    const publications = await loadPublicationsFromHAL(halId);
    createPublicationHTML(publications, false, 3);
}
