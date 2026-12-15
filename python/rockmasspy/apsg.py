"""Conector con apsg (estereogramas): pasa planos, líneas y familias de RockMassPy a apsg y de vuelta.

Requiere apsg (pip install rockmasspy[apsg], Python 3.12 o superior); se importa solo al llamar.
Misma convención en las dos librerías: dirección de buzamiento / buzamiento y tendencia / inmersión, hemisferio
inferior. `apsg.fol(dd, d)` es `PlaneOrientation(dd, d)` y `apsg.lin(t, p)` es `LineOrientation(t, p)`.
El κ de `fisher_stats` es el estimador (N - 1)/(N - R); apsg puede dar N/(N - R): no son el mismo número.
Los nombres de los `folset` son códigos de familia: nunca un id_tramo ni un id_talud.
"""

import sys
from collections.abc import Iterable

from . import _rockmasspy_core as rm
from .slopes import JointRecord
from .table_io import _optional

UNGROUPED = "sin_familia"  # clave de las filas de JointRecord sin familia


def _apsg():
    if sys.version_info < (3, 12):
        raise ImportError("the apsg connector needs Python 3.12 or newer (apsg requires it)")
    return _optional("apsg", "apsg")


def to_apsg(items: Iterable, *, name: str | None = None):
    """PlaneOrientation → apsg.folset, LineOrientation → apsg.linset, JointRecord → dict de folset por familia.

    `name` nombra el folset o linset (no aplica a JointRecord: ahí el nombre es la familia).
    """
    ap = _apsg()
    items = list(items)
    if not items:
        raise ValueError("to_apsg needs at least one item")
    kinds = {type(i) for i in items}
    if len(kinds) > 1:
        raise TypeError("to_apsg takes items of one type: PlaneOrientation, LineOrientation or JointRecord")
    kind = kinds.pop()
    named = {} if name is None else {"name": name}
    if kind is rm.PlaneOrientation:
        return ap.folset([ap.fol(p.dip_direction_deg, p.dip_deg) for p in items], **named)
    if kind is rm.LineOrientation:
        return ap.linset([ap.lin(x.trend_deg, x.plunge_deg) for x in items], **named)
    if kind is JointRecord:
        if name is not None:
            raise ValueError("name does not apply to JointRecord: each folset is named after its familia")
        groups: dict[str, list] = {}
        for j in items:
            groups.setdefault(j.familia or UNGROUPED, []).append(ap.fol(j.dip_direction_deg, j.dip_deg))
        return {k: ap.folset(v, name=k) for k, v in groups.items()}
    raise TypeError(f"to_apsg does not take {kind.__name__}: give PlaneOrientation, LineOrientation or JointRecord")


def _plane(f) -> rm.PlaneOrientation:
    dd, d = f.geo
    return rm.PlaneOrientation(dd % 360.0, d)


def _line(x) -> rm.LineOrientation:
    t, p = x.geo
    return rm.LineOrientation(t % 360.0, p)


def from_apsg(obj):
    """apsg.fol → PlaneOrientation, apsg.lin → LineOrientation; folset y linset → listas de ellos."""
    ap = _apsg()
    if isinstance(obj, ap.fol):
        return _plane(obj)
    if isinstance(obj, ap.lin):
        return _line(obj)
    if isinstance(obj, ap.folset):
        return [_plane(f) for f in obj]
    if isinstance(obj, ap.linset):
        return [_line(x) for x in obj]
    raise TypeError(f"from_apsg does not take {type(obj).__name__}: give apsg fol, lin, folset or linset")
