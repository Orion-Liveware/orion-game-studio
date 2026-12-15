# Orion Game Studio

Orion Game Studio is a modified version of the [Scratch editor](https://github.com/scratchfoundation/scratch-editor),
made by Orion Liveware LLC for kids and teens. It is not affiliated with or endorsed by the Scratch Foundation.
Scratch is developed by the Scratch Foundation and its partners and affiliates. See https://scratchfoundation.org.

Licensed under the GNU AGPL v3 (scratch-blocks: Apache-2.0), like the code it is based on.

## Changes from Scratch

- Renamed to Orion Game Studio everywhere the editor names itself; new logo, favicon and menu-bar color.
- New default sprite (an original star character) in place of the Scratch Cat.
- Scratch Cat, Gobo, Pico, Nano, Giga and Tera removed from the sprite and costume libraries.
- Scratch's tutorials replaced by three original lessons (Star Catcher, Maze Escape, Sky Jumper) for ages 8–10 in English
  and Spanish, under a Lessons button. Each loads a starter project, shows step cards with block pictures, and keeps
  the kid's place and project in the browser. Source and generators in `orion-lessons/`.
- No accounts, sharing, community or backpack: projects save to and load from the user's computer.
- About page at `packages/scratch-gui/static/about.html` with credits, license and source link.
- micro:bit firmware is not bundled (the download host is not reachable from the build).

- A bridge for Orion's separate lesson tool: with `?embed=1`, the editor talks to an allowed parent page over
  postMessage and its own Lessons button steps aside. See `ORION-BRIDGE.md`.

## Build and deploy

```sh
npm ci
for p in scratch-blocks task-herder scratch-storage scratch-svg-renderer scratch-paint scratch-render scratch-vm; do
  NODE_ENV=production npm run build --workspace packages/$p
done
cd packages/scratch-gui && npm run build:orion
```

The site is `packages/scratch-gui/build/`, a static folder served by Cloudflare Pages at games.orionliveware.com.
