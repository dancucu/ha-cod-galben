"""Offline UAT lookup. All file access runs in HA's executor."""
from functools import lru_cache
import json
import logging
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError

_LOGGER = logging.getLogger(__name__)
INDEX = Path(__file__).with_name("uat.zip")


def _inside(x, y, ring):
    """Even/odd crossing test over a closed, delta-encoded ring."""
    a, b = ring[0]
    inside = False
    for dx, dy in ring[1:]:
        c, d = a + dx, b + dy
        if (b > y) != (d > y) and x < a + dx * (y - b) / dy:
            inside = not inside
        a, b = c, d
    return inside


@lru_cache(maxsize=64)
def home_uat(county: str, latitude: float, longitude: float) -> str | None:
    """Return a name only for a home inside the configured county."""
    if not (43 < latitude < 49 and 20 < longitude < 30):
        return None
    try:
        with ZipFile(INDEX) as archive:
            transform, records = json.loads(archive.read(county + ".json"))
        sx, sy = transform["scale"]
        tx, ty = transform["translate"]
        x, y = (longitude - tx) / sx, (latitude - ty) / sy
        for name, (west, south, east, north), rings in records:
            if west <= x <= east and south <= y <= north:
                if _inside(x, y, rings[0]) and not any(
                    _inside(x, y, hole) for hole in rings[1:]
                ):
                    return name
    except (OSError, BadZipFile, KeyError, ValueError, TypeError, IndexError,
            ZeroDivisionError, ZlibError, EOFError):
        _LOGGER.warning("Cannot read UAT boundaries for %s", county)
    return None
