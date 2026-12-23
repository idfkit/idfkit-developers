from __future__ import annotations

# --8<-- [start:example]
from idfkit.versioned import AnyIDFDocument, as_version


def set_people_zone(doc: AnyIDFDocument, people: str, zone: str) -> None:
    """Point a People object at a zone, under whichever name the model's release uses."""
    if doc.version < (9, 6, 0):
        older = as_version(doc, before="9.6")  # 8.9 to 9.5
        older["People"][people].update(zone_or_zonelist_name=zone)
    else:
        newer = as_version(doc, since="9.6")  # 9.6 to the latest
        newer["People"][people].update(zone_or_zonelist_or_space_or_spacelist_name=zone)


# --8<-- [end:example]
