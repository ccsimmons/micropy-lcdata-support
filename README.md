# Pico Newxie Characters

Small, data-only animated pixel characters for [Pico Newxie](https://github.com/ccsimmons/pico-newxie), running MicroPython on Raspberry Pi Pico 2 W and an Adafruit Newxie 135 × 240 display.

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

The public repository is [ccsimmons/pico-newxie-characters](https://github.com/ccsimmons/pico-newxie-characters), on branch `main`. The app uses this raw catalog URL:

`https://raw.githubusercontent.com/ccsimmons/pico-newxie-characters/main/catalog.json`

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

## Updating Pico Newxie

The app keeps protected starter JSON files in `characters/builtin/` and installed overrides/additions in `characters/downloaded/`. In Character mode, use **Check available characters** to fetch catalog metadata only. Select new characters using the checkboxes, then click **Download selected**. Only selected artwork files are fetched over certificate-validated HTTPS, checked against SHA-256/schema, and atomically installed. Installed IDs are excluded; no check or download runs automatically. If nothing new is listed, the page says **No new characters available**. Use the installed-extra checklist and **Remove selected** to remove one or several extras; the three defaults remain protected. Failed downloads preserve existing files. Removing a character from the catalog does not delete it from devices. Existing caption text is retained; defaults are for first entry into Character mode.

App maintainers can refresh the bundled starter copies with `python3 scripts/sync_characters.py` in the Pico Newxie app repository. Built-in IDs are protected by application policy, not a flag controlled by downloaded data.

## Status and provenance

Artwork was originally stored as code-native pixel grids in Pico Newxie. The JSON conversion preserves those grids, laughing/blinking frames and galloping poses. Rudolph follows the user's supplied pixel-art reference. Santa and Snowman are themed character designs; the repository does not assert ownership of third-party character likenesses. No license is assigned by this initialization; choose one before distributing if desired.

Host format validation is available. On-device GitHub download, TLS/clock behavior, RAM usage and updated animation require hardware confirmation. No credentials or tokens belong in this repository.

Character and catalog entries include matching integer versions. New files start at 1; bump the version when revising artwork, then regenerate the catalog. Felix’s clearer white-gloved hand is version 2. The Pico lists version columns and offers only missing IDs or newer versions; all downloads/updates remain explicitly selected. Legacy unversioned files count as version 1.
