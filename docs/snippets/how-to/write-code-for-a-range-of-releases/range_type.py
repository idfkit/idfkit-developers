from __future__ import annotations

# --8<-- [start:example]
from idfkit.versioned import IDFDocumentSince9_6


def space_areas(doc: IDFDocumentSince9_6) -> dict[str, float | None]:
    """Each Space's floor area, as entered. Typed through every release from 9.6 on."""
    areas: dict[str, float | None] = {}
    for space in doc["Space"]:  # a typed Space of whichever release the document is
        area = space.floor_area
        areas[space.name] = area if isinstance(area, float) else None
    return areas


# --8<-- [end:example]
