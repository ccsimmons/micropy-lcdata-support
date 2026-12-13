# Birds

Birds is an optional module with 100 North American bird cards, emphasizing
familiar eastern species. Birds v3 requires LCData 0.5.1 and includes protected
Bald Eagle, Eastern Bluebird and Northern Cardinal defaults with offline photos
and full credits. The other 97 birds are optional downloads. Each card contains a real
80×80 photograph plus name, habitat, food, nesting and conservation labels.
The photos are cropped/resized photographs, not generated approximations.

## Controls

Install Birds, activate it, then open its page. Select one installed bird or
choose **Cycle installed birds**, with **Seconds per bird** from 1 to 3600
(default 30). Display settings and selection are stored on the device; cycling
advances in active rendered time and never writes a setting every frame.
Only the current photo remains loaded. An empty library shows Download birds.

**Check Available** lists individual downloads. **Download Random**
first checks the catalog and selects exactly the requested number of uninstalled,
birds without replacement; compatibility is checked during installation. The editable count is 1–99 and is remembered
per module in the browser. If fewer birds remain, it reports that count and asks
for a smaller number. Existing birds are never counted as new random downloads.
Downloads run as one serialized job. Completed birds survive a later network,
checksum, storage or cancellation failure; incomplete staged files are discarded.

Remove individual birds or use **Remove All** (with a browser confirmation).
This removes downloaded extras while retaining the three protected defaults,
the module and its display preferences.
Removed birds stay removed across restart and are never automatically reseeded.
The shared Remove All implementation preserves protected content in every library.

Photo author, image license, modification note and links to the photograph,
license and data reference appear at the bottom of the module page for the
currently displayed bird. The LCD footer scrolls photo attribution/license and
data credit. [Full photo credits](../downloadables/birds/CREDITS.md) are also
available in the repository and each downloaded card carries its own credits.

## Data and images

Photos come from Wikimedia Commons under individual reusable licenses; CC BY-SA
photo derivatives retain that license. Each package records the credited creator,
license URL, original file page and the crop/resize/color conversion performed.
The source photograph is unretouched apart from crop/resizing and RGB565 conversion.
All 100 square crops were inspected; the original lead image was replaced where
needed to use a recognizable real photograph.

Facts are concise original category labels from tools/birds/species.tsv, with a
Wikipedia revision reference on each card. Global IUCN status is read from the
referenced article infobox; **LC is displayed as Low Concern**. This is distinct
from Cornell's own concern scoring. Habitats/foods/nest types are simplified and
not exhaustive. Neither Cornell photos nor bulk Cornell descriptions are copied.
Source checks are dated 2026-12-13; future status changes require reviewed versions.

The 100 packages total **1,452,867 bytes**, plus a 25,525-byte discovery catalog
and the repository credits document. Device filesystem allocation adds overhead;
allow around 3 MB free when planning to install every bird. Installation retains
its existing free-space reserve and stops safely on insufficient storage.

## Implementation and verification

Module: `modules/birds/1/`; content: `downloadables/birds/<id>/1/`.
The library is declared as `json_v1`, using the same installer, registry, selection
and removal controls as other module libraries. A generic verified `resource()`
loader supplies the RGB565 image. Generic select/number controls supply display
configuration; there is no bird-specific core HTTP route or downloader.

Data-library catalogs now allow 100 items / 32 KiB, while module/theme catalogs
retain 16 items. The registry allows 256 records / 64 KiB. Tests cover 100-item
install/restart, resource integrity, exact random counts, duplicates, cancellation,
partial failures, insufficient uninstalled items, and durable/protected removal.
Five card tests cover all 100 facts/photos/credits/layouts, playback and validation.

Actual app validation: **186 host tests**, syntax checks, local installation and
rendering of all 100 packages, and both builds pass (56 Pico / 55 XIAO files).
The initial build still includes only protected starter content; Birds and its
cards are optional downloads. Prior HAL default, deployment, recovery and logging
work is preserved. No commit, push, live publication, MicroPython execution or
physical-device validation has been performed for Birds. Publish the matching
core 0.5.1 and support changes before using these new downloads on a device.

Publisher regeneration uses `tools/birds/build_collection.py` with Pillow 13 in
a host environment. It caches source downloads outside the repository and refuses
to change committed version files. CI validates existing assets without network
access or Pillow. Future corrections must use new immutable package versions.
