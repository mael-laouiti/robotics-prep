"""Study content for the ITI8800 exam prep app."""
from .s01_04 import SEMINARS_1_4
from .s05_08 import SEMINARS_5_8
from .s09_11 import SEMINARS_9_11
from .s12_14 import SEMINARS_12_14
from .pas import PAS

SEMINARS = SEMINARS_1_4 + SEMINARS_5_8 + SEMINARS_9_11 + SEMINARS_12_14
UNITS = SEMINARS + PAS  # 16 study units: S1..S14, PA01, PA02

UNIT_BY_ID = {u["id"]: u for u in UNITS}


def ap_pool(unit):
    """Active-participation (essay) question pool of a unit."""
    if unit["kind"] == "pa":
        return unit["essay"]
    return unit["ap"]


def mcq_pool(unit):
    return unit.get("mcq", [])
