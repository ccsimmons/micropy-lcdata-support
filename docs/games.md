# Video Game demos — LCData 0.3.0

Video Game is an autonomous attract-mode player, with **Select game** and
**Restart demo** in the shared library controls. There are no play inputs,
coin processing, audio or emulator dependencies. Scenes use original procedural
pixel drawings inspired by the named games, adapted to the 135×240 LCD; they do
not contain extracted ROMs or original game assets.

| Game | Initial deployment | Demo |
| --- | --- | --- |
| Pac-Man | Included | Clears connected random mazes, with pellets, chomping sprite and four ghosts; 120 seconds |
| Pitfall | Download | Harry runs, jumps and swings through randomized jungle screens with logs, pits and crocodiles; 120 seconds |
| Tetris | Download | Rotated tetromino placement AI, gravity, line clears and legal losing drops that reach the rim; 120 seconds |
| Pole Position | Download | Curving perspective road, passing rivals, rear-view car and final wreck; 120 seconds plus 10-second frozen wreck |

Each ends with `Game Over` and `Please deposit a quarter to continue`, wrapped
across lines. The message holds for ten seconds, then the selected demo restarts.
Timing counts active rendered time; leaving the module releases the scene.
Returning restarts the saved selection. Selecting/restarting immediately starts
from zero. A removed selection falls back to an available game; an empty library
shows Download games and never downloads/reseeds automatically.

## Endpoint and package contract

`downloadables/games/catalog.json` is an independent schema-1 package catalog. Game manifests
and Python live at `downloadables/games/<id>/<integer-version>/`. Games use the same bounded
trusted-executable package contract, checksums, target/core compatibility, staged
installer and offline registry as modules. They are not operating modes and do
not appear independently in the main selector. The Video Game module lives at
`modules/video_game/1/`; all five packages require the core 0.3.0.

A game entry exports `create(seed)`, returning a scene with `update(active_ms,
canvas)`. The player owns timing, lifecycle, end messages and the display clear.
The bounded canvas exposes clipped rect/line/dot/sprite drawing and native text.
Game code is trusted Python with full device privileges, just like modules.

Core provides the generic `context.library.catalog` metadata list and
`context.library.load(id)` verified loader. Both Character and Video Game declare
their library in their module manifest. The same controls and `/api/library`
endpoint support selection, discovery, install and removal. No game-specific core
service or HTTP route is required. Only Pac-Man is included in initial deployment;
other games require explicit installation. Removing the last game leaves an empty
library and does not download or reseed content.

Game package device storage is `data/content/games/<id>/<version>/`, using the
same package registry and staged installer as modules/themes. Repository content
is grouped under `downloadables/` to keep the root uncluttered. Artwork device
paths stay in place; this repository move does not migrate device folders.

## Validation and publication

Support validation and five simulation tests pass. Actual core validation passes
169 host tests, syntax checks, fixture package install/activate/render/unload checks,
and both target builds. All four host pixel previews were inspected. The applied
integration no longer needs a patch file; it has been removed.

No legacy Character API/context/path compatibility remains. Existing artwork
bytes/versions/schema and protected IDs are unchanged. Deploy core 0.3.0 and the
new Character v2 together. Support packages and matching app commit 37785d0 were pushed on 2026-12-13.
All 51 support catalogs/manifests/resources were verified over HTTPS. No device
test or firmware deployment was performed. Physical readability, frame rate,
heap and browser/device behavior remain unverified.
