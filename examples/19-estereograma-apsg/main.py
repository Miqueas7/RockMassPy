"""Ejemplo 19: estereograma con apsg y revisión cinemática y de cuñas con RockMassPy. Todo es inventado.

Uso: python main.py [carpeta]   (por omisión, una temporal; ahí queda estereograma.png)
Requiere: pip install rockmasspy[apsg] (Python 3.12+)
"""
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import apsg  # noqa: E402
import numpy as np  # noqa: E402

import rockmasspy as rm  # noqa: E402
from rockmasspy.apsg import from_apsg, to_apsg  # noqa: E402
from rockmasspy.slopes import JointRecord  # noqa: E402

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
out.mkdir(parents=True, exist_ok=True)

# 1. Tres familias inventadas (dirección de buzamiento / buzamiento medios), 25 juntas cada una
rng = np.random.default_rng(19)
MEDIAS = {"F1": (125, 65), "F2": (235, 60), "F3": (330, 25)}
rows = [JointRecord("T-sintetico", fam, float(np.clip(d + rng.normal(0, 4), 1, 89)), float((dd + rng.normal(0, 6)) % 360),
                    k + 2)
        for fam, (dd, d) in MEDIAS.items() for k in range(25)]
sets = to_apsg(rows)  # dict de apsg.folset por familia
print("Familias:", ", ".join(f"{k} ({len(v)})" for k, v in sets.items()))

# 2. Estereograma de apsg: polos, densidad y plano medio de cada familia
s = apsg.StereoNet(title="Familias inventadas")
s.contour(apsg.folset([f for fs in sets.values() for f in fs]), sigma=2)
for fam, fs in sets.items():
    s.pole(fs, label=fam)
    s.great_circle(fs.R(), label=f"{fam} medio")
png = out / "estereograma.png"
s.savefig(png)
print("Estereograma:", png.name)

# 3. Los planos medios vuelven a RockMassPy; Fisher del núcleo sobre los mismos datos
medios = {}
for fam, fs in sets.items():
    planos = from_apsg(fs)
    st = rm.fisher_stats([rm.pole_of(p) for p in planos])
    medios[fam] = from_apsg(fs.R())
    m = medios[fam]
    print(f"{fam}: plano medio {m.dip_direction_deg:.1f}/{m.dip_deg:.1f}, alfa95 {st.alpha95_deg:.2f} grados, "
          f"kappa {st.kappa:.1f}")

# 4. Cinemática de Markland contra una cara inventada de 180/70 con fricción de 30 grados
cara = rm.PlaneOrientation(180, 70)
kin = rm.KinematicInput(face=cara, friction_deg=30, lateral_limit_deg=20)
print("\nCinemática (cara 180/70, fricción 30)")
for fam, p in medios.items():
    c = rm.check_plane(p, kin)
    print(f"  {fam}: planar {'sí' if c.planar else 'no'}, volteo flexural {'sí' if c.flexural_toppling else 'no'}")
pares = [("F1", "F2"), ("F1", "F3"), ("F2", "F3")]
for a, b in pares:
    i = rm.plane_intersection(medios[a], medios[b])
    c = rm.check_intersection(i, kin)
    print(f"  {a} x {b}: intersección {i.trend_deg:.1f}/{i.plunge_deg:.1f}, cuña {'sí' if c.wedge_primary else 'no'}")

# 5. Factor de seguridad de la cuña F1 x F2 con resistencias inventadas
def junta(plano, c_kpa, phi):
    j = rm.WedgeJoint()
    j.plane, j.cohesion, j.friction_deg, j.water_pressure = plano, c_kpa, phi, 0.0
    return j


w = rm.WedgeInput()
w.joint1, w.joint2 = junta(medios["F1"], 10, 32), junta(medios["F2"], 10, 32)
w.face, w.upper = cara, rm.PlaneOrientation(180, 0)
w.height_m, w.unit_weight, w.kh = 15, 26, 0.0
r = rm.wedge_fs(w)
print(f"\nCuña F1 x F2 (altura 15 m, c 10 kPa, fricción 32): FS {r.factor_of_safety:.2f}, "
      f"peso {r.weight:.0f} kN")
