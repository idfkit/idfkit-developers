from __future__ import annotations

# --8<-- [start:example]
from typing import TypeAlias

from idfkit import load_idf
from idfkit.versioned import IDFDocumentV9_3, IDFDocumentV9_4, IDFDocumentV9_5

# No shipped type names a range closed at both ends, so the annotation lists its releases.
From9_3Before9_6: TypeAlias = IDFDocumentV9_3 | IDFDocumentV9_4 | IDFDocumentV9_5


def people_zones(doc: From9_3Before9_6) -> dict[str, str]:
    return {people.name: people.zone_or_zonelist_name for people in doc["People"]}


people_zones(load_idf("legacy.idf", since="9.3", before="9.6"))  # typed as the same three releases
# --8<-- [end:example]
