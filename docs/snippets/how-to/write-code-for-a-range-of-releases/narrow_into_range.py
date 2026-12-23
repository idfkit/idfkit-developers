from __future__ import annotations

from idfkit.versioned import IDFDocumentSince9_6


def space_areas(doc: IDFDocumentSince9_6) -> dict[str, float | None]:
    return {space.name: None for space in doc["Space"]}


# --8<-- [start:example]
from idfkit import load_idf
from idfkit.versioned import AnyIDFDocument, as_version


def report_spaces(doc: AnyIDFDocument) -> dict[str, float | None]:
    if doc.version < (9, 6, 0):
        return {}  # a model before 9.6 has no Space objects
    return space_areas(as_version(doc, since="9.6"))  # checked again at run time


# When the code loads the file itself, the loader takes the same range.
space_areas(load_idf("model.idf", since="9.6"))  # TypeError if the file is older than 9.6
# --8<-- [end:example]
