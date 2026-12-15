"""Conector con apsg: ida y vuelta y los mismos polos, intersecciones y Fisher que el núcleo (datos inventados)."""

import sys

import pytest

import rockmasspy as rm
from rockmasspy import apsg as conn
from rockmasspy.slopes import JointRecord


@pytest.fixture
def ap():
    return pytest.importorskip("apsg")


# 40 planos inventados alrededor de 57/70
PLANES = [rm.PlaneOrientation(51 + 3 * ((k * 7) % 5), 67 + (k * 3) % 7) for k in range(40)]


def test_planes_and_lines_round_trip(ap):
    fs = conn.to_apsg(PLANES, name="F1")
    assert type(fs) is ap.folset and fs.name == "F1" and len(fs) == 40
    back = conn.from_apsg(fs)
    for p, q in zip(PLANES, back):
        assert q.dip_direction_deg == pytest.approx(p.dip_direction_deg, abs=1e-9)
        assert q.dip_deg == pytest.approx(p.dip_deg, abs=1e-9)
    lines = [rm.LineOrientation(240, 20), rm.LineOrientation(10, 5)]
    ls = conn.to_apsg(lines)
    assert type(ls) is ap.linset
    flat = [v for x in conn.from_apsg(ls) for v in (x.trend_deg, x.plunge_deg)]
    assert flat == pytest.approx([240, 20, 10, 5], abs=1e-9)
    one = conn.from_apsg(ap.fol(60, 70))
    assert (one.dip_direction_deg, one.dip_deg) == pytest.approx((60, 70), abs=1e-9)


def test_same_geometry_as_the_core(ap):
    pole = conn.from_apsg(ap.lin(ap.fol(60, 70).pole()))
    core = rm.pole_of(rm.PlaneOrientation(60, 70))
    assert (pole.trend_deg, pole.plunge_deg) == pytest.approx((core.trend_deg, core.plunge_deg), abs=1e-9)
    x = conn.from_apsg(ap.fol(60, 70) ** ap.fol(200, 45))
    i = rm.plane_intersection(rm.PlaneOrientation(60, 70), rm.PlaneOrientation(200, 45))
    assert (x.trend_deg, x.plunge_deg) == pytest.approx((i.trend_deg, i.plunge_deg), abs=1e-9)


def test_same_fisher_as_the_core(ap):
    st = rm.fisher_stats([rm.pole_of(p) for p in PLANES])
    fs = conn.to_apsg(PLANES)
    v = fs.halfspace().to_vec().fisher_statistics()
    assert st.alpha95_deg == pytest.approx(v["alpha"], rel=1e-9)
    mean = conn.from_apsg(ap.lin(fs.R().pole()))
    # apsg promedia los ejes con otra fórmula: el polo medio difiere en ~1e-4 grados
    assert (mean.trend_deg, mean.plunge_deg) == pytest.approx((st.mean.trend_deg, st.mean.plunge_deg), abs=1e-3)


def test_joint_records_grouped_by_familia(ap):
    rows = [JointRecord("T-01", "F1", 70, 60, 2), JointRecord("T-01", "F1", 72, 62, 3),
            JointRecord("T-02", "F2", 45, 200, 4), JointRecord("T-02", None, 30, 100, 5)]
    sets = conn.to_apsg(rows)
    assert sorted(sets) == ["F1", "F2", conn.UNGROUPED]
    assert len(sets["F1"]) == 2 and sets["F1"].name == "F1"
    assert sets[conn.UNGROUPED].name == conn.UNGROUPED
    assert all("T-0" not in s.name for s in sets.values())  # el id_tramo nunca va al nombre
    with pytest.raises(ValueError, match="familia"):
        conn.to_apsg(rows, name="X")


def test_unsupported_inputs(ap):
    with pytest.raises(ValueError, match="at least one"):
        conn.to_apsg([])
    with pytest.raises(TypeError, match="one type"):
        conn.to_apsg([rm.PlaneOrientation(10, 20), rm.LineOrientation(10, 20)])
    with pytest.raises(TypeError, match="tuple"):
        conn.to_apsg([(10, 20)])
    with pytest.raises(TypeError, match="from_apsg does not take"):
        conn.from_apsg([1, 2])


def test_missing_extra_names_it(monkeypatch):
    monkeypatch.setitem(sys.modules, "apsg", None)
    if sys.version_info >= (3, 12):
        with pytest.raises(ImportError, match=r"rockmasspy\[apsg\]"):
            conn.to_apsg(PLANES)
    monkeypatch.setattr(sys, "version_info", (3, 11, 0))
    with pytest.raises(ImportError, match="Python 3.12"):
        conn.from_apsg(None)
