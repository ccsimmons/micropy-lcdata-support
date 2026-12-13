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
