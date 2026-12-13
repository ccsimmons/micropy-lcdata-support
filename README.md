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
| `characters/catalog.json` | Existing schema-1 character metadata/checksums |
| `modules/catalog.json` | Independently revised module catalog |
| `themes/catalog.json` | Independently revised theme catalog |

Character catalog `file` values stay repository-root-relative
`characters/<id>.json`, not relative to the category directory. The new client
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
| Module | character | 1 | Character mode |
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
keeps its independent `characters/catalog.json` endpoint. See
[package storage, lifecycle and deployment](docs/content.md).

The user approved publication of core 0.2.0 and all ten module packages on
2026-12-13. Deploy the corresponding core build to use these package versions.
