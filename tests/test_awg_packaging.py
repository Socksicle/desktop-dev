import pytest

from utils.ota_manifest import validate_delta_relpath


@pytest.mark.parametrize(
    "path",
    [
        "amneziawg.exe",
        "bin/amneziawg/amneziawg.exe",
        "bin/amneziawg/wintun.dll",
        "AmneziaWG/amneziawg.exe",
        "AmneziaWG/wintun.dll",
        "assets/../../AmneziaWG/amneziawg.exe",
    ],
)
def test_ota_rejects_native_awg_install_targets(path):
    with pytest.raises(ValueError):
        validate_delta_relpath(path)
