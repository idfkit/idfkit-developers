from __future__ import annotations

# --8<-- [start:example]
from idfkit.versioned import AnyIDFDocument, IDFDocumentV9_4, as_version


def rename_office(doc: AnyIDFDocument) -> None:
    model = as_version(doc, IDFDocumentV9_4)  # the same document; TypeError unless it is 9.4
    model["People"]["Office"].update(zone_or_zonelist_name="Open office")


# --8<-- [end:example]
