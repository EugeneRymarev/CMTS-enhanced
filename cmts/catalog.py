"""Native revisions, ordered by upgrade priority. Keep imports explicit for PyInstaller."""
from types import ModuleType
from typing import NamedTuple

from .payloads import controls_hd, controls_sd
from .payloads.legacy import (
    legacy018, legacy019, legacy0110, legacy0111,
    legacy0112, legacy0113, legacy0114, legacy0115,
    legacy0116, legacy0117, legacy0118,
    legacy_plan_sd, legacy_plan_hd, legacy_sample_sd, legacy_sample_hd,
    legacy_0119_sd, legacy_0119_hd,
    legacy_topup_sd, legacy_topup_hd,
    legacy_empty_sd, legacy_empty_hd, legacy_fill_sd, legacy_fill_hd,
)


class Revision(NamedTuple):
    payload: ModuleType
    suffix: str
    hd: bool = False


CURRENT_SD = 20
CURRENT_HD = "20 HD"

# Suffixes are stable identifiers for existing installations.
REVISIONS = {
    CURRENT_HD: Revision(controls_hd, "-tools-v0120-hd", hd=True),
    CURRENT_SD: Revision(controls_sd, "-tools"),
    "19 HD": Revision(legacy_0119_hd, "-tools-v0119-hd", hd=True),
    19: Revision(legacy_0119_sd, "-tools-v0119-sd"),
    "19-dev.5 HD": Revision(legacy_topup_hd, "-tools-topup-hd", hd=True),
    "19-dev.5 SD": Revision(legacy_topup_sd, "-tools-topup-sd"),
    "19-dev.4 HD": Revision(legacy_fill_hd, "-tools-fill-hd", hd=True),
    "19-dev.4 SD": Revision(legacy_fill_sd, "-tools-fill-sd"),
    "19-dev.3 HD": Revision(legacy_empty_hd, "-tools-empty-hd", hd=True),
    "19-dev.3 SD": Revision(legacy_empty_sd, "-tools-empty-sd"),
    "19-dev.2 HD": Revision(legacy_sample_hd, "-tools-sample-hd", hd=True),
    "19-dev.2 SD": Revision(legacy_sample_sd, "-tools-sample-sd"),
    "19-dev HD": Revision(legacy_plan_hd, "-tools-room-plan-hd", hd=True),
    "19-dev SD": Revision(legacy_plan_sd, "-tools-room-plan-sd"),
    18: Revision(legacy0118, "-tools-v0118"),
    17: Revision(legacy0117, "-tools-v0117", hd=True),
    16: Revision(legacy0116, "-tools-v0116"),
    15: Revision(legacy0115, "-tools-v0115"),
    14: Revision(legacy0114, "-tools-v0114"),
    13: Revision(legacy0113, "-tools-v0113"),
    12: Revision(legacy0112, "-tools-v0112"),
    11: Revision(legacy0111, "-tools-v0111"),
    10: Revision(legacy0110, "-tools-v0110"),
    9: Revision(legacy019, "-tools-v019"),
    8: Revision(legacy018, "-tools-v018"),
}
