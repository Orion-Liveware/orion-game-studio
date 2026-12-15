import PropTypes from 'prop-types';
import {useIntl} from 'react-intl';

/**
 * Lesson text in English and Spanish, shown in the editor's current language.
 * Lessons are written for this product only, so their text lives here rather than in the translation files.
 * @param {object} props component props
 * @param {string} props.en English text
 * @param {string} props.es Spanish text
 * @returns {string} the text for the current language
 */
const LessonText = ({en, es}) => (isSpanish(useIntl().locale) ? es : en);

LessonText.propTypes = {
    en: PropTypes.string.isRequired,
    es: PropTypes.string.isRequired
};

const isSpanish = locale => typeof locale === 'string' && locale.startsWith('es');

/**
 * Picks the English or Spanish version of a lesson value.
 * @param {{en: *, es: *}} value the two versions
 * @param {string} locale the editor's language
 * @returns {*} the version for that language
 */
const forLocale = (value, locale) => (isSpanish(locale) ? value.es : value.en);

export {
    LessonText as default,
    forLocale,
    isSpanish
};
