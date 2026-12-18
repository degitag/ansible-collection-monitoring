from pathlib import Path
import runpy

import pytest

FILES = Path(__file__).parents[2] / "roles/alloy/files"
render = runpy.run_path(str(FILES / "alloy-enable-textfile"))["render"]
metrics = runpy.run_path(str(FILES / "alloy-host-status"))["metrics"]


@pytest.mark.parametrize("name", ["host", "linux", "local"])
def test_textfile(name):
    conf = 'prometheus.exporter.unix "' + name + '" {\n  filesystem {\n  }\n}\n'
    result = render(conf, "/var/lib/metrics")
    assert result.count("textfile") == 1
    assert render(result, "/var/lib/metrics") == result
    with pytest.raises(ValueError):
        render(result, "/var/lib/other")
    with pytest.raises(ValueError):
        render(conf + conf, "/var/lib/metrics")


def test_reboot(tmp_path):
    packages = tmp_path / "reboot-required.pkgs"
    packages.write_text('linux-image-6.1\nlinux-image-6.1\ninvalid"\n')
    assert "linux_reboot_required 0" in metrics(tmp_path, 42)
    assert "package=" not in metrics(tmp_path, 42)
    (tmp_path / "reboot-required").touch()
    data = metrics(tmp_path, 43)
    assert "linux_reboot_required 1" in data
    assert data.count("package=") == 1
    assert "linux-image-6.1" in data
    packages.unlink()
    assert 'package="unknown"' in metrics(tmp_path, 44)
