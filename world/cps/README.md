# world/cps: readers for Forza bundles and textures

**Moved from suderek22/AzimuthModStudio at d784abe (Car Pack Studio 0.2.3-beta), unchanged:** `__init__.py`,
`bundle.py`, `model.py` and `swatch.py` from its `cps/` folder. MIT, by suderek, the same as the rest of this
repository.

They keep the package name `cps`, so the tools import them as before (`from cps.bundle import Bundle`):

- `bundle.py` reads the "burG" bundle container that `.modelbin` and `.swatchbin` files use. `build_prop_fix.py`
  needs it, and with it its tests are back.
- `model.py` reads models from a bundle. Needs NumPy.
- `swatch.py` reads Durango-tiled textures. It detiles through Car Pack Studio's `xg.dll`, so it works on Windows only,
  with that DLL in reach. `build_thumbnails.py` uses it, only when it runs.

`__init__.py` still carries Car Pack Studio's name and version, as moved. The rest of Car Pack Studio stays in its own
repository.
