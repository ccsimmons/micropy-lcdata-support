# LCData Support

Versioned characters, operating-mode packages and declarative themes for
[LCData](https://github.com/ccsimmons/micropy-lcdata).

Local checkout: `/Users/csimmons/repos/micropy-lcdata-support`. Git history is
preserved from micropy-lcdata-characters. The existing GitHub repository is now
[ccsimmons/micropy-lcdata-support](https://github.com/ccsimmons/micropy-lcdata-support).
The user approved the rename and publication on 2026-12-13. Update old deployed
clients for the new category endpoints; installed characters continue working offline.

## Endpoints

Raw base: `https://raw.githubusercontent.com/ccsimmons/micropy-lcdata-support/main/`.

| Path | Purpose |
| --- | --- |
| `catalog.json` | Category discovery, root revision and supported schema versions |
| `downloadables/characters/catalog.json` | Existing schema-1 character metadata/checksums |
| `modules/catalog.json` | Independently revised module catalog |
| `themes/catalog.json` | Independently revised theme catalog |
| `downloadables/catalog.json` | Discovery index for module-owned content libraries |
| `downloadables/games/catalog.json` | Downloadable demo packages |

Character catalog `file` values stay repository-root-relative
`downloadables/characters/<id>.json`, not relative to the category directory. The new client
resolves these paths explicitly. Character schema, artwork, versions and protected
IDs do not change. A previously downloaded character contains no repository URL.
Device paths stay `data/characters/builtin/` and `data/characters/downloaded/`.

## Content

| Category | ID | Version | Behavior |
| --- | --- | --- | --- |
| Character | santa | 1 | Laughing Santa; protected starter |
| Character | rudolph | 1 | Stationary upward-right galloping flight; protected starter |
| Character | snowman | 1 | Derby, waistcoat, bob/blink; protected starter |
| Character | felix | 2 | White-gloved wave, blink and tail swish |
| Character | snoopy | 2 | Seated floppy-ear dog, wave and blink |
| Character | wall_e | 1 | Binocular eyes and gripper wave |
| Character | pacman | 1 | Chomping mouth and blue ghost |
| Module | hourglass | 2 | Full one-minute sand animation |
| Module | fireplace | 2 | Full procedural fireplace animation |
| Module | character | 2 | Character mode |
| Module | christmas_tree | 1 | Christmas Tree mode |
| Module | fishbowl | 1 | Fishbowl mode |
| Module | hal | 1 | HAL mode |
| Module | moon_phase | 1 | Moon Phase mode |
| Module | seasons | 1 | Seasons mode |
| Module | timer | 1 | Timer mode |
| Module | weather | 1 | Weather mode |
| Theme | amber | 1 | Amber text/dark background for Hourglass and Timer |

All character defaults remain scrolling HELLO WORLD!. Artwork is data only;
module packages contain trusted executable Python. All ten mode implementations now live in packages. HAL, Weather and Character
are non-removable by policy but use the same package storage. Legacy Hourglass/
Fireplace v1 adapters remain only for older clients; v2 contains the full scenes.

## Layout and development

`modules/<id>/<integer-version>/` and `themes/<id>/<integer-version>/` each contain
`manifest.json` and declared files. Keep old version directories for installed
clients/rollback. No archive extraction or external package manager is needed.

Read [content contracts and security](docs/content.md),
[module API](docs/module-api.md), [publishing](docs/publishing.md) and
[status](docs/status.md). Run:

```sh
python3 tools/make_catalog.py
python3 tools/make_packages.py
python3 tools/validate.py
```

Generation is deterministic; module/theme catalog revisions increment when their
latest entries change. Character schema remains 1 and each artwork has its own
integer version. Root/category schema versions describe formats, not content
revisions. Immutable package files are checked against Git HEAD and catalog hashes.
CI performs read-only validation. Publishing requires separate approval.

No credentials belong here. Character likenesses may involve third-party rights;
this repository does not assert ownership of them. Host validation does not prove
physical display/network behavior.

## All operating modes are packages — LCData 0.2.0

All ten modes now have complete packages in LCData Support; Hourglass/Fireplace v2
replace the old core-renderer adapters. HAL, Weather and Character are the only
non-removable built-ins, enforced by ID policy. They use the same
`data/content/modules/<id>/<version>/` storage/registry as every other module.

Content → Modules supports Uninstall for the other seven. Uninstalled modules
leave the selector and stay removed after reboot; reinstall uses the catalog.
Initial builds include all ten to preserve the existing setup. Character artwork
keeps its independent `downloadables/characters/catalog.json` endpoint. See
[package storage, lifecycle and deployment](docs/content.md).

The user approved publication of core 0.2.0 and all ten module packages on
2026-12-13. Deploy the corresponding core build to use these package versions.

## Module content libraries — LCData 0.3.0

Module code stays in `modules/`. Downloadable content is grouped under
`downloadables/<library-id>/`, with its own catalog and a shared discovery index
at `downloadables/catalog.json`. Character v2 and Video Game v1 declare libraries
in their package manifests. Core supplies one library interface and one set of
selection/install/remove controls; new library IDs do not require core routes.

Video Game includes Pac-Man initially. Pitfall, Tetris and Pole Position are
optional demo downloads. Each runs for 120 seconds; Pole Position holds its
wreck for ten seconds. Each then shows Game Over / Please deposit a quarter to
continue for ten seconds before repeating. These are original pixel adaptations
for the LCD and have no play controls. See [game details](docs/games.md).

The matching app integration and both builds are complete locally. Old Character
HTTP APIs, context aliases and catalog-path compatibility have been removed.
Character artwork bytes, versions and schema remain unchanged; device artwork
storage and saved caption paths remain in place. Deploy core 0.3.0 with Character
v2. Host checks passed. The user authorized publication on 2026-12-13; device
validation remains pending.

## Birds — local 0.4.0 feature

Added optional Birds and 100 real-photo cards under `downloadables/birds/`.
Select one bird or cycle installed birds at a configured duration; download
1–99 random uninstalled birds or Remove All. Photo and data credits appear at
the bottom of the Birds page and LCD card. The collection is about 1.45 MB of
package data plus metadata/filesystem overhead. See [Birds](docs/birds.md) and
[photo credits](downloadables/birds/CREDITS.md). Shared infrastructure supports
larger JSON libraries and verified image resources. All card tests, 186 app tests,
package integration and both builds pass. Publication is authorized; device validation remains pending. Initial builds
retain only protected starter content.
