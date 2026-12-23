from __future__ import annotations

# --8<-- [start:example]
from idfkit import load_idf
from idfkit.versioned import AnyIDFDocument, IDFDocumentV9_4


def zone_ceiling_heights(doc: AnyIDFDocument) -> dict[str, float | None]:
    """Each zone's ceiling height, for a model of any supported release."""
    heights: dict[str, float | None] = {}
    for zone in doc["Zone"]:  # inferred from the document; no Zone annotation needed
        height = zone.ceiling_height  # float | "Autocalculate" | None, as every release reads it
        heights[zone.name] = height if isinstance(height, float) else None
    return heights


zone_ceiling_heights(load_idf("model.idf"))  # a model of whatever release the file is
zone_ceiling_heights(load_idf("legacy.idf", as_type=IDFDocumentV9_4))  # a model typed for 9.4
# --8<-- [end:example]
