# SPACE GUARDIAN

A polished, keyboard-first arcade space shooter built with Python and Pygame. Pilot a defense fighter, clear escalating enemy waves, collect upgrades, and chase a locally saved high score.

## Features

- Smooth eight-direction movement and responsive blaster fire
- Three enemy classes: fast scouts, weaving ships, and armored tanks
- Wave progression, escalating spawn pressure and enemy speed
- Four collectible upgrades: health, rapid fire, shield, and an extra life
- Health, lives, score, local personal best, pause/resume, and restart flow
- Animated starfield, hit flashes, particle bursts, and synthesized sound effects
- Main menu, instructions, high-score page, pause overlay, and game-over screen
- Procedural vector-like graphics; no external art or audio assets required

## Requirements and installation

Python 3.10 or newer is recommended. From this folder:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python main.py
```

If your system has multiple Python installations, use the Python executable associated with the environment where Pygame was installed. The game opens a 960 x 640 window.

## Controls

| Input | Action |
| --- | --- |
| WASD or arrow keys | Move in all directions |
| Space | Shoot (hold for continuous fire) |
| Escape | Pause/resume; return from secondary screens |
| Enter | Start, resume, or restart |
| Mouse click | Choose menu actions and restart |

Collect colored power-up rings by flying through them. A health bar and remaining lives appear at the top/bottom of the playfield. The personal best is stored in `highscore.json` in the working directory.

## Tests

Run the standard-library unit tests:

```bash
python -m unittest discover -s tests -v
```

Tests cover score awards, circle collision boundaries, and health damage/healing clamps.

## Architecture

```text
main.py                   Application entry point
space_guardian/
  game.py                 Screen state machine, loop, input, HUD, drawing
  entities.py             Player, enemies, bullets and power-ups
  effects.py               Starfield, particles and procedural sound bank
  logic.py                 Pure collision, scoring and health rules
  settings.py              Display, colors and balance constants
  storage.py               Defensive local high-score persistence
tests/test_logic.py        Focused unit tests
```

Gameplay rules that do not need Pygame live in `logic.py`, keeping core behavior independently testable. The screen controller owns sprite groups and connects entities, effects, persistence, and presentation. Audio initialization is optional; the game remains playable if the mixer cannot start.

## License

No license has been selected. Add a license file before redistributing the project under specific reuse terms.

