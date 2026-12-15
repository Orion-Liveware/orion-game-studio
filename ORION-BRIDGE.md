# Orion Game Studio bridge

Orion's lesson tool shows the editor in an iframe and drives it with `postMessage`. The bridge is in
`packages/scratch-gui/src/containers/orion-bridge.jsx`.

## Turning it on

- Load the editor with `?embed=1` (add `&locale=es` for Spanish), for example
  `https://games.orionliveware.com/?embed=1`. In embed mode the editor's own Lessons button and lesson keeper are
  off: the tool owns the lessons.
- Only pages from these origins can use it: `https://videogames.orionliveware.com`, `https://orion-learn-to-make-video-games.pages.dev`
  and its preview subdomains, and `http://localhost` / `http://127.0.0.1` on any port. Change the list in
  `packages/scratch-gui/src/lib/orion-embed.js`.

## Messages

Every message is an object with `orion: 'bridge'`.

1. The editor posts `{event: 'ready', data: {version}}` to its parent once it has loaded.
2. The tool sends `{id, cmd: 'hello'}`. From then on the editor answers and sends events only to that origin.
3. Commands: `{orion: 'bridge', id, cmd, args}`. Answers: `{orion: 'bridge', re: id, ok: true, result}` or
   `{..., ok: false, error}`.

| Command | Args | Result |
| --- | --- | --- |
| `hello` | | `{version, locale, sprites}` |
| `getProject` | | the project as Scratch 3 project.json (targets, blocks, variables) |
| `getState` | | `{running, backdrop, variables: {name: value}, sprites: [{name, x, y, visible, size, costume}]}` |
| `loadProject` | `{url}` (a file on the editor's own site, such as `static/lessons/star-catcher.en.sb3`) or `{data: ArrayBuffer}` | sprite names |
| `selectSprite` | `{name}` (`'Stage'` for the stage) | |
| `showCategory` | `{id}`: motion, looks, sound, events, control, sensing, operators, variables, myBlocks | |
| `greenFlag` / `stop` | | |

| Event | Data | When |
| --- | --- | --- |
| `ready` | `{version}` | the editor has loaded (sent before `hello`) |
| `projectChanged` | | blocks, sprites or costumes changed (debounced 400 ms) |
| `spriteSelected` | `{name}` | the kid picked another sprite |
| `runStarted` / `runStopped` | | the project started or stopped running |
