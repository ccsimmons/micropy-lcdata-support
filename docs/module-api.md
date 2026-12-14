# Module API 1

A module is a versioned LCData mode, not a pip/third-party dependency. The entry
file defines `create(context, settings)` returning one instance. Creation is
initialization; executable files are loaded only on activation.

| Hook | Purpose |
| --- | --- |
| create(context, settings) | Initialize using saved JSON settings; return instance |
| enter() | Activate; do not open a nested render loop |
| advance(elapsed_ms) | Optional periodic simulation hook before rendering |
| update(elapsed_ms, display) | Render one frame, cooperatively and with bounded work |
| configure(values) | Validate/apply settings; optionally return normalized settings dict |
| exit() | Deactivate, preserving only intended settings |
| close() | Release timers, tasks, buffers and resources, including after failures |

Required methods are enter/exit/update/configure/close. Optional caption uses the
shared Caption object; these initial packages own their captions rather than
exposing arbitrary core caption controls. A missing lifecycle method rejects
activation. No module calls display.show(), starts hardware drivers, owns Wi-Fi,
blocks with sleep, or writes a perpetual main loop. Core owns display presentation,
network lifecycle and the orange offline overlay.

`context.api/version/target/capabilities` identify shared services.
`context.load(path)` and `context.python(path)` load declared package resources;
`context.settings_path` supplies ordinary module-specific settings.
`context.character_store` is the shared validated artwork store, and
`context.themes` exposes the selected declarative theme service. No mode renderer
is supplied by core: the package defines its implementation and create() factory.

All ten standard module IDs use existing specialized controls and persistence.
Generic future modules can use configure(values) and optional normalized settings
results, bounded to 4 KiB. Timer/Feed-style actions are commands, not settings
snapshots. Shared networking/weather-data acquisition stays in core; display
rendering stays in the Weather module package.

Example entry:

```python
from modes.caption import Caption

def create(context, settings):
    class Module:
        caption = Caption('HELLO', True, 12)
        def enter(self): pass
        def exit(self): pass
        def configure(self, values):
            if values != {}:
                raise ValueError('No settings supported')
        def update(self, elapsed_ms, display):
            display.fill(0)
            display.text('HELLO', 40, 100, 65535)
            self.caption.draw(elapsed_ms, display, 65535)
        def close(self): pass
    return Module()
```

Use namespaced mode ID `module_<package-id>` for theme compatibility/default-mode
selection. Core's mode dropdown discovers installed compatible packages; unloaded
packages retain only small manifest/wrapper metadata. Installing an update does
not reload a running instance; Activate explicitly switches it. Configuration
changes use the module page's JSON control until a declarative form schema is added.

## All operating modes are packages — LCData 0.2.0

Every standard mode is now implemented in its package; the entry returns its
scene instance rather than requesting a core renderer. HAL/Weather/Character
use identical paths/API and are only marked non-removable. Existing controls
use canonical IDs; old module_hourglass/module_fireplace aliases normalize.
The initial build includes all ten packages; other packages remain discoverable
through the same catalog. See [storage and lifecycle](content.md).

Native mode actions retain their existing persistence rules: feeding/starting
does not serialize commands. Generic future module settings remain bounded JSON.
Character receives context.character_store and keeps artwork under a separate
downloadables/characters/catalog.json endpoint. Weather uses shared provider/cache state;
its renderer code unloads normally. Running Timer continues across views.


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


## Bundled library defaults — LCData 0.5.0

A `json_v1` module library may add `bundled`, a list of up to eight
`{id, name, entry}` items. Each entry is a declared `.json` resource in the
module package, and the library default must name one bundled item. Core merges
these into the ordinary installed library catalog with `protected: true`.
`context.library.load(id)` verifies the module resource size/checksum before
reading it. Individual removal and Remove All preserve these resources;
downloaded packages cannot shadow their IDs. The resources share the module's
version and lifecycle, rather than creating extra registry entries or a second
storage location. Use self-contained JSON for bundled defaults; binary
`resource()` remains for downloaded packages. See [City Skylines](city-skylines.md).


LCData 0.5.1 extends `context.library.resource(id, path)` to bundled items.
Resources must be declared in the owning module manifest and match its size/hash,
allowing bundled JSON cards with binary photos. Random downloads exclude bundled
IDs. Birds v3 uses this generic API for three protected offline photo cards.

## Device and memory qualification

The manifest's existing `targets` list is the device compatibility flag. Use
`["xiao_esp32c5"]` only after matching on-device reports show insufficient Pico
heap and successful XIAO operation. See [memory testing](memory-testing.md) for
the real-app observer, sampled-heap limits, web-admin stress requirements and
new-version qualification tool. Do not infer heap from host fixtures or rewrite
an existing release to change targets.
