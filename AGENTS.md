# Current publication approval — 2026-12-13

The user explicitly requested "push all changes" for the shared-library and
Video Game work in both LCData repositories. This authorizes committing/pushing
the reviewed current changes; it does not authorize unrelated future publication.

# Current downloadable-library instructions — 2026-12-13

The user explicitly approved shared library architecture for Character, Video Game
and future modules. This supersedes older root-path and Character-API compatibility
notes below. Repository content lives under `downloadables/characters/` and
`downloadables/games/`; `downloadables/catalog.json` discovers libraries. Keep module
code under `modules/`. Character v2 and Video Game declare `library` metadata and
use generic `context.library` and `/api/library` controls. Do not restore old
Character HTTP/context/catalog aliases. Keep artwork bytes/schema/versions and
protected IDs unchanged. Existing device artwork and caption paths stay in place.
Core 0.3.0 integration and both builds are local, not published. No commit/push
is authorized for this work. There is no remaining game-core-integration.patch.

# LCData Support working notes

This repository is LCData's support content source. Local checkout:
/Users/csimmons/repos/micropy-lcdata-support. It preserves the character repository
Git history. The user approved GitHub rename and committing/pushing both repositories on
2026-12-13. The existing repository was renamed; origin now points to
https://github.com/ccsimmons/micropy-lcdata-support.git. This authorization covers
the current publication, not unrelated future changes.

Read README.md and docs/status.md. Character artwork remains data-only schema 1;
Santa/Rudolph/Snowman are protected by the core app. Do not change artwork,
versions or checksums for this restructuring. Root catalog.json lists categories;
characters/catalog.json retains the character catalog schema and repository-root
relative characters/<id>.json file paths. Modules and themes have separate catalogs.

Module Python is trusted executable code, not sandboxed. Restrict publishing to
reviewed source; never include credentials. Preserve app/core boundaries, validate
manifests/paths/checksums/compatibility. Do not modify unrelated repositories.
No GitHub rename, commit or push without separate explicit approval.

Validation: python3 tools/make_catalog.py validates/regenerates the character
catalog; further package validation is added during the approved phased rollout.

API contracts/security are in docs/content.md; module hooks in docs/module-api.md;
publication/legacy cutover in docs/publishing.md. python3 tools/validate.py is the
read-only CI check; make_packages.py regenerates module/theme catalogs. Existing
version paths are immutable; create higher versions rather than overwriting them.
Shared validators mirror parent lib/character_data.py and lib/content_data.py.
Hourglass/Fireplace adapters intentionally reuse shared rendering services; Amber
is declarative. Host integration runs in the core via scripts/check_support.py.
No raw endpoint publication, MicroPython execution or hardware test may be inferred
from local fixtures.

## All operating modes are packages — LCData 0.2.0

The user explicitly requested extraction of all ten modes and Uninstall. This
supersedes earlier adapter-only/built-in-renderer instructions. Full implementations
live in support modules/<id>/<version>/; app data/content/modules/ is a verified
initial-deployment mirror, synced with scripts/sync_modules.py. Host modes/*.py
imports are compatibility shims and are excluded from deployment. Core retains
only shared caption/lighting helpers and provider/network services.

Only HAL, Weather and Character are non-removable by fixed ID policy. Do not add
a builtin-module directory, second registry, embedded copy or special protected
storage. Protection must be enforced in ContentStore and web actions. Preserve
Character's separate artwork catalog/HTTP APIs and three protected artwork IDs.

Preserve specialized controls, saved captions/preferences, running Timer behavior
and shared Weather cache across renderer reloads. Recovery uses available
protected packages, then an internal error screen (not a selectable fourth mode).
Uninstall must remain durable across reset; do not auto-download/reseed removed
modules. Full build uploads intentionally restore included initial packages.

Run packaged-mode tests, scripts/check_support.py, support validation and both
builds. Keep prior v1 packages immutable; new packages require core 0.2.0. The user approved committing/pushing this conversion on 2026-12-13. Do not
claim device validation; future unrelated publication requires approval.
