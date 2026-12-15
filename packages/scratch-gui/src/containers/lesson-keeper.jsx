import PropTypes from 'prop-types';
import React from 'react';
import {connect} from 'react-redux';
import queryString from 'query-string';
import VM from '@scratch/scratch-vm';

import decks from '../lib/libraries/decks/index.jsx';
import LessonText from '../lib/libraries/decks/orion/lesson-text.jsx';
import {detectTutorialId} from '../lib/tutorial-from-url';
import {getIsShowingProject} from '../reducers/project-state';
import {activateDeck, nextStep} from '../reducers/cards';
import {openTipsLibrary} from '../reducers/modals';
import {clearLesson, loadStarter, readProgress, readProject, saveProject, writeProgress} from '../lib/orion-lessons';

import styles from './lesson-keeper.css';

const SAVE_EVERY_MS = 10000;

/**
 * Walks kids into the lessons and keeps their place: when the editor opens it offers the lesson in
 * progress, or the lesson list, and while a lesson is open it saves the step and the project in this
 * browser. A link with ?tutorial=<lesson> starts that lesson from its starter project.
 */
class LessonKeeper extends React.Component {
    constructor (props) {
        super(props);
        this.state = {resume: null};
        this.started = false;
        this.dirty = false;
        this.handleProjectChanged = this.handleProjectChanged.bind(this);
        this.handleKeepBuilding = this.handleKeepBuilding.bind(this);
        this.handleStartOver = this.handleStartOver.bind(this);
        this.handlePageHide = this.handlePageHide.bind(this);
    }
    componentDidMount () {
        this.props.vm.on('PROJECT_CHANGED', this.handleProjectChanged);
        window.addEventListener('pagehide', this.handlePageHide);
        this.timer = setInterval(() => this.saveIfChanged(), SAVE_EVERY_MS);
        if (this.props.isShowingProject) this.start();
    }
    componentDidUpdate (prevProps) {
        if (this.props.isShowingProject && !prevProps.isShowingProject) this.start();
        const {activeDeckId, step} = this.props;
        if (this.started && activeDeckId && decks[activeDeckId] &&
            (activeDeckId !== prevProps.activeDeckId || step !== prevProps.step)) {
            writeProgress(activeDeckId, step);
            if (activeDeckId !== prevProps.activeDeckId) this.dirty = true;
        }
    }
    componentWillUnmount () {
        this.props.vm.off('PROJECT_CHANGED', this.handleProjectChanged);
        window.removeEventListener('pagehide', this.handlePageHide);
        clearInterval(this.timer);
    }
    start () {
        if (this.started) return;
        this.started = true;
        const fromUrl = detectTutorialId(queryString.parse(location.search));
        if (fromUrl && decks[fromUrl]) {
            clearLesson();
            loadStarter(this.props.vm, fromUrl, this.props.locale)
                .then(() => {
                    if (this.props.activeDeckId !== fromUrl) this.props.onActivateDeck(fromUrl);
                    writeProgress(fromUrl, 0);
                    this.dirty = true;
                });
            return;
        }
        const progress = readProgress();
        if (!progress) {
            this.props.onOpenLessons();
            return;
        }
        readProject().then(project => {
            if (project) this.setState({resume: {...progress, project}});
            else this.props.onOpenLessons();
        });
    }
    handleProjectChanged () {
        this.dirty = true;
    }
    handlePageHide () {
        this.saveIfChanged();
    }
    saveIfChanged () {
        if (!this.dirty || !this.props.activeDeckId || this.state.resume) return;
        this.dirty = false;
        this.props.vm.saveProjectSb3().then(saveProject);
    }
    handleKeepBuilding () {
        const {deckId, step, project} = this.state.resume;
        this.setState({resume: null});
        project.arrayBuffer()
            .then(buffer => this.props.vm.loadProject(buffer))
            .then(() => {
                this.props.onActivateDeck(deckId);
                for (let i = 0; i < Math.min(step, decks[deckId].steps.length - 1); i++) this.props.onNextStep();
            });
    }
    handleStartOver () {
        this.setState({resume: null});
        clearLesson();
        this.props.onOpenLessons();
    }
    render () {
        if (!this.state.resume) return null;
        const deck = decks[this.state.resume.deckId];
        return (
            <div className={styles.overlay}>
                <div
                    aria-labelledby="lesson-keeper-title"
                    className={styles.card}
                    role="dialog"
                >
                    <img
                        alt=""
                        className={styles.thumb}
                        src={deck.img}
                    />
                    <h2
                        className={styles.title}
                        id="lesson-keeper-title"
                    >
                        <LessonText
                            en="Welcome back!"
                            es="¡Hola de nuevo!"
                        />
                    </h2>
                    <p className={styles.text}>
                        <LessonText
                            en="Do you want to keep building your game?"
                            es="¿Quieres seguir construyendo tu juego?"
                        />
                        <br />
                        <strong>{deck.name}</strong>
                    </p>
                    <div className={styles.buttons}>
                        <button
                            className={styles.secondary}
                            onClick={this.handleStartOver}
                        >
                            <LessonText
                                en="Start over"
                                es="Empezar de nuevo"
                            />
                        </button>
                        <button
                            autoFocus
                            className={styles.primary}
                            onClick={this.handleKeepBuilding}
                        >
                            <LessonText
                                en="Keep building"
                                es="Seguir construyendo"
                            />
                        </button>
                    </div>
                </div>
            </div>
        );
    }
}

LessonKeeper.propTypes = {
    activeDeckId: PropTypes.string,
    isShowingProject: PropTypes.bool,
    locale: PropTypes.string.isRequired,
    onActivateDeck: PropTypes.func.isRequired,
    onNextStep: PropTypes.func.isRequired,
    onOpenLessons: PropTypes.func.isRequired,
    step: PropTypes.number,
    vm: PropTypes.instanceOf(VM).isRequired
};

const mapStateToProps = state => ({
    activeDeckId: state.scratchGui.cards.activeDeckId,
    isShowingProject: getIsShowingProject(state.scratchGui.projectState.loadingState),
    locale: state.locales.locale,
    step: state.scratchGui.cards.step,
    vm: state.scratchGui.vm
});

const mapDispatchToProps = dispatch => ({
    onActivateDeck: id => dispatch(activateDeck(id)),
    onNextStep: () => dispatch(nextStep()),
    onOpenLessons: () => dispatch(openTipsLibrary())
});

export default connect(mapStateToProps, mapDispatchToProps)(LessonKeeper);
