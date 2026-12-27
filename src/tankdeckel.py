#!/usr/bin/env python3
"""Parametrischer Tankdeckel fuer den Rasentraktor Viking GT 12 S.

Ohne Argumente entstehen Deckel und Testring in der erprobten Groesse (Variante B).
Beispiel fuer ein anderes Mass:

    python src/tankdeckel.py --steg 38.0 --aussen 45.0 --label A --out build

Alle Masse in Millimetern. Der Deckel liegt in Druckposition: Oberseite auf dem
Druckbett (z = 0), Oeffnung nach oben.
"""
import argparse
from pathlib import Path

import manifold3d as m3
import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

# --- Gewinde -----------------------------------------------------------------
STEIGUNG = 4.23      # geschaetzt (6 Gaenge/Zoll), am Stutzen erprobt
STEGTIEFE = 1.2      # radial, je Seite
STEG_FUSS = 2.8      # Stegbreite am Gewindegrund
STEG_KOPF = 0.8      # Stegbreite innen
UMDREHUNGEN = 1.75

# --- Deckel ------------------------------------------------------------------
HOEHE = 30.0
DICHTFLAECHE = 14.0  # Hoehe der Dichtflaeche ueber der Oberseite
KUPPEL_R = 14.5
KUPPEL_H = 5.0
MULDEN = 28
SEGMENTE = 180


def _flaeche(p):
    x, y = np.asarray(p, float).T
    return 0.5 * np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))


def drehkoerper(punkte):
    """Rotationskoerper aus einem (Radius, Hoehe)-Profil."""
    p = np.array(punkte, float)
    if _flaeche(p) < 0:
        p = p[::-1].copy()
    return Manifold.revolve(CrossSection([p]), SEGMENTE)


def schrift(text, groesse, y=0.0, spiegeln=False):
    pfad = TextPath((0, 0), text, size=groesse,
                    prop=FontProperties(family="DejaVu Sans", weight="bold"))
    b = pfad.get_extents()
    polys = []
    for q in pfad.to_polygons():
        q = np.array(q[:-1]) - [(b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2]
        if spiegeln:
            q[:, 0] *= -1
        polys.append(q + [0, y])
    if _flaeche(max(polys, key=lambda q: abs(_flaeche(q)))) < 0:
        polys = [q[::-1].copy() for q in polys]
    return CrossSection(polys)


def gewinde(r_grund, z0):
    """Rechtsgaengiger Innengewindesteg, der an beiden Enden auslaeuft."""
    n = int(UMDREHUNGEN * SEGMENTE) + 1
    auslauf = SEGMENTE / 8
    v, f = [], []
    for i in range(n):
        a = 2 * np.pi * i / SEGMENTE
        z = z0 + STEIGUNG * i / SEGMENTE
        k = min(1, i / auslauf, (n - 1 - i) / auslauf)
        t = max(0.02, STEGTIEFE * k)
        c = STEG_FUSS / 2 - (STEG_FUSS - STEG_KOPF) / 2 * k
        for r, h in ((r_grund + .6, -STEG_FUSS / 2), (r_grund, -STEG_FUSS / 2),
                     (r_grund - t, -c), (r_grund - t, c),
                     (r_grund, STEG_FUSS / 2), (r_grund + .6, STEG_FUSS / 2)):
            v.append((r * np.cos(a), r * np.sin(a), z + h))
    for i in range(n - 1):
        for j in range(6):
            a, b = 6 * i + j, 6 * i + (j + 1) % 6
            f += [(a, b, b + 6), (a, b + 6, a + 6)]
    for j in range(1, 5):
        f += [(0, j + 1, j), (6 * n - 6, 6 * n - 6 + j, 6 * n - 6 + j + 1)]
    netz = trimesh.Trimesh(v, f, process=False)
    if netz.volume < 0:
        netz.invert()
    return Manifold(m3.Mesh(np.array(netz.vertices, np.float32),
                            np.array(netz.faces, np.uint32)))


def griffmulden(koerper, ro, hoehe, z):
    for a in np.linspace(0, 2 * np.pi, MULDEN, endpoint=False):
        koerper -= Manifold.cylinder(hoehe, 1.4, 1.4, 32).translate(
            [(ro + .7) * np.cos(a), (ro + .7) * np.sin(a), z])
    return koerper


def deckel(steg, aussen, label=""):
    r, ro = steg / 2 + STEGTIEFE, aussen / 2
    h, zs, rk, zk = HOEHE, DICHTFLAECHE, KUPPEL_R, KUPPEL_H
    # Aussenform: Kuppel, 45-Grad-Schulter, Griffring
    d = drehkoerper([(0, 0), (rk - 1, 0), (rk, 1), (rk, zk), (ro, zk + ro - rk),
                     (ro, h - .4), (ro - .4, h), (0, h)])
    d = griffmulden(d, ro, h, zk)
    # Innenraum mit Fase am Rand
    d -= drehkoerper([(0, zs), (r, zs), (r, h - .5), (r + .5, h + .01), (0, h + .01)])
    # Schwallschutz: Dom mit Trichterkammer, Bohrung 2 mm nach unten in den Tank
    d += drehkoerper([(0, zs - 1), (13, zs - 1), (13, 17), (8, 22), (0, 22)])
    d -= drehkoerper([(0, 3), (10, 3), (10, 9), (1, 18), (1, 23), (0, 23)])
    # Entlueftung: Bohrung 1,6 mm seitlich aus der Kammer
    d -= Manifold.cylinder(rk, .8, .8, 24).rotate([0, 90, 0]).translate([7, 0, 4.1])
    d += gewinde(r, zs + 6)
    # Gravur in der Oberseite (gespiegelt, weil sie auf dem Druckbett liegt)
    gravur = schrift("BENZIN", 4.8, 2.5 if label else 0, True)
    if label:
        gravur += schrift(label, 4.8, -5, True)
    return d - Manifold.extrude(gravur, .7).translate([0, 0, -.1])


def testring(steg, aussen, label=""):
    """Gewinde und Wand wie beim Deckel, zum schnellen Pruefen der Passung."""
    r, ro, h = steg / 2 + STEGTIEFE, aussen / 2, 10.0
    b = drehkoerper([(r, 0), (ro, 0), (ro, h), (r, h)])
    b = griffmulden(b, ro, h + 1, -.5) + gewinde(r, 1.4)
    if label:
        b += (Manifold.cube([10, 11, 3], True).translate([0, -(ro + 4.5), 1.5])
              - Manifold.cylinder(30, r + 1.2, r + 1.2, SEGMENTE).translate([0, 0, -1]))
    b = b.trim_by_plane([0, 0, 1], 0).trim_by_plane([0, 0, -1], -h)
    if label:
        b += Manifold.extrude(schrift(label, 6, -(ro + 5)), .8).translate([0, 0, 2.9])
    return b


def als_netz(koerper):
    g = koerper.to_mesh()
    n = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
    if not n.is_watertight or n.volume <= 0 or len(koerper.decompose()) != 1:
        raise ValueError("Geometrie ist nicht geschlossen - Masse pruefen")
    return n


def main():
    p = argparse.ArgumentParser(description="Tankdeckel Viking GT 12 S erzeugen")
    p.add_argument("--steg", type=float, default=38.6,
                   help="Innen-Durchmesser an den Gewindestegen (Standard: 38.6)")
    p.add_argument("--aussen", type=float, default=45.4,
                   help="Aussen-Durchmesser (Standard: 45.4)")
    p.add_argument("--label", default="B", help="Kennung im Teil, '' fuer keine")
    p.add_argument("--out", type=Path, default=Path("modell"))
    a = p.parse_args()
    if (a.aussen - a.steg) / 2 - STEGTIEFE < 2:
        p.error("Wand zu duenn: aussen muss mindestens steg + 6.4 mm sein")
    a.out.mkdir(parents=True, exist_ok=True)
    for name, k in (("tankdeckel", deckel), ("testring", testring)):
        n = als_netz(k(a.steg, a.aussen, a.label))
        n.apply_translation([128, 128, 0])  # Mitte eines 256er-Druckbetts
        for endung in ("3mf", "stl"):
            szene = trimesh.Scene()
            szene.add_geometry(n, node_name=name, geom_name=name)
            (szene if endung == "3mf" else n).export(a.out / f"{name}.{endung}")
        print(name, "x".join(f"{x:.1f}" for x in n.extents), f"mm, {n.volume/1000:.1f} cm3")


if __name__ == "__main__":
    main()
