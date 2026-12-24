from __future__ import annotations

# --8<-- [start:example]
from typing import TypeVar

from idfkit import load_idf, new_document
from idfkit.versioned import IDFDocumentSince26_1, IDFDocumentV26_1

# 26.1 and later. Bound to the range, so each call hands back the caller's own type.
Since26_1T = TypeVar("Since26_1T", bound=IDFDocumentSince26_1)


def use_district_steam(doc: Since26_1T) -> Since26_1T:
    for heater in doc["WaterHeater:Mixed"]:
        heater.heater_fuel_type = "DistrictHeatingSteam"  # both releases accept it
    return doc


latest = use_district_steam(new_document())  # IDFDocument, the latest release
older = use_district_steam(load_idf("older.idf", as_type=IDFDocumentV26_1))  # IDFDocumentV26_1
either = use_district_steam(load_idf("model.idf", since="26.1"))  # IDFDocumentV26_1 | IDFDocument
# --8<-- [end:example]
