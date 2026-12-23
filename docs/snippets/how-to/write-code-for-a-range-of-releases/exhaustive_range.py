from __future__ import annotations

# --8<-- [start:example]
from typing_extensions import assert_never

from idfkit.versioned import IDFDocumentSince23_2


# From 23.2 on, heater_fuel_type reads as 12 choices, so a match can be exhaustive.
def is_district_heated(doc: IDFDocumentSince23_2, heater_name: str) -> bool:
    fuel = doc["WaterHeater:Mixed"][heater_name].heater_fuel_type
    match fuel:
        case "DistrictHeatingWater" | "DistrictHeatingSteam":
            return True
        case (
            "Coal"
            | "Diesel"
            | "Electricity"
            | "FuelOilNo1"
            | "FuelOilNo2"
            | "Gasoline"
            | "NaturalGas"
            | "OtherFuel1"
            | "OtherFuel2"
            | "Propane"
        ):
            return False
        case _:
            assert_never(fuel)  # reported if a choice is left unhandled


# --8<-- [end:example]
