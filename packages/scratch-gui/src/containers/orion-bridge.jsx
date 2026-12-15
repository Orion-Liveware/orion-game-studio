import PropTypes from 'prop-types';
import React from 'react';
import {connect} from 'react-redux';
import VM from '@scratch/scratch-vm';

import {isAllowedOrigin, isEmbedded} from '../lib/orion-embed';

const VERSION = 1;
const CHANGE_DELAY_MS = 400;
const CATEGORIES = ['motion', 'looks', 'sound', 'events', 'control', 'sensing', 'operators', 'variables', 'myBlocks'];

/**
 * The bridge between the editor and Orion's lesson tool, which shows the editor in an iframe.
 * Messages are `{orion: 'bridge', ...}` objects (protocol in ORION-BRIDGE.md):
 * - the tool sends `{id, cmd, args}` and gets back `{re: id, ok, result}` or `{re: id, ok: false, error}`;
 * - the editor sends events `{event, data}`: `ready` (to any parent, before the handshake), then
 *   `projectChanged`, `spriteSelected`, `runStarted` and `runStopped` to the tool that said `hello`.
 * Only pages whose origin passes isAllowedOrigin can use it, and it only runs with ?embed=1.
 */
class OrionBridge extends React.Component {
    constructor (props) {
        super(props);
        this.origin = null;
        this.changeTimer = null;
        this.handleMessage = this.handleMessage.bind(this);
        this.handleProjectChanged = this.handleProjectChanged.bind(this);
        this.handleTargetsUpdate = this.handleTargetsUpdate.bind(this);
        this.handleRunStart = () => this.emit('runStarted');
        this.handleRunStop = () => this.emit('runStopped');
        this.lastSprite = null;
    }
    componentDidMount () {
        if (!isEmbedded()) return;
        window.addEventListener('message', this.handleMessage);
        const vm = this.props.vm;
        vm.on('PROJECT_CHANGED', this.handleProjectChanged);
        vm.on('targetsUpdate', this.handleTargetsUpdate);
        vm.on('PROJECT_RUN_START', this.handleRunStart);
        vm.on('PROJECT_RUN_STOP', this.handleRunStop);
        // Nothing private yet: this only tells the parent page that it can say hello
        window.parent.postMessage({orion: 'bridge', event: 'ready', data: {version: VERSION}}, '*');
    }
    componentWillUnmount () {
        if (!isEmbedded()) return;
        window.removeEventListener('message', this.handleMessage);
        const vm = this.props.vm;
        vm.off('PROJECT_CHANGED', this.handleProjectChanged);
        vm.off('targetsUpdate', this.handleTargetsUpdate);
        vm.off('PROJECT_RUN_START', this.handleRunStart);
        vm.off('PROJECT_RUN_STOP', this.handleRunStop);
        clearTimeout(this.changeTimer);
    }
    emit (event, data) {
        if (!this.origin) return;
        window.parent.postMessage({orion: 'bridge', event, data}, this.origin);
    }
    reply (origin, id, result, error) {
        window.parent.postMessage(error ?
            {orion: 'bridge', re: id, ok: false, error: String(error.message || error)} :
            {orion: 'bridge', re: id, ok: true, result}, origin);
    }
    handleMessage (e) {
        const msg = e.data;
        if (e.source !== window.parent || !msg || msg.orion !== 'bridge' || !msg.cmd) return;
        if (!isAllowedOrigin(e.origin)) {
            // eslint-disable-next-line no-console
            console.warn('orion-bridge: ignored a command from an origin that is not allowed:', e.origin);
            return;
        }
        if (msg.cmd === 'hello') this.origin = e.origin;
        if (e.origin !== this.origin) return;
        Promise.resolve()
            .then(() => this.run(msg.cmd, msg.args || {}))
            .then(result => this.reply(e.origin, msg.id, result), error => this.reply(e.origin, msg.id, null, error));
    }
    run (cmd, args) {
        const vm = this.props.vm;
        switch (cmd) {
        case 'hello':
            return {version: VERSION, locale: this.props.locale, sprites: this.spriteNames()};
        case 'getProject':
            return JSON.parse(vm.toJSON());
        case 'getState':
            return this.snapshot();
        case 'loadProject':
            return this.loadProject(args);
        case 'selectSprite': {
            const target = args.name === 'Stage' ? vm.runtime.getTargetForStage() :
                vm.runtime.getSpriteTargetByName(args.name);
            if (!target) throw new Error(`No sprite called ${args.name}`);
            vm.setEditingTarget(target.id);
            return null;
        }
        case 'showCategory': {
            if (!CATEGORIES.includes(args.id)) throw new Error(`Unknown block category ${args.id}`);
            const ScratchBlocks = require('@scratch/scratch-blocks');
            const toolbox = ScratchBlocks.getMainWorkspace().getToolbox();
            toolbox.setSelectedItem(toolbox.getToolboxItemById(args.id));
            return null;
        }
        case 'greenFlag':
            vm.greenFlag();
            return null;
        case 'stop':
            vm.stopAll();
            return null;
        default:
            throw new Error(`Unknown command ${cmd}`);
        }
    }
    loadProject ({url, data}) {
        let load;
        if (data instanceof ArrayBuffer) {
            load = Promise.resolve(data);
        } else if (typeof url === 'string') {
            // Only this site's own files, such as the lesson starters in static/lessons
            const resolved = new URL(url, location.href);
            if (resolved.origin !== location.origin) throw new Error('loadProject only loads files from this site');
            load = fetch(resolved).then(r => {
                if (!r.ok) throw new Error(`${url} answered ${r.status}`);
                return r.arrayBuffer();
            });
        } else {
            throw new Error('loadProject needs a url or data');
        }
        return load.then(buffer => this.props.vm.loadProject(buffer)).then(() => this.spriteNames());
    }
    spriteNames () {
        return this.props.vm.runtime.targets.filter(t => t.isOriginal && !t.isStage).map(t => t.getName());
    }
    snapshot () {
        const runtime = this.props.vm.runtime;
        const stage = runtime.getTargetForStage();
        const variables = {};
        if (stage) Object.values(stage.variables).forEach(v => {
            if (v.type === '') variables[v.name] = v.value;
        });
        return {
            running: runtime.threads.some(t => t.status !== 4),
            backdrop: stage ? stage.getCostumes()[stage.currentCostume].name : null,
            variables,
            sprites: runtime.targets.filter(t => t.isOriginal && !t.isStage).map(t => ({
                name: t.getName(), x: t.x, y: t.y, visible: t.visible, size: t.size,
                costume: t.getCostumes()[t.currentCostume].name
            }))
        };
    }
    handleProjectChanged () {
        clearTimeout(this.changeTimer);
        this.changeTimer = setTimeout(() => this.emit('projectChanged'), CHANGE_DELAY_MS);
    }
    handleTargetsUpdate () {
        const target = this.props.vm.editingTarget;
        const name = target ? target.getName() : null;
        if (name !== this.lastSprite) {
            this.lastSprite = name;
            this.emit('spriteSelected', {name});
        }
    }
    render () {
        return null;
    }
}

OrionBridge.propTypes = {
    locale: PropTypes.string.isRequired,
    vm: PropTypes.instanceOf(VM).isRequired
};

const mapStateToProps = state => ({
    locale: state.locales.locale,
    vm: state.scratchGui.vm
});

export default connect(mapStateToProps)(OrionBridge);
