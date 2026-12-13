# Publishing support content

## Current approval boundary

The user explicitly approved GitHub rename and commit/push of both repositories
on 2026-12-13. The existing repository was renamed micropy-lcdata-support and
origin was updated, preserving history. Coordinate category endpoint activation
with the updated core build. Future publications still require user authorization.

## Workflow

1. Add/edit a character under characters/ using existing schema 1. Increment only
   changed artwork versions; regenerate with python3 tools/make_catalog.py.
2. For modules/themes, create <category>/<id>/<new-integer-version>/ with an
   entry/resource set and manifest.json. List every resource's relative path,
   byte count and SHA-256; keep dependencies empty in API 1.
3. Run python3 tools/make_packages.py then python3 tools/validate.py. The generator
   updates each category's latest entries/revision; validation is read-only and CI
   runs it on push/PR. Existing committed version paths are immutable: retain old
   directories and create a higher version for changes. Catalog schema versions
   change only for format changes, not ordinary content updates.
4. From core run python3 -m unittest discover -s tests -p 'test_*.py',
   python3 scripts/check.py, python3 scripts/check_support.py and
   python3 scripts/build.py all. Compare shared content/character validators.
5. Review code (modules have full device privileges), memory/storage limits,
   hardware capabilities and compatible theme mode IDs. Host tests do not replace
   device acceptance on Pico and XIAO.
6. Obtain explicit commit/push/remote rename approval. Publish the support source,
   verify all raw endpoints and declared file hashes over certificate-validated
   HTTPS, then enable SUPPORT_PUBLISHED in the core and build/deploy the cutover.
7. Device users open Main → Manage content, check a category, select Install/Update,
   then Activate. No core rebuild is needed for later compatible content packages.

## Compatibility warning and cutover

The legacy client strictly expects a character catalog at the old repository's
root catalog.json. The new root is category discovery, so it cannot satisfy that
same old schema. GitHub rename redirects do not solve the schema conflict, and
old firmware's downloader does not follow redirects. Prepare/update devices before
retiring the old endpoint; keep a backup of the old deployment/catalog/artwork.
If uninterrupted service for old firmware is required, use a separately approved
legacy repository/branch arrangement; no such extra repository is created here.

For an unpublished deployment, SUPPORT_PUBLISHED=False retains the legacy source.
The approved cutover verifies the renamed support content and sets SUPPORT_PUBLISHED=True to derive downloadables/characters/catalog.json and other endpoints
from SUPPORT_BASE_URL. Existing downloaded characters remain offline-compatible;
no artwork version bumps, file migrations or factory resets are necessary.

## Recovery validation before release

Test low space, interrupted download, invalid hashes/manifests, unsupported target,
activation exception, render exception, rollback, active removal and abrupt reset.
A failed install preserves the registry's prior version; startup quarantine prevents
a downloaded default mode causing a repeated activation loop. Enable for retry is
an explicit user action; a blocking module needs a reset before web access returns.
Actual power interruption, heap and TLS behavior remain hardware test milestones.

## All operating modes are packages — LCData 0.2.0

All ten complete mode packages are staged locally. Hourglass/Fireplace v2 replace
immutable adapter v1; eight other packages start at v1. They require core 0.2.0.
Current built-ins are HAL/Weather/Character, marked non-removable by core policy
without separate storage. Character artwork retains its independent endpoint.

After support validation, sync initial payloads using scripts/sync_modules.py in
core, run the full host/integration checks and both builds, then obtain approval
to commit/push the updated support catalog and core. The user approved publication of this conversion and its new package versions
on 2026-12-13. Keep old release paths immutable.

Deploy full initial packages once, preserving secrets/settings/registry. A full
package upload restores included modes even if previously uninstalled; omit those
folders for a core-only update meant to preserve intentional removals. Later
individual module install/update/uninstall uses the existing content manager.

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
