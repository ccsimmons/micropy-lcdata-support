# LCData content contracts and security

## Repository responsibilities

Core application: hardware profiles/drivers, one render loop, networking/web,
shared rendering services, persistence, package lifecycle, system info and recovery.
Support repository: reviewed/versioned content, metadata, publisher tools and docs.
No API server or paid hosting. Both Pico 2 W and XIAO ESP32-C5 keep independent
build outputs. No wiring, GPIO or firmware requirement changes.

The intended raw base is configured once as SUPPORT_BASE_URL. Root discovery is
catalog.json; category endpoints are modules/catalog.json,
downloadables/characters/catalog.json and themes/catalog.json. The user approved support publication on 2026-12-13. After verified publication,
the application uses SUPPORT_PUBLISHED=True for category endpoints. Existing
installed packages and characters still work offline. Older firmware must be
updated for the new character catalog location.

## Schemas

Root discovery: `{schema: 1, revision: <integer>, categories: [...]}`. Each category
has `id`, repository-root-relative `catalog`, and supported `schemas: [1]`.

Module/theme catalog: `schema: 1`, independent `revision` (positive integer),
`category`, and at most 16 `items`. Each item has `id`, `name`, integer `version`,
`manifest: <category>/<id>/<version>/manifest.json`, and manifest `sha256`.
Catalogs carry discovery/version/location; descriptive requirements live in the
manifest, avoiding duplicate canonical metadata. Discovery fetches and verifies
manifests to show compatibility before installation.

Manifest required fields:

| Field | Contract |
| --- | --- |
| schema, api | Both integer 1 for initial formats/API |
| category, id, name | Category matches catalog; ID 1–32 lowercase ASCII letters/digits/underscores; name 1–48 printable ASCII |
| description, author | Bounded printable ASCII, 256/64 characters |
| version | Integer 1–65535; matches path and catalog |
| min_lcdata | Numeric major.minor.patch minimum core version |
| targets | Unique subset of pico2w and xiao_esp32c5 |
| capabilities | Required capability names; unavailable requirements reject installation/activation |
| dependencies | Empty list in API 1; nonempty dependencies fail explicitly |
| entry | Declared .py module entry or .json theme entry |
| files | 1–16 entries, each with relative path, bytes and SHA-256 |

Files are at most 64 KiB each and 256 KiB per package. Manifests are bounded to
8 KiB and catalogs to 16 KiB. File paths reject absolute paths, empty/dot segments,
backslashes, hidden segments and traversal. Installer destinations are always
below data/content, never core files or secrets.py.

Characters retain the existing strict schema-1 catalog and animation format.
Artwork files remain at most 48 KiB, 16-character library/catalog limit, 64x64
logical dimensions, 8 frames and 16,384 total pixels. Missing legacy versions
mean 1. File values remain downloadables/characters/<id>.json relative to repository root.
Santa/Rudolph/Snowman protection is enforced by core policy. Existing downloaded
characters require no file migration and artwork versions/checksums are unchanged.

## Device layout and lifecycle

- data/content/installed.json: atomic installed-version registry, previous version,
  disabled flag. A damaged registry is reported and is not silently overwritten.
- data/content/modules/<id>/<version>/: installed Python/resources/manifest.
- data/content/themes/<id>/<version>/: installed declarative data/manifest.
- data/content/settings/<module-id>.json: bounded per-module settings.
- data/content/theme_selection.json: selected theme or null/default.
- data/content/active_module.json: persistent module-session recovery marker.
- data/content/.stage/: private staging; never activated as a working package.
- data/characters/: existing independent character store; no root scanning/migration.

Check only fetches metadata. Install/Update fetches the selected manifest, checks
compatibility/storage, stages declared files, validates sizes/checksums/schema,
then renames the package directory and atomically updates the registry. The prior
working version remains referenced if a transaction fails. Package source paths
are versioned; no ZIP/tar extraction is used. Available metadata stays in RAM,
installed package data survives reboot/offline. Enough free storage must exist
for the new staged files plus 32 KiB reserve; old versions already occupy space.

Only one package job runs at a time; web actions serialize it against character
and weather downloads. Reads/polls do not rewrite settings. A currently running
old module is not hot-replaced during download; explicit Activate loads the newly
installed version. Rollback switches to the retained previous version. Removing
an active module first selects the built-in fallback, then removes its registry
entry and version directories. Module settings are retained separately for reuse.

## Trust and recovery

Module/theme downloads are restricted to the exact configured ccsimmons support
repository via certificate-validated raw GitHub HTTPS. Time sync precedes TLS.
Catalogs/manifests are not signed independently. A trusted repository maintainer
can publish code with the same privileges as core; SHA-256 verifies consistency
with trusted metadata, not independent authenticity. Characters/themes are
validated data. Themes cannot contain .py/.mpy files. Module Python is **not
sandboxed**, even though supported APIs prefer shared services.

The web interface assumes a trusted local network and has no account/login layer.
Do not expose device HTTP controls directly to the public internet. Install only
reviewed packages. Core file-write restrictions protect the installer; malicious
Python itself can still access files, hardware and credentials.

Only the active downloaded module loads executable code/resources. A session
marker is written before executing module code and cleared on normal deactivation
or orderly shutdown. Initialization/render/cleanup failures quarantine that module
and restore built-in Christmas Tree without depending on downloaded content or
network. An interrupted session (including abrupt power removal) conservatively
disables the prior module at next boot. Normal built-in startup remains available.

Content shows the recovery message, disabled state and Enable for retry/Rollback/
Remove actions. An infinite loop cannot be forcibly preempted by this cooperative
runtime: reset or power-cycle, then startup quarantine restores built-in access.
If recovery metadata cannot be written, downloaded modes are skipped for that
boot. If storage is damaged, use Thonny to inspect data/content/installed.json and
the activation marker; do not erase core, secrets or character data unnecessarily.
Serial recovery remains available according to the target's existing startup policy.

## Theme format

Theme entry fields: schema 1; palette with mandatory background/foreground hex
#RRGGBB colors and up to 16 named colors; text `{scale: 1}`; display
`{border: <boolean>}`; modules list of compatible mode IDs. API 1 uses the native
8x8 font only; unsupported scale values reject. Theme files contain no expressions
or executable hooks. Optional assets are declared in the manifest with hashes.
The initial renderer supports background/text/border; additional palette/asset
consumers can be added through a later API without executing theme data.

Amber initially supports hourglass, module_hourglass and timer. Other modes keep
their existing graphics. The adapter replaces full-frame background and text,
retaining scene colors; optional border is drawn after the scene. Web mode themes
remain monochrome except Christmas Tree. Theme selection persists offline and
can be reset to default; selected themes are cleared before removal/rollback.

## Hardware compatibility and validation

Current capabilities: display_rgb565, display_135x240, network,
hourglass_renderer and fireplace_renderer. No audio/button capability is advertised.
Targets are checked separately; free filesystem space and heap are checked at
install/activation rather than inferred from board marketing specifications.
Future capabilities belong to hardware/service adapters. No ESP32-C5 module may
require RP2350 USB detection. Current builds retain the isolated hardware profiles.

Host tests cover schemas/paths/checksums, staged transactions, persistence,
compatibility, low space, rollback/removal, lazy loading, crash quarantine and
HTTP routes. Local support integration installs real packages through the client
with a fixture transport and mocked display. This does not verify live GitHub
publication, MicroPython execution/heap, TLS on either device, reset behavior,
browser interaction, SPI output or physical graphics.

## All operating modes are packages — LCData 0.2.0

Each of the ten mode implementations now lives in a downloadable support package:
Character, Christmas Tree, Fireplace, Fishbowl, HAL, Hourglass, Moon Phase, Seasons,
Timer and Weather. Hourglass/Fireplace version 2 replace the version-1 adapters
with their actual implementation; other mode packages start at 1. All require
LCData 0.2.0. Existing version-1 adapters remain immutable for older clients but
are not the latest packages and their renderer capabilities are no longer exposed
by the new core. No character artwork or theme versions changed.

**Only HAL, Weather and Character are built in**, meaning the shared module
policy marks their IDs non-removable. They have ordinary manifests, versions,
registry entries and paths, exactly like removable modules:
`data/content/modules/<id>/<version>/`. There is no builtin-module directory,
separate protected registry, embedded renderer or duplicate protected copy.
Protection is enforced in the web API and ContentStore.uninstall, not trusted
remote metadata. They can still update, roll back or be disabled for recovery.

The first complete build includes all ten initial packages in those standard
paths. Bootstrap registers valid manually uploaded packages; installed registry
and settings are not shipped/overwritten. The selector lists installed compatible
enabled modules only, with canonical mode IDs preserving existing controls.
Earlier module_hourglass/module_fireplace route/default aliases normalize to the
canonical ID. Optional custom packages retain module_<id> names.

Content → Modules shows **Uninstall**, disabled for the three built-ins and
labelled Built in. Uninstalling an active removable module exits it and selects
an available protected mode; uninstalling the default resets its selection through
the API. The module's package directories and installed entry are removed. A
shared hidden removal staging directory makes interrupted deletion undiscoverable
at next boot; failed registry writes restore the package. Reboot does not reinstall
removed modules. Reinstall uses the ordinary catalog/install action and can reuse
preserved settings. A later full initial-build upload intentionally restores any
packages it includes; ordinary core-only updates should omit package folders the
user intentionally uninstalled.

Existing per-mode saved captions/preferences remain in data/. Native controls
perform their existing validated persistence; transient Feed/Start actions are
not serialized as configuration. In-session paused scene state is retained as
bounded data while code unloads; Character retains selection/caption and reloads
only selected artwork. Timer remains loaded while running so it continues across
views. Weather provider data lives in a shared core cache independently of its
renderer, so Weather updates/reloads do not lose city selection or readings.
Other inactive mode code/frames unload. Attribute state handling uses dir/getattr/setattr,
not CPython-only instance dictionary assumptions.

Fault recovery first tries available HAL/Weather/Character packages. If none can
run, core draws a small internal recovery screen and keeps content-management
networking available. That error view is not an additional selectable built-in
module. Quarantined modules require explicit Enable for retry; abrupt power loss
still conservatively quarantines the prior active module, including a protected
one. Storage protection does not prevent recovery disable/rollback.

Character has its own operating-mode package at
`modules/character/1/manifest.json`; artwork stays independent at
`downloadables/characters/catalog.json` and `downloadables/characters/<id>.json`. Existing `/character` controls
and `/api/characters` check/download/remove endpoints remain. Character module
protection is independent from Santa/Rudolph/Snowman artwork protection.

Initial package source is maintained in the support repository and mirrored into
core's public data/content/modules/ via `python3 scripts/sync_modules.py`.
Core modes/<name>.py files are host-test compatibility shims only; neither those
shims nor the CPython-only loader are deployed. Builds include shared caption/
lighting helpers and full validated package files, not core scene implementations.
Run support validation, core tests, scripts/check_support.py and both builds after
changes. No physical rendering, MicroPython heap, browser interaction or hardware
reset success may be inferred from these host checks.

The user approved committing/pushing the updated support catalog/packages and
core 0.2.0 on 2026-12-13. Deploy the updated initial build before installing these
new package versions from the live catalog. Keep secrets.py and existing data settings
when deploying; no root-file migration was added.


## Shared downloadable libraries — LCData 0.3.0

Module manifests may declare `library: {id, name, format, selection, default}`.
Library discovery is `downloadables/catalog.json`; individual catalogs live at
`downloadables/<id>/catalog.json`. Package library manifests/files use
`downloadables/<id>/<item>/<version>/`. Character schema-1 files keep their data
format and checksums under `downloadables/characters/`. Module/theme catalogs and
immutable existing package versions stay separate.

Core provides `context.library.catalog` (bounded installed metadata) and
`context.library.load(id)` (validated data or a verified Python namespace).
`character_v1` and `python_v1` are storage-format adapters behind this
interface. Games implement `create(seed)` / `update(active_ms, canvas)` inside
the Video Game lifecycle; no independent render loop or driver ownership.

Both modules use `GET /api/library?module=<module-id>` and POST `/api/library`
with `{module, action, id}` for select/install/remove, or `{module, action: check}`.
The same web controls serve both and future declared libraries. Character-specific
HTTP/context/path compatibility is removed. Only core policy protects artwork
Santa/Rudolph/Snowman; remote declarations cannot grant protection. Existing
artwork schemas/versions and device paths remain unchanged. See [games](games.md).

The integration, package synchronization and both builds are complete locally.
The user approved publication on 2026-12-13; the moved/new endpoints are live
and all 51 catalogs/manifests/resources match committed bytes over HTTPS. Core 0.3.0 and Character v2 must be deployed together. No device validation
has been inferred from host checks.

Generic `json_v1` libraries use the same package registry, installer and controls,
loading bounded JSON with no executable files; `python_v1` libraries load verified
Python namespaces. New library IDs require no module-specific core service.
