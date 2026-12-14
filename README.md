# LCData Support

Modules and their downloadable content for
[LCData](https://github.com/ccsimmons/micropy-lcdata).

## Content

### Modules

| Module | Version | Description |
| --- | --- | --- |
| [Birds](modules/birds/4/manifest.json) | 4 | Real bird photographs and facts; show one bird or cycle through installed birds |
| [Character](modules/character/2/manifest.json) | 2 | Animated characters with configurable captions |
| [City Skylines](modules/city_skylines/1/manifest.json) | 1 | Selectable animated city skylines with downloadable cities |
| [Christmas Tree](modules/christmas_tree/1/manifest.json) | 1 | Animated Christmas tree |
| [Fireplace](modules/fireplace/2/manifest.json) | 2 | Procedural fireplace animation |
| [Fishbowl](modules/fishbowl/2/manifest.json) | 2 | Animated fishbowl |
| [HAL](modules/hal/1/manifest.json) | 1 | Animated HAL eye |
| [Hourglass](modules/hourglass/2/manifest.json) | 2 | One-minute sand animation |
| [Moon Phase](modules/moon_phase/1/manifest.json) | 1 | Moon phase display |
| [Seasons](modules/seasons/2/manifest.json) | 2 | Spring, summer, fall and winter scenes |
| [Timer](modules/timer/1/manifest.json) | 1 | Configurable timer |
| [Video Game](modules/video_game/1/manifest.json) | 1 | Automated arcade-style demos |
| [Weather](modules/weather/1/manifest.json) | 1 | Weather display |

#### Birds content

[100 downloadable bird cards](downloadables/birds/catalog.json), each with an
80×80 photograph, name, habitat, food, nesting and conservation category. Bald Eagle, Eastern Bluebird and Northern Cardinal are protected defaults included
with the module. Install additional individual birds or download 1–99 random birds; Remove All clears installed birds.
Display one bird or cycle at a configured duration. The full collection contains
about 1.45 MB of package data, plus catalog and filesystem overhead.

Photo and data credits appear at the bottom of the Birds page and on the LCD.
See [Birds details](docs/birds.md) and [photo credits](downloadables/birds/CREDITS.md).
Requires LCData 0.5.1 or later.

#### Character content

[Downloadable characters](downloadables/characters/catalog.json): Santa, Rudolph,
Snowman, Felix, Snoopy, WALL-E and Pac-Man. Santa, Rudolph and Snowman are protected
starter artwork. Character artwork is data only.

#### City Skylines content

Atlanta, Chicago and NYC are protected defaults included with the module.
[LA, Paris and London](downloadables/cities/catalog.json) are downloadable and
removable. Animated landmarks include Atlanta's SkyView wheel and NYC's blinking
Empire State mast. See [City Skylines](docs/city-skylines.md). Requires LCData 0.5.0.

#### Hourglass and Timer content

[Amber theme](themes/amber/1/manifest.json): amber text on a dark background.

#### Video Game content

[Downloadable demos](downloadables/games/catalog.json): Pac-Man, Pitfall, Tetris
and Pole Position. Each runs for 120 seconds; Pole Position holds its final wreck
for ten seconds. Each then shows “Game Over” and “Please deposit a quarter to
continue” before repeating. These are original pixel adaptations for the LCD.
See [game details](docs/games.md).

HAL, Weather and Character are protected modules. Initial builds include these
three modules; additional modules and their content can be installed separately.
Removed optional modules stay removed after reboot.

## Catalog endpoints

Raw base: `https://raw.githubusercontent.com/ccsimmons/micropy-lcdata-support/main/`.

| Path | Purpose |
| --- | --- |
| `catalog.json` | Root category discovery and supported schemas |
| `modules/catalog.json` | Available modules |
| `downloadables/catalog.json` | Discovery index for module-owned content libraries |
| `downloadables/birds/catalog.json` | Birds module cards |
| `downloadables/characters/catalog.json` | Character module artwork |
| `downloadables/cities/catalog.json` | City Skylines module cities |
| `downloadables/games/catalog.json` | Video Game module demos |
| `themes/catalog.json` | Themes for supported modules |

Catalog file paths are relative to the repository root. Each module declares its
content library in its manifest; the app provides shared installation, selection
and removal controls.

## Development

Module packages live in `modules/<id>/<integer-version>/`, themes in
`themes/<id>/<integer-version>/`, and module-owned content in
`downloadables/<library-id>/`. Packages contain a manifest and declared files.
Published versions are immutable; changes require a higher version.

Module Python is trusted executable code. Publish only reviewed source, validate
paths and checksums, and keep credentials out of packages.

Read [content contracts and security](docs/content.md),
[module API](docs/module-api.md) and [publishing](docs/publishing.md). Run:

```sh
python3 tools/make_catalog.py
python3 tools/make_packages.py
python3 tools/validate.py
```

Catalog generation is deterministic. CI performs read-only validation of schemas,
paths, checksums and immutable releases. Host checks do not establish hardware
behavior.

Character likenesses may involve third-party rights; this repository does not
assert ownership of them. Bird photo licenses and attribution accompany each card.

### Fire

Download or update Fire (package ID `fireplace`, v4), then choose Fire, Fireplace
or Match on its controls page. Match burns for 15 seconds of active animation
with a rising smoke plume that thickens as it burns out. Smoke fades over the
next six seconds; the match stays spent until Strike match is pressed or the
scene is selected again.
The selected scene and existing COZY caption are preserved across restarts.

Module authors: see [device memory qualification](docs/memory-testing.md) before
changing a package's supported devices.
