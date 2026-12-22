Prototype for systemmodell.md. All inputs are placeholder assumptions (see proto.py); output is NOT a result.

    cd forskning/pypsa/2026-12-21/prototype
    uv run --python 3.12 --with pypsa --with highspy --with "netcdf4<1.7.3" python proto.py 168   # hours: 168, 2184, 8760

An older netcdf4 is needed on macOS arm64 (no wheel for the newest). Tested with PyPSA 1.4.0. pyproject.toml is untouched.
