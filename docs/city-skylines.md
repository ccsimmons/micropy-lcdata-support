# City Skylines

City Skylines displays original animated pixel silhouettes on the 135×240 LCD.
Choose a city from the module page; the selection is saved for the next visit or
restart. There are no external image services or network requests while rendering.
Requires LCData 0.5.0 or later.

| City | Availability | Landmarks and animation |
| --- | --- | --- |
| Atlanta | Included, protected | Bank of America Plaza crown, Westin silhouette and rotating SkyView wheel |
| Chicago | Included, protected | Willis Tower twin antennas with blinking beacons and Hancock-style cross bracing |
| NYC | Included, protected | Empire State Building with blinking mast and Chrysler-style crown |
| LA | Downloadable/removable | US Bank Tower silhouette, Hollywood sign and swaying palms |
| Paris | Downloadable/removable | Eiffel Tower lattice with sparkling tip |
| London | Downloadable/removable | Elizabeth Tower clock and rotating London Eye |

Each scene includes a twilight sky, twinkling windows, waterfront reflections and
small moving traffic. These are stylized original drawings, rather than photos or
geographically exact panoramas.

Install **City Skylines** through Content → Modules. Atlanta, Chicago and NYC
are resources of the module package and immediately appear in its city selector.
Use **Check available Cities** to download LA, Paris or London. Removing the
selected downloaded city selects Atlanta; Remove All preserves the three defaults.
Removing the optional module itself removes access to its bundled scenes until
it is reinstalled. Initial app builds still contain only the protected starter
modules; City Skylines is an optional module download.

The module manifest declares a generic `json_v1` library with `bundled` entries.
Bundled entries reference checksum-verified JSON files in the module package and
are always protected in shared library controls. Downloaded city packages use
`downloadables/cities/<id>/<version>/` and cannot replace bundled IDs. No
city-specific routes, downloader, registry or protected-ID policy is added to core.

Source: [module](../modules/city_skylines/1/module.py),
[download catalog](../downloadables/cities/catalog.json). All artwork is drawn
from code and city geometry maintained in this repository; no photo attribution
or downloaded image assets are required.
