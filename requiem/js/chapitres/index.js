import { essai } from './essai.js';
import { nuit } from '../nuit/index.js';
export const CHAPITRES = [nuit, ...(new URLSearchParams(location.search).has('ch') ? [essai] : [])]; CHAPITRES.fond = 'internat';
