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

`context.api/version/target/capabilities` identify services. `context.load(path)`
reads a declared package resource; `context.python(path)` executes another declared
.py file in a fresh namespace so multi-file modules need no global import-path
changes. Access is scoped by declared package files, but Python itself is trusted
and unsandboxed. `context.settings_path` is the module-specific data path;
configure results are atomically persisted by core. Configuration data is bounded
to 4 KiB on loading; keep writes equally small. `context.hourglass()` and
`context.fireplace()` expose shared rendering implementations for the first
adapter packages. `context.themes` provides the selected declarative theme service.
Declare capabilities instead of assuming these services exist on future hardware.

The Hourglass proof of concept deliberately wraps the existing shared renderer
and accepts `{ "color": "#E5BC69" }`. Fireplace currently accepts `{}` only.
Their built-in modes remain unchanged. Independent future modules can draw their
own scenes through the supplied display interface and reuse shared caption/text
helpers. Import only MicroPython-compatible core/stdlib APIs; no third-party
runtime dependencies, machine-specific bytecode or firmware assumptions.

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
