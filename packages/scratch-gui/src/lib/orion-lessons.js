import decks from './libraries/decks/index.jsx';
import {forLocale} from './libraries/decks/orion/lesson-text.jsx';

// A lesson in progress is kept in this browser only: which lesson and step in localStorage,
// and the kid's project in IndexedDB. Either can be missing or refused (private windows, full disks),
// so every call here fails quietly and the editor carries on without it.
const PROGRESS_KEY = 'orion-game-studio:lesson-progress';
const DB_NAME = 'orion-game-studio';
const STORE = 'projects';
const PROJECT_KEY = 'lesson-project';

const readProgress = () => {
    try {
        const progress = JSON.parse(localStorage.getItem(PROGRESS_KEY));
        if (progress && decks[progress.deckId] && Number.isInteger(progress.step)) return progress;
    } catch (e) {
        log('readProgress', e);
    }
    return null;
};

const writeProgress = (deckId, step) => {
    try {
        localStorage.setItem(PROGRESS_KEY, JSON.stringify({deckId, step}));
    } catch (e) {
        log('writeProgress', e);
    }
};

const openDb = () => new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, 1);
    request.onupgradeneeded = () => request.result.createObjectStore(STORE);
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
});

const withStore = (mode, run) => openDb().then(db => new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, mode);
    const result = run(tx.objectStore(STORE));
    tx.oncomplete = () => {
        db.close();
        resolve(result && 'result' in result ? result.result : undefined);
    };
    tx.onerror = () => reject(tx.error);
}));

const saveProject = blob => withStore('readwrite', store => store.put(blob, PROJECT_KEY))
    .catch(e => log('saveProject', e));

const readProject = () => withStore('readonly', store => store.get(PROJECT_KEY))
    .catch(e => log('readProject', e));

const clearLesson = () => {
    try {
        localStorage.removeItem(PROGRESS_KEY);
    } catch (e) {
        log('clearLesson', e);
    }
    return withStore('readwrite', store => store.delete(PROJECT_KEY)).catch(e => log('clearLesson', e));
};

/**
 * Loads a lesson's starter project (its sprites and backdrops, with no code) into the editor.
 * @param {VirtualMachine} vm the editor's VM
 * @param {string} deckId the lesson
 * @param {string} locale the editor's language, which picks the starter with matching sprite names
 * @returns {Promise} resolves once the project is loaded
 */
const loadStarter = (vm, deckId, locale) => {
    const url = forLocale(decks[deckId].starter, locale);
    return fetch(url)
        .then(response => {
            if (!response.ok) throw new Error(`loadStarter: ${url} answered ${response.status}`);
            return response.arrayBuffer();
        })
        .then(buffer => vm.loadProject(buffer));
};

const log = (where, error) => {
    // eslint-disable-next-line no-console
    console.warn(`orion-lessons ${where}:`, error);
};

export {
    clearLesson,
    loadStarter,
    readProgress,
    readProject,
    saveProject,
    writeProgress
};
