import {forLocale} from './orion/lesson-text.jsx';

/**
 * Returns a lesson step's picture for the editor's language.
 * @param {string|{en: string, es: string}} image the picture, or one picture per language
 * @param {string} locale the editor's language
 * @returns {string} the picture's URL
 */
const translateImage = (image, locale) => (typeof image === 'string' ? image : forLocale(image, locale));

/**
 * Lesson pictures are bundled with the editor, so there is nothing to load ahead of time.
 * @returns {Promise} a resolved promise
 */
const loadImageData = () => Promise.resolve();

export {
    loadImageData,
    translateImage
};
