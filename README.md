# LCData Characters

Data-only animated pixel characters for [LCData](https://github.com/ccsimmons/micropy-lcdata), a programmable desktop display powered by MicroPython. The current application target is Raspberry Pi Pico 2 W with an Adafruit Newxie 135 × 240 display.

## Starter characters

| ID | Character | Version | Animation |
| --- | --- | --- | --- |
| `santa` | Santa | 1 | Laughing mouth and head bob |
| `rudolph` | Rudolph | 1 | Stationary upward-right flight, four galloping poses and a pulsing nose |
| `snowman` | Snowman | 1 | Burl Ives/Sam-inspired derby, green waistcoat, bow tie, bob and blink |

All default to uppercase scrolling **HELLO WORLD!**. These three are bundled with the app and protected from deletion on the Pico. Downloaded updates can override their artwork, but bundled copies remain available if an override is missing or invalid. Other downloaded characters can be deleted. This repository is the editable artwork source; the application contains a versioned offline copy.

## Additional characters

| ID | Character | Version | Animation |
| --- | --- | --- | --- |
| `felix` | Felix the Cat | 2 | White-gloved hand wave, blink and curled-tail swish |
| `snoopy` | Snoopy | 1 | Dancing feet, swinging paws and blink |
| `wall_e` | WALL-E | 1 | Binocular-eye tilt, blink and gripper wave |
| `pacman` | Pac-Man | 1 | Chomping mouth with a blue ghost gliding underneath |

Felix is a removable/downloadable extra, not a protected built-in. His 36×56 black-and-white sprite uses a warm gray background and four frames at up to 3× integer scale, leaving the caption strip clear. The raised hand has a larger white glove, separated finger shapes and palm creases for readability against the black arm. Default caption is scrolling HELLO WORLD!; an existing shared Character caption stays unchanged. The artwork follows the approved retro pixel concept, simplified to the display's palette-indexed format. Actual Pico appearance is pending confirmation.

## Repository

- `catalog.json` — character names, relative file paths and SHA-256 checksums.
- `characters/*.json` — palettes, pixel frames, animation timing and caption defaults.
- `tools/character_data.py` — format validation shared with the application.
- `tools/make_catalog.py` — validates files and rebuilds catalog checksums.

There is no executable character code downloaded by the Pico. The Python tools run on your Mac only.

## Editing and adding a character

1. Edit a JSON file in `characters/`, or copy one to a new lowercase ID such as `penguin.json` and change `id` and `name`.
2. Keep every row exactly `width` characters long and each frame exactly `height` rows. Each pixel character must be in `palette`; the background key is transparent over the selected background fill.
3. Run `python3 tools/make_catalog.py` from this repository.
4. Inspect the animation/pixel art and review the resulting diff before publishing.
5. Commit locally. Push to a public GitHub repository only when explicitly authorized.

The public repository is [ccsimmons/micropy-lcdata-characters](https://github.com/ccsimmons/micropy-lcdata-characters), on branch `main`. The app uses this raw catalog URL:

`https://raw.githubusercontent.com/ccsimmons/micropy-lcdata-characters/main/catalog.json`

The root catalog and `characters/` paths must remain intact. If your owner/repo/branch differs, update `CHARACTER_CATALOG_URL` in the Pico app's config.py and redeploy it.

## JSON format, schema 1

Characters use these fields; version is optional only for legacy schema-1 files (defaults to 1):

| Field | Meaning |
| --- | --- |
| `schema` | Integer `1` |
| `version` | Integer revision 1–65535; increment when artwork/animation changes |
| `id` | 1–32 lowercase ASCII letters, digits or underscores; matches filename |
| `name` | Display name, 1–32 printable ASCII characters |
| `width`, `height` | Logical sprite size, each 1–64 pixels |
| `palette` | Up to 32 single printable-character keys, each mapping to `[red, green, blue]` values 0–255 |
| `background` | A palette key used as background and skipped when drawing runs |
| `frames` | 1–8 images, each an array of `height` strings of exactly `width` characters |
| `sequence` | 1–32 steps `[frame_index, duration_ms, vertical_offset]`; durations 40–10000 ms, offsets −4…4 pixels |
| `max_scale` | Integer 1–5; artwork uses nearest-neighbor integer scaling above the caption strip |
| `caption` | Object with printable `text` (up to 128 characters), boolean `scroll`, integer `speed` 1–120 px/s |
| `palette_cycle` | `null`, or `{ "key": "N", "colors": [[255,26,42],[157,25,37]], "durations": [600,400] }` |

The renderer loops the sequence and optional palette cycle independently. Sprite frames are limited to 16,384 logical pixels in total and each JSON file to 48 KiB. Catalogs have up to 16 entries; the device library also has a 16-character limit. No script expressions, code hooks, file paths or arbitrary movement code are supported. New behavior beyond these primitives requires an application update.

A `palette_cycle` has one existing palette key, 1–8 RGB colors and the same number of durations (40–10000 ms). Palette colors interpolate by discrete steps, not gradients. Characters stay centered; baked frames can depict rotated/angled art or moving limbs.

## Updating LCData

The app keeps protected starter JSON files in `characters/builtin/` and installed overrides/additions in `characters/downloaded/`. In Character mode, use **Check available characters** to fetch catalog metadata only. Select new characters using the checkboxes, then click **Download selected**. Only selected artwork files are fetched over certificate-validated HTTPS, checked against SHA-256/schema, and atomically installed. Installed characters are excluded unless a higher version is available; no check or download runs automatically. If nothing new is listed, the page says **No new characters available**. Use the installed-extra checklist and **Remove selected** to remove one or several extras; the three defaults remain protected. Failed downloads preserve existing files. Removing a character from the catalog does not delete it from devices. Existing caption text is retained; defaults are for first entry into Character mode.

App maintainers can refresh the bundled starter copies with `python3 scripts/sync_characters.py` in the LCData app repository. Built-in IDs are protected by application policy, not a flag controlled by downloaded data.

## Status and provenance

Artwork was originally stored as code-native pixel grids in Pico Newxie, the former application name of LCData. The JSON conversion preserves those grids, laughing/blinking frames and galloping poses. Rudolph follows the user's supplied pixel-art reference. Santa and Snowman are themed character designs; the repository does not assert ownership of third-party character likenesses. No license is assigned by this initialization; choose one before distributing if desired.

Host format validation is available. On-device GitHub download, TLS/clock behavior, RAM usage and updated animation require hardware confirmation. No credentials or tokens belong in this repository.

Character and catalog entries include matching integer versions. New files start at 1; bump the version when revising artwork, then regenerate the catalog. Felix’s clearer white-gloved hand is version 2. The Pico lists version columns and offers only missing IDs or newer versions; all downloads/updates remain explicitly selected. Legacy unversioned files count as version 1.

## Application and repository identity

Application: **LCData** — A programmable desktop display powered by MicroPython. App checkout: `/Users/csimmons/repos/micropy-lcdata`; app repository: https://github.com/ccsimmons/micropy-lcdata; manual launcher: run_lcdata.py.

This companion is now `micropy-lcdata-characters`, checkout `/Users/csimmons/repos/micropy-lcdata-characters`. The local directory, origin and GitHub identity were verified renamed before updating the production catalog URL. This documentation update does not alter character files, schema, versions or checksums. The original pico-newxie-characters name is retained here only as migration provenance. The parent application has Pico 2 W and experimental XIAO ESP32-C5 builds; this repository remains hardware-independent character data.

## Validation and migration

Run `python3 tools/make_catalog.py` from this repository. This validates all character files and regenerates the deterministic checksum catalog; this data-only repository has no separate firmware build or standalone test suite. Parent app validation uses `python3 scripts/check.py`, `python3 -m unittest discover -s tests -p 'test_*.py'` and `python3 scripts/build.py` from `/Users/csimmons/repos/micropy-lcdata`.

Every catalog `file` is relative (`characters/<id>.json`), so downloads resolve beneath the renamed catalog's repository URL. No catalog file path or character ID changes for the rename. Previously downloaded data in the app's `characters/downloaded/` stays compatible: files contain data/versions, not the old repository URL. Missing legacy versions still mean version 1; no format migration or version bump is needed. Keep existing device captions, settings and downloaded characters when deploying the renamed app.

The parent `config.py` catalog source and `scripts/sync_characters.py` default sibling path now use micropy-lcdata-characters. App firmware must be updated to use the new URL directly; do not rely on GitHub's old-name redirect. Parent firmware outputs are build/pico2w/ and build/xiao_esp32c5/. See [status](docs/status.md) for verification and pending manual checks. No commit or push was performed for these rename edits.


## New animated extras — 2026-12-13

Snoopy (40×56), WALL-E (44×56) and Pac-Man (40×56) are separate schema-1 JSON files, each version 1 with four pixel-art frames, looping timing and scrolling HELLO WORLD! default caption. They are removable downloads, not new protected/bundled characters. A previously saved shared Character caption remains in effect. No app logic, dependencies or schema changes are required. Existing character artwork/versions remain unchanged.

Once published, use Character → Check available characters → select the new entries → Download selected. The user authorized committing/pushing this character update on 2026-12-13. Host validation/loading passed; visual appearance on the actual panel and download acceptance remain unverified.
