# LCData Characters status — 2026-12-12

## Identity and preserved work

Project: LCData Characters. Checkout: `/Users/csimmons/repos/micropy-lcdata-characters`; origin: `https://github.com/ccsimmons/micropy-lcdata-characters.git`. Both were already renamed at task start. Parent application is LCData at `/Users/csimmons/repos/micropy-lcdata`, origin `https://github.com/ccsimmons/micropy-lcdata.git`.

Preserved existing uncommitted README/AGENTS app-rebranding edits and all existing parent changes. No Git repository was created, history rewritten, branch altered, commit made or push performed. Companion HEAD remains 919920d; parent HEAD remains 577a5c8. Old Pico Newxie / pico-newxie-characters names remain only as explicit historical migration provenance; Adafruit Newxie and Raspberry Pi Pico are legitimate current hardware names.

## Data and compatibility

Santa, Rudolph and Snowman remain version 1 protected built-ins; Felix remains version 2. All artwork, frames, animation timing, IDs, defaults, JSON schemas and checksum values are unchanged. Regenerating catalog.json produces identical bytes. Validation tools remain unchanged. Catalog entries use relative characters/<id>.json paths under the new production catalog URL:

`https://raw.githubusercontent.com/ccsimmons/micropy-lcdata-characters/main/catalog.json`

Previously downloaded data retains the same paths/IDs/version semantics in characters/downloaded/. Unversioned legacy schema-1 data still means version 1. No rename-driven version bump or data migration. Parent config, synchronization script, HTTPS fixture and current documentation already point at the new identity. No hardware, dependency or multi-target implementation changes.

## Verification

Catalog generator validates four characters; both Python tools compile. This data-only repository has no separate test suite/firmware build; catalog generation is its build/validation step. Parent app host tests, syntax and build results and live renamed download verification are recorded below after completion.

## Manual work remaining

Review uncommitted changes in both repositories; commit/push require explicit approval. Upload the parent's complete build contents directly to the current device root, replacing main.py and including run_lcdata.py while preserving secrets, saved captions/weather preferences and characters/downloaded/. Run LCData and verify Check available characters, selected download/update and protected built-ins on the real device. No Pico hardware success is claimed here.

## Completed host verification

Regenerated catalog with tools/make_catalog.py: byte-identical to the pre-task catalog and committed catalog. Both companion Python tools compile; tools/character_data.py and tools/make_catalog.py are unchanged. There is no companion firmware build or standalone tests directory to run.

Fetched the renamed production catalog and all four relative download targets over certificate-validated HTTPS using the parent application's existing bounded downloader. Each downloaded file exactly matches its local companion file and catalog SHA-256/version: Felix 2; Rudolph, Santa and Snowman 1. No redirects from old names are needed.

Exercised existing downloaded Felix v2 and unversioned legacy data in a temporary parent CharacterStore; both load, legacy version resolves to 1 and all three protected deletes are rejected. Parent default sibling synchronization succeeds without changing bundled character bytes. Parent syntax check passes for 52 Python files, all 65 host tests pass and unchanged build stages 36 files in build/. Generated config uses the new catalog URL. No dependencies/target profiles or device files changed; Pico network/TLS/visual behavior still requires hardware validation.

Final history, branch, preexisting-change and content preservation checks pass in both repositories; Git indexes remain untouched. Companion README/AGENTS/current URLs and description now identify LCData Characters; former names remain only in marked provenance. No commit/push.


## Snoopy, WALL-E and Pac-Man — 2026-12-13

Added separate removable character files characters/snoopy.json, wall_e.json and pacman.json at version 1. Snoopy dances/blinks, WALL-E tilts binocular eyes/blinks/waves a gripper, Pac-Man chomps with a gliding blue ghost below. Each uses four bounded palette-indexed frames, max_scale 3, existing schema 1 and scrolling HELLO WORLD! caption defaults. No executable downloaded code, schema/app change or new dependency. Existing Santa/Rudolph/Snowman/Felix files and versions preserved. Regenerated catalog with seven relative file paths, versions and SHA-256 hashes. Inspected deterministic enlarged pixel previews of all four frames per character. README lists all new extras and publication steps. Companion generator/schema validation, catalog checksums/idempotence and parent-app loading/install/delete compatibility checked on host; parent host tests pass. No physical rendering/download verification claimed. No commit/push; publication is pending approval, so new extras are not yet discoverable through the public catalog. Existing uncommitted rename/docs changes preserved.


## Publication authorization — 2026-12-13

User explicitly requested commit and push of the character repository. Reviewed pending changes: LCData identity documentation, seven-entry checksum catalog and new Snoopy/WALL-E/Pac-Man version-1 JSON files. Existing four artwork files remain unchanged. Regenerated/validated catalog before committing; publication targets origin/main in ccsimmons/micropy-lcdata-characters. Parent application changes are excluded. Hardware rendering remains unverified.


## Snoopy redraw version 2 — 2026-12-13

User requested a clearer Snoopy. Replaced separate head ellipses with one continuous long-muzzle/head silhouette; distinct nose/eye/smile, prominent floppy ear, seated body, red collar, dog feet and waving paw/blink. Four frames with revised sequence, unchanged schema/ID/caption/size. Bumped Snoopy 1 to 2 and regenerated its catalog checksum, preserving other six character files/versions. Inspected enlarged four-frame pixel preview. Catalog generator validates seven entries; parent loader compatibility checked. No physical visual approval claimed; revision not committed/pushed.


## Snoopy v2 and README commit — 2026-12-13

User authorized committing the character repository updates. Includes Snoopy v2 redraw and matching catalog checksum, README version/animation description and removal of the requested Felix detail paragraph. Catalog validation passes for seven characters; other character data unchanged. This action commits locally only; no push requested for this commit.

## Checkpoint 1 — local consolidation (2026-12-13)

Renamed local checkout to micropy-lcdata-support without reinitializing Git.
Moved the character catalog to characters/catalog.json, kept all seven artwork
files byte-for-byte, added root discovery and empty module/theme catalogs.
Updated character generator and repository instructions. Remote identity remains
unchanged pending explicit approval; no commit/push.

## Approved content rollout — checkpoints 2–10 (2026-12-13)

Core endpoints use the intended centralized support base; legacy character
production remains active until separate remote rename/publication approval.
New character category path resolution preserves schema 1 and existing device
installations. Seven artwork files and catalog metadata match HEAD 3f5c8c6 exactly.

Hourglass v1 and Fireplace v1 are API-1 packages using shared LCData renderers;
all built-in modes remain. Amber v1 is a declarative theme for Hourglass/Timer.
Manifest/catalog contracts include versions, targets, capabilities, file sizes
and checksums. Package dependencies are explicitly unsupported in API 1.

Core now provides staged verified downloads, persistent registry, unified web
management, lazy lifecycle, configuration, rollback/removal, crash-session
quarantine and built-in fallback, plus persistent compatible theme selection.
No character schema changes, credentials, wiring changes or root migration.

Publishing tools/CI validate immutable version paths, schemas, checksums and
catalogs. See docs/content.md, module-api.md and publishing.md for API/security,
old-client endpoint incompatibility and coordinated cutover. Shared validators
match core (with only the standalone import adjusted).

Verification: 148 core tests; 86 core Python syntax checks; support validator;
actual local packages install/activate/render/configure/unload/offline restore via
fixture transport; both builds (Pico 57 files, XIAO 56); JS syntax, unique HTML IDs,
private-file exclusion and C5 isolation. History/artwork preserved. No actual
browser/device execution or live support endpoint verification claimed.

Ten checkpoints are implemented and host-verified; production cutover is pending.
Origin still names micropy-lcdata-characters; no remote rename/change, commit or
push. SUPPORT_PUBLISHED remains false until separately approved publication.

## Approved GitHub publication — 2026-12-13

User explicitly approved step 1: GitHub repository rename and commit/push of both
repositories. Renamed the existing GitHub micropy-lcdata-characters repository to
micropy-lcdata-support through the authenticated API; verified its returned identity
and updated origin to the new HTTPS URL. Local checkout/history remain intact.
Validated root/category/package schemas, sizes/checksums and seven unchanged
characters. This commit publishes the reviewed support structure, two API-1 module
adapters, Amber theme and validation workflow. Live endpoint verification follows
push; core will activate the new URLs only after those checks succeed. No hardware
verification is inferred. Prior pending-publication entries above are historical.

## Completion clarification and selector loading — 2026-12-13

Correction to earlier "all ten checkpoints complete" reporting: the original
request contains ten sections but five implementation phases. Completing the
agreed local foundation checkpoints did not complete conversion of every mode
or device acceptance. Current phase status:

| Original implementation phase | Actual status |
| --- | --- |
| 1 Repository consolidation | Published support rename, category endpoints, character preservation and core cutover complete; live HTTPS files verified |
| 2 Unified content management | Implemented and host-tested; full device/browser acceptance pending |
| 3 Downloadable modules | API/lifecycle/install/rollback/recovery implemented and host-tested; Hourglass and Fireplace are adapters requiring shared core renderers, not independently extracted implementations; device acceptance pending |
| 4 Themes | Declarative schema/install/selection and Amber implemented and host-tested; broader module styling and device visual validation pending |
| 5 Expansion | Started, not complete: remaining modes are not installable packages and full independent extraction has not been done |

All ten current modes remain available in core source: Character, Christmas Tree,
Fireplace, Fishbowl, HAL, Hourglass, Moon Phase, Seasons, Timer and Weather. Only
Hourglass/Fireplace have support-repo module manifests/adapters. Seven characters
and Amber are support content. No claim that all modes have been converted.

Main mode selector now starts with a blank disabled selection and hides the
current-mode/return labels until fetched state is applied. Cached page returns
also reset/refetch, avoiding a guessed/stale mode flash. Rebuilt both targets;
actual browser appearance awaits confirmation. No commit/push for this UI change.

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
`characters/catalog.json` and `characters/<id>.json`. Existing `/character` controls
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

This conversion is local and has not been committed/pushed. Publishing the updated
support catalog/packages and core 0.2.0 requires explicit approval. Until then the
new packages are usable from rebuilt initial deployment folders but not yet
available from the live GitHub catalog. Keep secrets.py and existing data settings
when deploying; no root-file migration was added.

## All-mode conversion verification — 2026-12-13

162 host tests pass, including all ten real packages, protected uninstall API/store
rejection, removing every removable mode, active-mode fallback, durable reboot,
interrupted removal cleanup, registry-write rollback, reinstall, running Timer,
caption/Character selection continuity and shared Weather cache reload. The generated
application boots/shuts down with mocked hardware/network, discovering ten package
modes without importing obsolete core renderers. No real device test claimed.

Syntax: 100 core/source Python files. Local fixture downloader installs, activates,
renders, configures/unloads all ten packages and uninstalls/re-downloads all seven
removable ones. Support validator passes with 12 immutable package versions and
ten latest entries, preserving seven characters and Amber. Both builds succeed:
Pico 68 files, XIAO 67. Verified exact support/package byte mirrors, common storage
for all ten, no shipped registry/private settings/credentials or CPython host
loader, no individual core scene files and no C5 RP2350 probe. JavaScript syntax,
unique HTML IDs, uninstall UI and both git diff --check checks pass.

Character is a non-removable ordinary module with separate characters/catalog.json
artwork endpoint and existing /character plus /api/characters controls. No commit
or push for this conversion: live catalog remains at the prior two adapters until
explicit publication approval. Core 0.2.0 and support changes must be published
and deployed together; initial build packages are available locally now.

## All-mode publication authorized — 2026-12-13

The user explicitly requested commit and push of the all-mode conversion,
uninstall changes and UI refinements. This release contains ten complete module
packages (Hourglass/Fireplace v2, eight others v1), three non-removable IDs sharing
ordinary package storage, and corresponding core 0.2.0 changes. Character artwork
retains its separate endpoint and unchanged bytes/versions.

Publication is prepared in an isolated checkout. Unfinished games category and
Video Game package work in the shared support checkout is excluded and preserved.
Support validation uses this release's two-category package schema and ten-entry
module catalog. Current core host suite passes 162 tests; package integration
respects compatibility and skips unrelated future-core packages. No device test
is claimed. Live endpoint and GitHub workflow verification follow the push.

## Video Game demo packages — 2026-12-13

Added removable video_game v1 and independent games/catalog.json with Pac-Man,
Pitfall, Tetris and Pole Position v1. Pac-Man is intended for initial deployment;
other games are optional downloads. All require proposed LCData 0.3.0. The player
runs 120-second autonomous demos, holds Pole Position's wreck for ten seconds,
then shows Game Over and Please deposit a quarter to continue for ten seconds
before restarting. Existing character artwork and committed packages unchanged.

Support validation and five simulation tests pass; host pixel previews inspected.
Automatic approval review rejected editing the separate app checkout, so those
changes remain unapplied. docs/game-core-integration.patch prepares game library,
installer/storage category, Select game/Restart controls, initial Pac-Man sync and
build integration. In a temporary app copy the draft passes 165 host tests, local
support integration, syntax checks and both target builds. Actual app integration,
publication and device acceptance are pending. No commit/push/hardware claim.

## Shared libraries completed locally — 2026-12-13

User approved a generic core architecture for Character, Video Game and future
modules, requested removal of Character backward compatibility and grouping all
module downloads under `downloadables/`. Moved seven character JSON files without
changing bytes, versions or schema. Their catalog now uses repository-relative
`downloadables/characters/<id>.json` paths. Added `downloadables/catalog.json`
for library discovery and `downloadables/games/catalog.json` for all four demos.
Character v2 and Video Game v1 declare their library; Character v1 is immutable.

Applied generic library/store/installer/runtime/HTTP/UI integration in the app
checkout with the user's explicit approval. Both formats use `context.library`
and `/api/library`, with the same select/check/install/remove controls. No old
Character API, `/santa`, context alias or catalog-path compatibility remains.
Fixed module/artwork protection and saved captions are preserved. Initial builds
contain Video Game/Pac-Man; other demos are optional. No automatic reseeding.

Actual app checks pass: 169 host tests, syntax check, local support integration,
and both builds (73 Pico / 72 XIAO files). Support validation and five demo tests
pass; artwork checksums are preserved. Removed game-core-integration.patch after
application and verification. Prior pending/unapplied entries above are history.
No commit/push/live publication, MicroPython or hardware validation was performed.

Final generic-format check: JSON data and Python namespace libraries both pass;
new library IDs are metadata-driven. Browser scripts parse and HTML IDs are unique.

## Shared-library publication authorized — 2026-12-13

User explicitly requested committing/pushing all current changes in both app and
support repositories. Publication includes generic module libraries, Character v2,
Video Game with initial Pac-Man, optional Pitfall/Tetris/Pole Position, and the
new downloadables/ source paths. Reviewed initial package files are included in
Git; private settings, credentials and generated builds remain excluded. Host
checks are required before push; no device validation is claimed. Earlier
unpublished/no-approval status entries above describe prior checkpoints.

## Shared-library publication verified — 2026-12-13

Published support implementation fcdc107 and matching app 37785d0 to origin/main
in their existing repositories. All 51 live support catalogs/manifests/resources
match local committed bytes over certificate-validated HTTPS. App initial Video
Game/Pac-Man packages are tracked, while credentials, settings and build outputs
remain excluded. All artwork moves are byte-identical. Both target builds and
169 host tests passed before publication. No device deployment or hardware
validation was performed. Earlier pending-publication entries are historical.

## Birds completed locally — 2026-12-13

Added optional Birds v1 plus 100 separately installable/removable bird packages
under downloadables/birds/. Each has an 80×80 real photograph, requested facts,
Wikipedia revision reference and individual Commons author/license/modification
credits. All crops and sample cards inspected. Full collection: 1,452,867 package
bytes plus 25,525-byte catalog and filesystem overhead. Existing character/game
packages and artwork are unchanged.

Core 0.4.0 uses generic binary resources, module-defined select/number controls,
100-item data catalogs (module/theme limits stay 16), 256-record registry,
serialized exact 1–99 random uninstalled downloads and Remove All that preserves
protected items. Birds supports single/cycle display at 1–3600 seconds per bird,
with persistent display settings, a browser-remembered random count and durable
removal. Footer credits are visible on the module page and LCD. No bird-specific
core downloader or HTTP route; no automatic reseeding or added initial packages.

Actual app: 186 tests, syntax, real 100-package fixture installation/rendering,
and both builds pass (56 Pico / 55 XIAO files). Five bird tests cover every card,
layout/credit presence, timing, empty/removal and invalid settings. Preserved
concurrent HAL defaults, protected-starter builds, USB deployment and logging/
recovery work. Publication is authorized; no hardware validation performed.

## City Skylines completed locally — 2026-12-13

Added City Skylines v1 with three protected module-owned JSON defaults (Atlanta,
Chicago, NYC) and three downloadable/removable city packages (LA, Paris, London).
Six original pixel scenes include animated landmarks, windows, reflections and
traffic. All six LCD previews inspected. Module requires core 0.5.0.

The generic json_v1 library contract optionally declares up to eight bundled
JSON defaults. Core verifies declared paths, hashes and sizes, exposes defaults
through shared selection controls, and preserves them during individual/bulk
removal. Downloads cannot replace bundled IDs. No city-specific endpoint/service,
new protected module ID or extra initial-deployment package is required.

Three scene tests and four core bundled-library tests pass, including actual web
selection/removal actions, reload persistence, integrity rejection and preserving
defaults during Remove All. All 209 current app tests, syntax, local support
package integration and both target builds pass (60 Pico / 59 XIAO files; current
checkout also contains separate branding work). Shared validators match. Existing
published releases remain unchanged. Feature remains uncommitted/unpublished;
no hardware validation or deployment performed.


## Birds photo spacing — local v2

Added eight pixels below the bird photo before the facts. All 100 cards still
fit above the credits footer; five bird tests and full support validation pass.
Published v1 files remain unchanged. Birds v2 is local and unpublished.


## Birds v3 protected defaults — local implementation

Bundled Bald Eagle, Eastern Bluebird and Northern Cardinal cards/photos/credits
in Birds v3 (requires core 0.5.1). The existing collection has no raven. Uses
generic bundled library resources and protection, with no bird-specific core
policy. Core resource() now verifies declared binary module files for bundled
items; random download counts exclude bundled defaults. Initial core builds
still contain only HAL/Weather/Character. Existing published bird data and
module versions remain unchanged. Tests cover default photo integrity, protected
removal and the 97-item optional download count. No publication or device test.


Seasons v2 reduces compilation/allocation peaks by splitting the four scenes
into separate declared Python resources. Only the selected scene namespace is
retained; changing scenes releases it before loading the next. V1 is unchanged.
Motivated by a user-reported MemoryError on Pico 2 W firmware 1.29; physical
resolution remains unverified. Support validation, app package integration, 257
host tests and both target builds passed. User approved committing/publishing
Seasons v2 on 2026-12-13.


Prepared Birds v4 and Fishbowl v2 after user-reported Pico 2 W MemoryErrors in
HTTP and module execution during AP use. Birds reads photos directly into a
mutable buffer and avoids loading an initial photo twice. Fishbowl splits its
compiler input into smaller simulation/render resources. Both require core
0.6.1; existing versions remain unchanged. No publication or hardware validation.

User approved committing and publishing both repositories on 2026-12-13.
Birds v4/Fishbowl v2 validation, core package integration, 263 host tests and both
target builds passed. Pico memory-failure resolution still requires device retry.

## Fire downloadable module

Fireplace package v3 is named Fire, with Fire (original flames), Fireplace
(brick hearth) and Match (15-second burn, then spent until struck again).
The internal fireplace ID, captions and default selections are preserved.
Scene selection persists in ordinary module settings; Match timing is transient
and pauses when inactive. Prior published packages are unchanged. Only HAL,
Weather and Character remain protected starter modules. Physical rendering is
unverified; no commit or push authorized.

Fire validation: 277 core host tests, Python and browser JavaScript syntax,
local support install/render/uninstall integration, support schema/checksum
validation and both target builds passed. Normal builds exclude optional Fire.
On-device appearance and burn pacing remain unverified. Not committed/pushed.

Fire v4 adds increasing smoke to Match: a bounded rising gray plume builds
during its 15-second burn, peaks at burnout and clears over six seconds.
Strike resets the smoke and flame; the spent match does not restart itself.
No particle list, additional framebuffer or frame-time storage writes. Prior
versions are unchanged. App mirror and catalog updated; 27 focused Fire/package
tests, syntax, support validation/integration and both builds pass. Physical
appearance remains unverified. No commit or push requested for this change.

Module memory qualification: existing manifest targets already gate devices,
so no parallel compatibility flag was introduced. Added support release tooling
that derives target lists from matching real-device sampled heap reports, binds
evidence to source manifest hashes, creates a new immutable package version,
and validates evidence in CI. Core host tests cover XIAO-only install gating;
a host-run hardware observer instruments real module load/render/configure/HTTP
phases while keeping normal app networking. Qualification requires 180 active
seconds, admin requests and at least 49,152 bytes sampled free-heap reserve.
Host tests exercise synthetic metrics/policy only. No device measurements or
compatibility restrictions were fabricated; no module targets changed yet.

Discovery metadata is published separately as modules/compatibility.json to
preserve existing catalog schemas. Modules checking uses at most one additional
bounded metadata request; downloadable libraries keep catalog-only checks.
The UI uses the existing incompatible marker to prevent unsupported installs;
installation still verifies actual manifest compatibility independently.

Pac-Man v2 and Tetris v2 replace CPython-only str.zfill with integer formatting. Regression exercises rendering with a string type that rejects zfill. Existing v1 paths unchanged; no hardware validation or publication performed.
