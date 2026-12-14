# Module memory qualification

Device compatibility already uses the manifest's `targets` list:

```json
"targets": ["xiao_esp32c5"]
```

Core uses this at discovery, catalog checking, installation, activation and Demo
staging. `modules/compatibility.json` supplies target/core/capability metadata
bound to the catalog revision and exact manifest hashes, allowing the admin UI
to disable incompatible entries before install. Catalog schema 1 stays unchanged.
If this optional metadata is absent or stale, installation still verifies the
actual manifest and refuses an unsupported board. Incompatible entries cannot
be installed or activated on Pico. Do not
add a second device flag or infer compatibility from source file size, CPython
memory, or a successful host rendering fixture.

## Measure on the actual boards

The private app checkout includes `tests/hardware/module_memory.py`. This host-run
MicroPython observer starts the real LCData app with its normal display, package
loader and networking. It samples `gc.mem_free()` and `gc.mem_alloc()` around
module load, configure, frame rendering, snapshot and exit, plus HTTP request
handling. Python compilation/creation occurs inside the observed load call.
It catches module and HTTP memory exceptions for a failure report. It never
executes module Python on the Mac to estimate device memory.

1. Install the exact module version and downloads under test on the board.
2. In the benchmark file, set `MODULE_ID` to its package ID and `SCENARIO` to a
   short lowercase case ID, such as `match`, `birds-cycle` or `pacman`.
3. Close Thonny or disconnect its interpreter. From the app checkout run:

   ```sh
   .venv/bin/mpremote connect /dev/cu.usbmodem101 soft-reset run tests/hardware/module_memory.py | tee /tmp/fire-pico.log
   ```

   Use the correct port for each board. This stops the current app and starts
   the observed app. Do not run deployment or a second serial client concurrently.
4. Open web admin over AP or Wi-Fi, activate the module and exercise the named
   scenario. Keep it active for at least 180 seconds, including page polling,
   settings/snapshot requests, switching among installed content and applicable
   end-of-demo/restart behavior. Test every meaningful configuration in a separate
   run: Fire/Fireplace/Match, each game, bird cycling and largest installed
   collections, and any state with more concurrent content. HTTP responses are
   included in the measured window. Use actual worst cases, not just the default.
5. Wait for a line starting `LCDATA_MEMORY ` with a JSON report. Stop with Ctrl-C
   afterward and run `lcdata restart --port /dev/cu.usbmodem101` to resume normally.
   The observer restores its wrappers on exit. It does not remove AP support or
   write preferences itself; normal app controls still save their settings and normal failure quarantine
   remains enabled. A failed module may need enabling again in Content after
   diagnosis.
6. Repeat the **same cases, core version and firmware version** on the other board.
   Repeat under AP and station Wi-Fi as appropriate, using distinct case IDs
   (`match-ap`, `match-wifi`) on both boards. Do not publish whole console logs.

The report identifies module version and manifest SHA-256, board target, firmware,
core, scenario, sampled minimum free heap, maximum allocated heap, baseline free
heap, frames, active duration, HTTP requests and errors. It excludes passwords,
SSIDs, addresses, hardware IDs, captions and raw exception text.

The decrease from baseline free heap to sampled minimum free heap estimates
additional pressure during the case, including concurrent core/admin work.
Qualification uses total remaining headroom, rather than assuming every
allocation belongs only to the renderer.

A complete case requires 180 active seconds, at least three successful HTTP
requests, a successful response within the final 10 active seconds, and active
AP/Wi-Fi service. A failure or too little heap fails the
case; missing admin exercise or an interrupted short run is **incomplete**, not a
pass. All tested scenarios must pass for a board to remain a supported target.
The starting minimum free-heap reserve is 49,152 bytes, matching core's existing
activation guard. It is a conservative qualification policy, not a measured
universal requirement. It may be raised; the release tool refuses lower values.

These are **sampled MicroPython GC heap measurements**, not an exact instantaneous
peak profiler. Short-lived allocations inside a call and native firmware/network
heaps may be missed. The observer itself consumes some heap. Run repeated real
network/rendering stress cases and review failures; a passed sample report does
not prove every possible runtime state is safe. On-device reports are required;
host unit tests only test the measurement/classification logic.

## Set release compatibility from the reports

Run from this support checkout, supplying all case reports from both boards:

```sh
python3 tools/qualify_module.py modules/fireplace/4 --new-version 5 \
  --reports /tmp/fire-pico.log /tmp/fire-xiao.log
python3 tools/validate.py
```

The version numbers are examples: choose a new version above every existing
release. If Pico fails its measured reserve or raises `MemoryError` and XIAO
passes every matching case, the new manifest lists only `xiao_esp32c5`. If both
pass, an existing both-target release needs no metadata change. Incomplete,
stale or mismatched evidence and non-memory functional errors must be resolved
first. If neither passes, fix the module instead of publishing it. Protected
starter modules must keep support for both boards; fix their memory usage.

The tool verifies source resources, creates a new immutable version with the same
code/resources and the qualified `targets`, saves sanitized reports under
`benchmarks/<module>/<new-version>/`, and regenerates package catalogs. Validation
checks evidence against the original package checksum and rejects release code or
target changes that no longer match those measurements. Existing packages are
never edited. The reports describe the measured source version; only its target
metadata and release version change in the qualified copy.

Before publishing a new module or substantial renderer version, run the hardware
scenario matrix on both boards and retain its reports. Host CI cannot substitute
for these measurements. Review the new release, sync its app mirror as appropriate, run packaged-mode
checks, support integration and both builds before publication. This command does
not commit, push, deploy or execute downloaded packages. No current module has
been restricted based on guessed memory usage; physical measurements are pending.
