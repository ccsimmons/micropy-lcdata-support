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
