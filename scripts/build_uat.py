"""Build the offline county index from the pinned TopoJSON in UAT.md."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import sys
import zipfile

TARGET = Path(__file__).resolve().parents[1] / "custom_components/cod_galben/uat.zip"
SHA256 = "672ebf5f73684182bf59c1fcc46dbc16f90c89c6a62e2b502ba71d967e97ded5"


def ring_points(arcs, indices):
    points = []
    for idx in indices:
        arc = arcs[idx] if idx >= 0 else arcs[~idx][::-1]
        if points and points[-1] != arc[0]:
            raise ValueError("Disconnected arcs")
        points.extend(arc[1:] if points else arc)
    if points[0] != points[-1]:
        raise ValueError("Open ring")
    return points


def build(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Unexpected source checksum")
    source = json.loads(raw)
    for arc in source["arcs"]:
        x = y = 0
        for pair in arc:
            x += pair[0]
            y += pair[1]
            pair[:] = [x, y]
    counties = defaultdict(list)
    for item in next(iter(source["objects"].values()))["geometries"]:
        props = item["properties"]
        name = " ".join(w if w in ("de", "din", "la", "cu", "pe", "și") else w.title()
                        for w in props["name"].lower().split())
        polys = item["arcs"] if item["type"] == "MultiPolygon" else [item["arcs"]]
        for poly in polys:
            rings = [ring_points(source["arcs"], indices) for indices in poly]
            xs, ys = zip(*rings[0])
            bounds = [min(xs), min(ys), max(xs), max(ys)]
            for ring in rings:
                for i in range(len(ring) - 1, 0, -1):
                    ring[i] = [a-b for a,b in zip(ring[i], ring[i-1])]
            counties[props["countyMn"]].append([name, bounds, rings])
    with zipfile.ZipFile(TARGET, "w") as archive:
        for code, records in sorted(counties.items()):
            data = json.dumps([source["transform"], records], separators=(",", ":"))
            archive.writestr(zipfile.ZipInfo(code + ".json"), data, zipfile.ZIP_DEFLATED)
    print(len(counties), "counties,", TARGET.stat().st_size, "bytes")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
