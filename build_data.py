"""
Build the web-app data files from the shapefiles + election CSV.

Outputs (in ./data):
  ed{yy}.geojson     election-district polygons for each year (WGS84, simplified)
  county.geojson     county outlines (WGS84)
  votes{yy}.json     {race: {edKey: [total,dem,rep,con,rtl,lib,ind,oth,blank]}}
  meta.json          years, races per year, county names, field list

Only needs numpy + pandas. Run:  python build_data.py
"""
import json
import math
import os
import struct
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data")
YEARS = [20, 21, 22, 23, 24, 25, 26]
FIELDS = ["total", "dem", "rep", "con", "rtl", "lib", "ind", "oth", "blank"]
SIMPLIFY_M = 3.0      # Douglas-Peucker tolerance in metres (UTM space)
DECIMALS = 5          # ~1 m


# ---------------------------------------------------------------- DBF / SHP
def read_dbf(path):
    b = open(path, "rb").read()
    n = struct.unpack("<i", b[4:8])[0]
    hs, rs = struct.unpack("<HH", b[8:12])
    fields, pos = [], 32
    while b[pos] != 0x0D:
        fields.append((b[pos:pos + 11].split(b"\0")[0].decode(), b[pos + 16]))
        pos += 32
    rows = []
    for i in range(n):
        r = b[hs + i * rs: hs + (i + 1) * rs]
        o, d = 1, {}
        for name, ln in fields:
            d[name] = r[o:o + ln].decode("utf8", "replace").strip()
            o += ln
        rows.append(d)
    return rows


def read_shp_polygons(path):
    """Returns list (one per record) of list-of-rings (each Nx2 float array) or None."""
    b = open(path, "rb").read()
    pos, out = 100, []
    while pos < len(b):
        clen = struct.unpack(">i", b[pos + 4:pos + 8])[0] * 2
        body = b[pos + 8: pos + 8 + clen]
        pos += 8 + clen
        st = struct.unpack("<i", body[:4])[0]
        if st == 0:
            out.append(None)
            continue
        if st not in (5, 15, 25):
            raise ValueError(f"unsupported shape type {st}")
        nparts, npts = struct.unpack("<ii", body[36:44])
        parts = list(struct.unpack(f"<{nparts}i", body[44:44 + 4 * nparts])) + [npts]
        off = 44 + 4 * nparts
        pts = np.frombuffer(body, "<f8", npts * 2, off).reshape(npts, 2)
        out.append([pts[parts[i]:parts[i + 1]] for i in range(nparts)])
    return out


# ------------------------------------------------------------ projection
def utm18_to_lonlat(xy):
    """Inverse UTM zone 18N (GRS80), Kruger series."""
    a, f = 6378137.0, 1 / 298.257222101
    k0, lon0 = 0.9996, math.radians(-75.0)
    n = f / (2 - f)
    A = a / (1 + n) * (1 + n**2 / 4 + n**4 / 64)
    beta = [n / 2 - 2 * n**2 / 3 + 37 * n**3 / 96,
            n**2 / 48 + n**3 / 15,
            17 * n**3 / 480]
    delta = [2 * n - 2 * n**2 / 3 - 2 * n**3,
             7 * n**2 / 3 - 8 * n**3 / 5,
             56 * n**3 / 15]
    xi = xy[:, 1] / (k0 * A)
    eta = (xy[:, 0] - 500000.0) / (k0 * A)
    xi_p, eta_p = xi.copy(), eta.copy()
    for j, bj in enumerate(beta, start=1):
        xi_p -= bj * np.sin(2 * j * xi) * np.cosh(2 * j * eta)
        eta_p -= bj * np.cos(2 * j * xi) * np.sinh(2 * j * eta)
    chi = np.arcsin(np.sin(xi_p) / np.cosh(eta_p))
    lat = chi.copy()
    for j, dj in enumerate(delta, start=1):
        lat += dj * np.sin(2 * j * chi)
    lon = lon0 + np.arctan2(np.sinh(eta_p), np.cos(xi_p))
    return np.column_stack([np.degrees(lon), np.degrees(lat)])


def nysp_li_ft_to_lonlat(xy):
    """Inverse Lambert Conformal Conic (2SP), NAD83 / NY Long Island, US feet."""
    a, f = 6378137.0, 1 / 298.257222101
    e = math.sqrt(2 * f - f * f)
    ft = 0.3048006096012192
    p1, p2, p0, l0 = (math.radians(v) for v in
                      (40.66666666666666, 41.03333333333333, 40.16666666666666, -74.0))

    def m(p): return math.cos(p) / math.sqrt(1 - e * e * math.sin(p) ** 2)

    def t(p):
        return math.tan(math.pi / 4 - p / 2) / (((1 - e * math.sin(p)) / (1 + e * math.sin(p))) ** (e / 2))
    n = (math.log(m(p1)) - math.log(m(p2))) / (math.log(t(p1)) - math.log(t(p2)))
    F = m(p1) / (n * t(p1) ** n)
    rho0 = a * F * t(p0) ** n
    x = (xy[:, 0] - 984250.0) * ft
    y = xy[:, 1] * ft
    rho = np.sign(n) * np.hypot(x, rho0 - y)
    theta = np.arctan2(np.sign(n) * x, np.sign(n) * (rho0 - y))
    tt = (rho / (a * F)) ** (1 / n)
    phi = np.pi / 2 - 2 * np.arctan(tt)
    for _ in range(8):
        phi = np.pi / 2 - 2 * np.arctan(tt * ((1 - e * np.sin(phi)) / (1 + e * np.sin(phi))) ** (e / 2))
    lon = theta / n + l0
    return np.column_stack([np.degrees(lon), np.degrees(phi)])


# ------------------------------------------------------------ geometry
def dp_simplify(pts, tol):
    """Iterative Douglas-Peucker on an open polyline (Nx2)."""
    n = len(pts)
    if n < 3:
        return pts
    keep = np.zeros(n, bool)
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        s, e = stack.pop()
        if e <= s + 1:
            continue
        seg = pts[s + 1:e]
        p0, p1 = pts[s], pts[e]
        d = p1 - p0
        L = math.hypot(d[0], d[1])
        if L == 0:
            dist = np.hypot(seg[:, 0] - p0[0], seg[:, 1] - p0[1])
        else:
            dist = np.abs(d[0] * (seg[:, 1] - p0[1]) - d[1] * (seg[:, 0] - p0[0])) / L
        i = int(np.argmax(dist))
        if dist[i] > tol:
            m = s + 1 + i
            keep[m] = True
            stack.append((s, m))
            stack.append((m, e))
    return pts[keep]


def simplify_ring(ring, tol):
    """Simplify closed ring; returns ring (closed) or None when it collapses."""
    pts = ring[:-1] if np.array_equal(ring[0], ring[-1]) else ring
    if len(pts) <= 4:
        return np.vstack([pts, pts[:1]]) if len(pts) >= 3 else None
    # split at the point farthest from start so closed-ring endpoints are stable
    far = int(np.argmax(np.hypot(*(pts - pts[0]).T)))
    a = dp_simplify(pts[:far + 1], tol)
    b = dp_simplify(np.vstack([pts[far:], pts[:1]]), tol)
    res = np.vstack([a[:-1], b[:-1]])
    if len(res) < 3:
        return None
    return np.vstack([res, res[:1]])


def signed_area(r):
    x, y = r[:, 0], r[:, 1]
    return 0.5 * float(np.sum(x[:-1] * y[1:] - x[1:] * y[:-1]))


def point_in_ring(pt, r):
    x, y = pt
    x1, y1, x2, y2 = r[:-1, 0], r[:-1, 1], r[1:, 0], r[1:, 1]
    cond = (y1 > y) != (y2 > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        xin = (x2 - x1) * (y - y1) / (y2 - y1) + x1
    return bool(np.sum(cond & (x < xin)) % 2)


def build_multipolygon(rings_utm, tol, project):
    """Shapefile ring orientation: clockwise (area<0) = outer, ccw = hole."""
    outers, holes = [], []
    for ring in rings_utm:
        if len(ring) < 4:
            continue
        area = signed_area(ring)
        s = simplify_ring(ring, tol)
        if s is None or len(s) < 4:
            if area < 0:      # never lose an outer ring entirely
                s = ring
            else:
                continue
        (outers if area < 0 else holes).append(s)
    if not outers:
        return None
    polys = [[o] for o in outers]
    for h in holes:
        for p in polys:
            if point_in_ring(h[0], p[0]):
                p.append(h)
                break
    out = []
    for p in polys:
        poly = []
        for i, r in enumerate(p):
            ll = np.round(project(r), DECIMALS)
            # GeoJSON (RFC 7946): outer ccw, holes cw -> reverse shapefile order
            poly.append(ll[::-1].tolist())
        out.append(poly)
    return {"type": "MultiPolygon", "coordinates": out}


def dump(obj, path):
    with open(path, "w", encoding="utf8") as fh:
        json.dump(obj, fh, separators=(",", ":"))
    print(f"   wrote {os.path.relpath(path, HERE)}  {os.path.getsize(path)/1e6:.1f} MB")


# ------------------------------------------------------------ main
def ed_key(county, mcd, ward, ed):
    return f"{county}-{int(mcd)}-{int(ward)}-{int(ed)}"


def build_geometry(yy, csv_keys):
    base = os.path.join(HERE, f"ed{yy}")
    recs = read_dbf(base + ".dbf")
    shapes = read_shp_polygons(base + ".shp")
    assert len(recs) == len(shapes), (len(recs), len(shapes))
    feats, seen = [], set()
    for rec, rings in zip(recs, shapes):
        if not rings:
            continue
        key = ed_key(rec["COUNTY"], rec["MCD"], rec["WARD"], rec["ED"])
        geom = build_multipolygon(rings, SIMPLIFY_M, utm18_to_lonlat)
        if geom is None:
            continue
        # a few EDs may be split in several polygons -> keep each as its own feature
        feats.append({"type": "Feature", "properties": {"k": key}, "geometry": geom})
        seen.add(key)
    matched = len(seen & csv_keys)
    print(f"   ed{yy}: {len(feats)} polygons, {len(seen)} unique EDs, "
          f"{matched} have election rows ({len(csv_keys)} ED keys in CSV for that year)")
    dump({"type": "FeatureCollection", "features": feats}, os.path.join(OUT, f"ed{yy}.geojson"))


def build_counties():
    base = os.path.join(HERE, "county")
    recs = read_dbf(base + ".dbf")
    shapes = read_shp_polygons(base + ".shp")
    prj = open(base + ".prj").read()
    if "UTM" in prj and "18" in prj:
        proj = utm18_to_lonlat
    else:  # assume geographic degrees
        proj = lambda a: a
    feats = []
    for rec, rings in zip(recs, shapes):
        if not rings:
            continue
        geom = build_multipolygon(rings, SIMPLIFY_M if proj is utm18_to_lonlat else 0.0002, proj)
        feats.append({"type": "Feature",
                      "properties": {"c": rec["COUNTYFP20"], "name": rec["NAME20"],
                                     "p": [float(rec["INTPTLAT20"]), float(rec["INTPTLON20"])]},
                      "geometry": geom})
    dump({"type": "FeatureCollection", "features": feats}, os.path.join(OUT, "county.geojson"))
    print("   county projection:", prj[:40])


def ring_centroid(ring):
    x, y = ring[:, 0], ring[:, 1]
    cr = x[:-1] * y[1:] - x[1:] * y[:-1]
    a = cr.sum() / 2
    if abs(a) < 1e-18:
        return ring[:-1].mean(axis=0)
    return np.array([((x[:-1] + x[1:]) * cr).sum() / (6 * a), ((y[:-1] + y[1:]) * cr).sum() / (6 * a)])


def build_neighborhoods():
    base = os.path.join(HERE, "nynta2020")
    recs = read_dbf(base + ".dbf")
    shapes = read_shp_polygons(base + ".shp")
    feats = []
    for rec, rings in zip(recs, shapes):
        if not rings:
            continue
        geom = build_multipolygon(rings, 10.0, nysp_li_ft_to_lonlat)   # 10 ft tolerance
        if geom is None:
            continue
        big = max((r for r in rings if len(r) >= 4), key=lambda r: abs(signed_area(r)))
        c = np.round(nysp_li_ft_to_lonlat(ring_centroid(big)[None, :])[0], DECIMALS)
        feats.append({"type": "Feature",
                      "properties": {"a": rec["NTAAbbrev"], "n": rec["NTAName"],
                                     "p": [float(c[1]), float(c[0])]},
                      "geometry": geom})
    dump({"type": "FeatureCollection", "features": feats}, os.path.join(OUT, "neighborhoods.geojson"))


DISTRICTS = [   # (output name, shapefile base, number field, state filter)
    ("assembly", "cb_2024_36_sldl_500k", "SLDLST", None),
    ("senate",   "cb_2024_36_sldu_500k", "SLDUST", None),
    ("congress", "cb_2024_us_cd119_500k", "CD119FP", "36"),
]


def build_districts():
    """Assembly / State Senate / Congress boundaries (Census cartographic files, NAD83 degrees)."""
    for name, shp, fld, state in DISTRICTS:
        base = os.path.join(HERE, shp)
        recs = read_dbf(base + ".dbf")
        shapes = read_shp_polygons(base + ".shp")
        feats = []
        for rec, rings in zip(recs, shapes):
            if not rings or (state and rec["STATEFP"] != state):
                continue
            geom = build_multipolygon(rings, 0.0002, lambda a: a)
            if geom is None:
                continue
            big = max((r for r in rings if len(r) >= 4), key=lambda r: abs(signed_area(r)))
            c = np.round(ring_centroid(big), DECIMALS)
            feats.append({"type": "Feature",
                          "properties": {"d": str(int(rec[fld])), "p": [float(c[1]), float(c[0])]},
                          "geometry": geom})
        print(f"   {name}: {len(feats)} districts")
        dump({"type": "FeatureCollection", "features": feats}, os.path.join(OUT, f"{name}.geojson"))


def main():
    if "--districts" in sys.argv:  # only legislative district layers
        os.makedirs(OUT, exist_ok=True)
        build_districts()
        return
    if "--extras" in sys.argv:     # only county + neighborhood layers
        os.makedirs(OUT, exist_ok=True)
        build_counties()
        build_neighborhoods()
        return
    os.makedirs(OUT, exist_ok=True)
    print("Reading CSV ...")
    df = pd.read_csv(os.path.join(HERE, "elecdata20-26.csv"), dtype={"county": str})
    codes = pd.read_csv(os.path.join(HERE, "Race_codes.csv"))
    names = {int(r.race): r.RaceName for r in codes.itertuples()}

    # 'oth' is empty in the export -> derive it as the remainder of the total
    for f in FIELDS:
        df[f] = pd.to_numeric(df[f], errors="coerce")
    has_data = df["dem"].notna()
    for f in ["rtl", "lib", "ind"]:
        df.loc[has_data, f] = df.loc[has_data, f].fillna(0)
    named = df[["dem", "rep", "con", "rtl", "lib", "ind", "blank"]].sum(axis=1)
    derived = (df["total"] - named).clip(lower=0)
    df["oth"] = df["oth"].fillna(derived.where(has_data))

    meta = {"fields": FIELDS, "years": {}, "counties": {}}
    meta["counties"] = {r.county: r.cnty_name for r in
                        df[["county", "cnty_name"]].drop_duplicates().itertuples()}

    for yy in YEARS:
        print(f"Year 20{yy}")
        d = df[df["yr"] == yy].copy()
        d["k"] = (d["county"] + "-" + d["mcd"].astype(str) + "-"
                  + d["ward"].astype(str) + "-" + d["ed"].astype(str))
        # several contests of one race (e.g. multiple judgeships / council seats)
        # share a key -> add them up
        g = d.groupby(["race", "k"], sort=False)[FIELDS].sum(min_count=1).reset_index()
        votes, racelist = {}, []
        for race, sub in g.groupby("race"):
            arr = sub[FIELDS].to_numpy()
            votes[str(race)] = {
                k: [None if math.isnan(v) else int(v) for v in row]
                for k, row in zip(sub["k"], arr)
            }
            racelist.append({"race": int(race),
                             "name": names.get(int(race), f"Race {int(race)}"),
                             "eds": int(len(sub))})
        racelist.sort(key=lambda r: r["race"])
        meta["years"][f"20{yy}"] = {"yy": yy, "races": racelist}
        dump(votes, os.path.join(OUT, f"votes{yy}.json"))
        build_geometry(yy, set(d["k"]))

    print("Counties")
    build_counties()
    build_neighborhoods()
    build_districts()
    dump(meta, os.path.join(OUT, "meta.json"))
    print("Done.")


if __name__ == "__main__":
    sys.exit(main())
