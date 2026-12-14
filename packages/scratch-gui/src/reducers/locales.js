import {isRtl} from 'scratch-l10n';
import scratchEditorMessages from 'scratch-l10n/locales/editor-msgs';

// Orion Game Studio is a modified version of Scratch and must not use the Scratch name for itself.
// Every translated message that names the editor is rewritten to use this product's name.
// "Scratch Link" stays: it names the separate helper app that hardware extensions need.
const PRODUCT_NAME = 'Orion Game Studio';
const rebrandMessages = messagesByLocale => {
    const result = {};
    for (const [locale, messages] of Object.entries(messagesByLocale)) {
        const rebranded = {};
        for (const [id, text] of Object.entries(messages)) {
            rebranded[id] = typeof text === 'string' ? text.replace(/Scratch(?! Link)/g, PRODUCT_NAME) : text;
        }
        result[locale] = rebranded;
    }
    return result;
};
const editorMessages = rebrandMessages(scratchEditorMessages);

const UPDATE_LOCALES = 'scratch-gui/locales/UPDATE_LOCALES';
const SELECT_LOCALE = 'scratch-gui/locales/SELECT_LOCALE';

const initialState = {
    isRtl: false,
    locale: 'en',
    messagesByLocale: editorMessages,
    messages: editorMessages.en
};

const reducer = function (state, action) {
    if (typeof state === 'undefined') state = initialState;
    switch (action.type) {
    case SELECT_LOCALE:
        return Object.assign({}, state, {
            isRtl: isRtl(action.locale),
            locale: action.locale,
            messagesByLocale: state.messagesByLocale,
            messages: state.messagesByLocale[action.locale]
        });
    case UPDATE_LOCALES:
        return Object.assign({}, state, {
            isRtl: state.isRtl,
            locale: state.locale,
            messagesByLocale: rebrandMessages(action.messagesByLocale),
            messages: rebrandMessages(action.messagesByLocale)[state.locale]
        });
    default:
        return state;
    }
};

const selectLocale = function (locale) {
    return {
        type: SELECT_LOCALE,
        locale: locale
    };
};

const setLocales = function (localesMessages) {
    return {
        type: UPDATE_LOCALES,
        messagesByLocale: localesMessages
    };
};
const initLocale = function (currentState, locale) {
    if (Object.prototype.hasOwnProperty.call(currentState.messagesByLocale, locale)) {
        return Object.assign(
            {},
            currentState,
            {
                isRtl: isRtl(locale),
                locale: locale,
                messagesByLocale: currentState.messagesByLocale,
                messages: currentState.messagesByLocale[locale]
            }
        );
    }
    // don't change locale if it's not in the current messages
    return currentState;
};
export {
    reducer as default,
    initialState as localesInitialState,
    initLocale,
    selectLocale,
    setLocales
};
