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
characters/catalog.json endpoint. Weather uses shared provider/cache state;
its renderer code unloads normally. Running Timer continues across views.
