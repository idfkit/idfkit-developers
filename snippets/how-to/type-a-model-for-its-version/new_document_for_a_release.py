from __future__ import annotations

# --8<-- [start:example]
from idfkit import new_document
from idfkit.versioned import IDFDocumentV9_4

blank = new_document(version=(9, 4, 0))  # a 9.4 model, but typed IDFDocument: the latest release
fixture = new_document(IDFDocumentV9_4)  # a 9.4 model, typed for 9.4
fixture.zones.add("Office")
fixture["Zone"]["Office"].update(ceiling_height=3.0)  # checked against 9.4's Zone
# --8<-- [end:example]
