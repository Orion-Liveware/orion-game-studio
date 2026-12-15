# Orion Game Studio lessons

Source for the three step-by-step lessons (Star Catcher, Maze Escape, Sky Jumper), ages 8–10, in English and Spanish.

- `lessons.py`: every card's text and the blocks each step adds, in scratchblocks syntax.
- `art.py`: the original sprites, backdrops and maze (writes `art/` and `maze.json`).
- `build_projects.py`: starter projects (art, no code) and finished projects (all the code) as .sb3.
- `playtest.py`: plays the finished games with a bot in a headless browser (needs a page that loads scratch-vm and scratch-render, see the script).
- `render_blocks.py`: renders each step's blocks to PNG with scratchblocks (MIT), translated to Spanish.
- `thumbs.py`: lesson thumbnails and the "try it" picture.
- `gen_gui.py`: copies the pictures and starter projects into scratch-gui and writes `src/lib/libraries/decks/orion/lessons.jsx`.

Order: `npm install`, then `python3 art.py && python3 build_projects.py && python3 render_blocks.py && python3 thumbs.py && python3 gen_gui.py`.
