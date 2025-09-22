import { loadPublicationsFromHAL, createPublicationHTML} from '/assets/js/utils.js';

const IdHal = 'nicolas-meloni';
const publications = await loadPublicationsFromHAL( IdHal );
createPublicationHTML( publications, false, 3);
