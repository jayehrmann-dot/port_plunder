# Port Plunder

Pirates are raiding the harbor and you have a small boat, a cannon and a clock.
Scoop up the treasure chests bobbing in the bay, dodge cannonballs and burning
wreckage, and make it through the fort's doorway before the harbor gates swing
shut. The catch: **every cannon shot kicks your boat backward**, away from the
fort. Atari 2600 looks, single-screen action, inside your terminal.

For a GitHub README, wrap the image in a `<p align="center">` tag:

```html
<p align="center">
  <img width="445" height="370" alt="port_plunder" src="https://github.com/user-attachments/assets/2914b6bb-e8fd-41b6-a8f7-336f7feb1f48" />
</p>
```

```bash
./play.sh
```

or `python3 -m portplunder` from this folder. Add `--sound` for a terminal bell
on shots, loot and hits. Needs Python 3 (ships with macOS) and a terminal at
least 64 columns by 24 rows. A 256-colour terminal gives the full palette;
8-colour terminals still work.

## Controls

| Key | Action |
| --- | --- |
| ARROWS, WASD | steer; the boat faces the way you last steered |
| SPACE, F | fire the cannon forward (and get kicked backward) |
| P | pause |
| ? | in-game briefing |
| M | toggle the terminal bell |
| Q, ESC | quit (asks first) |

Steering leans on your OS key-repeat rate: hold a direction to keep sailing,
tap it to nudge.

## The game

- **The boat** is the yellow sprite that starts on the left. It can sail
  in four directions and fire in the direction it faces. Each shot shoves it
  the opposite way for a few cells, so firing at the fort (right) pushes you
  toward the dock you started from. Two shots can be in flight at once.
- **Chests** (`[$]`) are the gold treasure. Sail over one to take it. Each is
  worth 100, but only when you bank it at the fort.
- **The fort** is the brick wall on the right. Its doorway is open at first
  and closes from the top and bottom as the **GATE** bar in the HUD drains.
  Sail into the doorway with enough loot and the harbor is cleared. The fort
  asks for a minimum number of chests (the `LOOT n/needed` counter turns green
  when you have enough); extras are bonus score. Gate closes with you still
  outside and you lose a boat.
- **Pirate ships** (`▟█▙`) patrol the top and bottom edges, flash white, then
  fire a cannonball aimed at you. Ram one and you lose a boat. Shoot one for 50
  and it's out for a few seconds.
- **Burning wreckage** (`▓▒▓` with flames) drifts across the bay from the fort
  side. Touching it sinks you. Shoot it for 10.
- **Cannonballs** (`●`) fly straight at where you were. Shoot them for 5.
- **Losing a boat** (hit, rammed or gates closed) drops everything you were
  carrying: the chests reappear, but the clock keeps running. You start with
  three boats, get a spare every second harbor (up to five), and have two
  seconds of blinking invulnerability when you respawn.
- **Scoring**: 100 per chest banked, plus 10 per second left on the gate clock
  and 100 times the harbor number. Each harbor adds a pirate ship (up to three),
  faster cannonballs and wreckage, more chests, a bigger quota and a shorter
  clock. The high score is saved in `highscore.json` next to this file.

## Tips

- Shoot sideways or up and down to clear a path without losing ground toward
  the fort. Firing forward is a trade: the shot clears the lane, the recoil
  gives back some of your progress.
- Cannonballs are slower than your boat. Keep moving and they miss.
- The doorway starts wide and narrows to a few rows. Don't wait until the
  last seconds to head for it.
- The start dock on the left is safe: wreckage leaves the screen before it
  gets there and pirates stay out of range.
