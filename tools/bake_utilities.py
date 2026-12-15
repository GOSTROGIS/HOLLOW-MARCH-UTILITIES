#!/usr/bin/env python3
"""Bake utility networks per region: data/regions/<slug>-utilities.json

Sources (free/open only, provenance recorded in each file + docs/utilities-plan.md):
- OpenStreetMap via Overpass (ODbL 1.0, (c) OpenStreetMap contributors):
  power lines/cables, pipelines by substance, substations/plants, towers/poles,
  masts, water towers/tanks, dams, water/wastewater works.
- Funnel catalogue (CONSULTING* mapping programme) unrestricted municipal
  ArcGIS layers under Open Government Licences, where a catalogue layer's
  municipality falls inside a region bbox (Fraser-valley regions only;
  most catalogue utility layers are distributionRestricted and are NOT used).

Budget: <=400 KB per region file; simplify lines (Douglas-Peucker), quantize
to local metres, drop poles first if over budget. Loads with the region in
the lazy streamer; never at world zoom.
"""
import json, math, sys, time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path.home() / "workspace/game-overworld-research/utility-cache"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "HOLLOW-MARCH-OVERWORLD utilities bake (github.com/GOSTROGIS/HOLLOW-MARCH-OVERWORLD)"}
ENDPOINTS = ["https://overpass-api.de/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter",
             "https://overpass.private.coffee/api/interpreter"]
BUDGET = 400_000

# Catalogue ArcGIS services (unrestricted, OGL) by region slug.
# (service base, licence label, catalogue theme->our type is per-layer name)
CATALOGUE = {
    "washhouse-row": [
        ("https://geodata.coquitlam.ca/arcgis/rest/services", "Open Government Licence - City of Coquitlam"),
        ("https://services9.arcgis.com/nz97KciUs5nOw64q/arcgis/rest/services", "Open Government Licence - City of Port Coquitlam"),
        ("https://services3.arcgis.com/A7O8YnTNtzRPIn7T/arcgis/rest/services", "Open Government Licence - City of New Westminster"),
    ],
    "rushlight-fen": [
        ("https://maps.whiterockcity.ca/server/rest/services", "White Rock Open Government License"),
    ],
}
# layer-name keyword -> utility type (catalogue layers)
LAYER_TYPES = [("sanitary", "sewer"), ("sewer", "sewer"), ("storm", "sewer"),
               ("water", "water"), ("hydrant", "water"), ("valve", "water"),
               ("fibre", "telecom"), ("fiber", "telecom"), ("telecom", "telecom"),
               ("streetlight", "power"), ("electric", "power"), ("gas", "gas")]

def overpass(name, query):
    cache = CACHE / f"{name}.json"
    if cache.exists() and cache.stat().st_size > 100:
        return json.loads(cache.read_text())
    for attempt in range(3):
        for ep in ENDPOINTS:
            try:
                r = requests.post(ep, data={"data": query}, headers=UA, timeout=300)
                if r.status_code == 200 and len(r.text) > 100:
                    data = r.json(); cache.write_text(r.text); return data
                print(name, ep, r.status_code)
            except Exception as e:
                print(name, ep, e)
        time.sleep(20 * (attempt + 1))
    raise SystemExit(f"Overpass failed {name}")

def dp(pts, tol):
    if len(pts) < 3: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop(); ax, ay = pts[a]; bx, by = pts[b]
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-9
        worst, wi = tol, -1
        for i in range(a + 1, b):
            d = abs((pts[i][0] - ax) * dy - (pts[i][1] - ay) * dx) / L
            if d > worst: worst, wi = d, i
        if wi > 0:
            keep[wi] = True; stack += [(a, wi), (wi, b)]
    return [p for p, k in zip(pts, keep) if k]

def regions():
    out = []
    proof = json.loads((ROOT / "data/proof-howe-sound.json").read_text())
    out.append(("howe-sound", proof["bbox"], (proof["origin"]["lat"], proof["origin"]["lon"])))
    for f in sorted((ROOT / "tools/regions").glob("*.json")):
        cfg = json.loads(f.read_text())
        out.append((f.stem, cfg["bbox"], tuple(cfg["origin"])))
    return out

def osm_utilities(slug, bbox, proj):
    S, W, N, E = bbox; bb = f"({S},{W},{N},{E})"
    q = f"""[out:json][timeout:240];
    (way["power"~"^(line|minor_line|cable)$"]{bb};
     way["man_made"="pipeline"]{bb};
     way["power"~"^(substation|plant)$"]{bb};
     way["man_made"~"^(water_works|wastewater_plant)$"]{bb};
     way["waterway"="dam"]{bb};
     node["power"~"^(tower|pole|substation|plant|generator)$"]{bb};
     node["man_made"~"^(mast|communications_tower|water_tower|storage_tank)$"]{bb};
    );out geom;"""
    raw = overpass(slug, q)
    lines, points = [], []
    for el in raw.get("elements", []):
        t = el.get("tags", {})
        if el["type"] == "way" and el.get("geometry"):
            pts = [proj(g["lat"], g["lon"]) for g in el["geometry"]]
            if t.get("power") in ("line", "minor_line", "cable"):
                lines.append({"t": "power", "k": t["power"], "p": pts})
            elif t.get("man_made") == "pipeline":
                sub = (t.get("substance") or "").lower()
                typ = "gas" if "gas" in sub else "water" if "water" in sub else \
                      "sewer" if "sew" in sub or "waste" in sub else "other"
                lines.append({"t": typ, "k": "pipeline:" + (sub or "?"), "p": pts})
            elif t.get("waterway") == "dam":
                lines.append({"t": "water", "k": "dam", "p": pts})
            else:  # substation/plant/works polygon -> centroid point
                cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
                typ = "power" if t.get("power") else "sewer" if "waste" in str(t.get("man_made")) else "water"
                points.append({"t": typ, "k": t.get("power") or t.get("man_made"), "p": [cx, cy]})
        elif el["type"] == "node":
            x, y = proj(el["lat"], el["lon"])
            if t.get("power"):
                points.append({"t": "power", "k": t["power"], "p": [x, y]})
            else:
                k = t.get("man_made")
                typ = "telecom" if k in ("mast", "communications_tower") else "water"
                points.append({"t": typ, "k": k, "p": [x, y]})
    return lines, points

def catalogue_utilities(slug, bbox, proj):
    """Query unrestricted catalogue ArcGIS services whose city is in-region."""
    S, W, N, E = bbox
    lines, points, used = [], [], []
    for base, licence in CATALOGUE.get(slug, []):
        cache = CACHE / f"cat-{slug}-{abs(hash(base)) % 99999}.json"
        if cache.exists():
            got = json.loads(cache.read_text())
        else:
            got = {"lines": [], "points": [], "layers": []}
            try:
                svc = requests.get(base, params={"f": "json"}, headers=UA, timeout=60).json()
            except Exception as e:
                print(slug, base, e); continue
            names = [s["name"] for s in svc.get("services", [])]
            for name in names:
                low = name.lower()
                if not any(k in low for k, _ in LAYER_TYPES): continue
                for suffix in ("FeatureServer", "MapServer"):
                    url = f"{base}/{name}/{suffix}"
                    try:
                        meta = requests.get(url, params={"f": "json"}, headers=UA, timeout=60).json()
                    except Exception:
                        continue
                    for layer in meta.get("layers", []):
                        lname = layer.get("name", "")
                        typ = next((v for k, v in LAYER_TYPES if k in lname.lower()), None)
                        if not typ: continue
                        q = {"where": "1=1", "geometry": f"{W},{S},{E},{N}",
                             "geometryType": "esriGeometryEnvelope", "inSR": 4326,
                             "spatialRel": "esriSpatialRelIntersects",
                             "outFields": "", "returnGeometry": "true",
                             "resultRecordCount": 2000, "f": "geojson"}
                        try:
                            r = requests.get(f"{url}/{layer['id']}/query", params=q,
                                             headers=UA, timeout=120)
                            feats = r.json().get("features", [])
                        except Exception:
                            continue
                        if not feats: continue
                        got["layers"].append(f"{name}/{lname} ({len(feats)})")
                        for f in feats:
                            g = f.get("geometry") or {}
                            if g.get("type") == "LineString":
                                got["lines"].append({"t": typ, "k": lname,
                                    "p": [proj(c[1], c[0]) for c in g["coordinates"]]})
                            elif g.get("type") == "MultiLineString":
                                for part in g["coordinates"]:
                                    got["lines"].append({"t": typ, "k": lname,
                                        "p": [proj(c[1], c[0]) for c in part]})
                            elif g.get("type") == "Point":
                                c = g["coordinates"]
                                got["points"].append({"t": typ, "k": lname, "p": list(proj(c[1], c[0]))})
                    break
            cache.write_text(json.dumps(got))
        lines += got["lines"]; points += got["points"]
        if got["layers"]:
            used.append({"service": base, "licence": licence, "layers": got["layers"]})
    return lines, points, used

def bake(slug, bbox, origin):
    lat0, lon0 = origin
    kx = 111320.0 * math.cos(math.radians(lat0)); ky = 110540.0
    proj = lambda lat, lon: [(lon - lon0) * kx, (lat - lat0) * ky]
    lines, points = osm_utilities(slug, bbox, proj)
    cl, cp, used = catalogue_utilities(slug, bbox, proj)
    lines += cl; points += cp
    for tol, drop_poles in ((12, False), (25, False), (25, True), (60, True)):
        L = [{"t": l["t"], "k": l["k"],
              "p": [[round(x), round(y)] for x, y in dp(l["p"], tol)]}
             for l in lines if len(l["p"]) > 1]
        L = [l for l in L if len(l["p"]) > 1]
        P = [{"t": p["t"], "k": p["k"], "p": [round(p["p"][0]), round(p["p"][1])]}
             for p in points if not (drop_poles and p["k"] == "pole")]
        counts = {}
        for x in L + P: counts[x["t"]] = counts.get(x["t"], 0) + 1
        doc = {"slug": slug, "bbox": bbox, "origin": {"lat": lat0, "lon": lon0},
               "counts": counts, "lines": L, "points": P,
               "sources": [{"source": "OpenStreetMap via Overpass",
                            "licence": "ODbL 1.0, (c) OpenStreetMap contributors"}] + used}
        blob = json.dumps(doc, separators=(",", ":"))
        if len(blob) <= BUDGET:
            break
    out = ROOT / f"data/regions/{slug}-utilities.json"
    out.write_text(blob)
    print(slug, len(blob), "bytes", counts, "lines", len(L), "points", len(P),
          "catalogue layers", sum(len(u["layers"]) for u in used))
    return {"slug": slug, "bytes": len(blob), "counts": counts,
            "lines": len(L), "points": len(P), "catalogue": used}

if __name__ == "__main__":
    want = sys.argv[1:] or None
    summary = []
    for s, b, o in regions():
        if want and s not in want: continue
        try: summary.append(bake(s, b, o))
        except Exception as e: print("SKIP", s, e)
    (ROOT / "data/utilities-index.json").write_text(json.dumps(summary, indent=1))
    print("total bytes", sum(s["bytes"] for s in summary))
