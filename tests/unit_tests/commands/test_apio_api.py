# This file is part of the Apio project
# (C) 2016-present FPGAwars
# Project authors:
#   * Jesús Arroyo (Jesus89) (2016-2019)
#   * Juan Gonzalez (obijuan) (2019-2024)
#   * The Apio Team (2024-present)
# License: GPLv2

"""Test for the "apio api" command."""

# NOTE: 'apio api scan-devices' require apio packages (for libusb1 lib)
# and thus, is tested in the integration tests.

import json
import os
from pathlib import Path
from types import SimpleNamespace

from click.testing import CliRunner
import pytest
from tests.conftest import ApioRunner
from apio.commands.apio import apio_top_cli as apio
from apio.utils import env_options
from apio.commands import apio_api

# TODO: Add more tests


def test_apio_api_get_boards(apio_runner: ApioRunner):
    """Test "apio api get-boards" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio api get-boards -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(apio, ["api", "get-boards", "-t", "xyz"])
        sb.assert_result_ok(result)
        assert "xyz" in result.output
        assert "alhambra-ii" in result.output

        # -- Execute "apio api get-boards -t xyz -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-boards", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert data["boards"]["alhambra-ii"] == {
            "description": "Alhambra II",
            "fpga": {
                "id": "ice40hx4k-tq144-8k",
                "definition": {
                    "arch": "ice40",
                    "vendor-part": "ICE40HX4K-TQ144",
                    "size": "8k",
                    "ice40-params": {
                        "nextpnr-type": "hx8k",
                        "nextpnr-package": "tq144:4k",
                    },
                },
            },
            "programmer": {
                "id": "openfpgaloader",
                "definition": {
                    "command": "openFPGALoader",
                    "args": "--force-terminal-mode --verify",
                },
            },
        }


def test_apio_api_get_fpgas(apio_runner: ApioRunner):
    """Test "apio api get-fpgas" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio api get-fpgas -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(apio, ["api", "get-fpgas", "-t", "xyz"])
        sb.assert_result_ok(result)
        assert "xyz" in result.output
        assert "ice40hx4k-tq144-8k" in result.output

        # -- Execute "apio api get-fpgas -t xyz -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-fpgas", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert data["fpgas"]["ice40hx4k-tq144-8k"] == {
            "arch": "ice40",
            "vendor-part": "ICE40HX4K-TQ144",
            "size": "8k",
            "ice40-params": {
                "nextpnr-type": "hx8k",
                "nextpnr-package": "tq144:4k",
            },
        }


def test_apio_api_get_programmers(apio_runner: ApioRunner):
    """Test "apio api get-programmers" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio api get-programmers -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-programmers", "-t", "xyz"]
        )
        sb.assert_result_ok(result)
        assert "xyz" in result.output
        assert "openfpgaloader" in result.output

        # -- Execute "apio api get-programmers -t xyz -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-programmers", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert data["programmers"]["openfpgaloader"] == {
            "command": "openFPGALoader",
            "args": "--force-terminal-mode --verify",
        }


def test_apio_api_get_commands(apio_runner: ApioRunner):
    """Test "apio api get-commands" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio api get-commands -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(apio, ["api", "get-commands", "-t", "xyz"])
        sb.assert_result_ok(result)
        assert "xyz" in result.output
        assert '"apio"' in result.output
        assert '"api"' in result.output
        assert '"get-boards"' in result.output

        # -- Execute "apio api get-commands -t xyz -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-commands", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert (
            data["commands"]["apio"]["commands"]["api"]["commands"][
                "get-boards"
            ]
            == {}
        )


def test_apio_api_get_packages(apio_runner: ApioRunner):
    """Test "apio api get-packages" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio api get-packages -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(apio, ["api", "get-packages", "-t", "xyz"])
        sb.assert_result_ok(result)
        assert '"packages":' in result.output
        assert '"oss-cad-suite":' in result.output

        # -- Execute "apio api get-packages -t xyz -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-packages", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert (
            "yosys-release-tag"
            in data["packages"]["oss-cad-suite"]["build-info"]
        )


def test_apio_api_get_config(apio_runner: ApioRunner):
    """Test "apio api get-config" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio api get-config -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(apio, ["api", "get-config", "-t", "xyz"])
        sb.assert_result_ok(result)
        assert '"config":' in result.output
        assert '"YOSYS_LIB":' in result.output

        # -- Execute "apio api get-config -t xyz -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-config", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert "YOSYS_LIB" in data["config"]["platform-env"]["define-consts"]


def test_apio_api_get_system(apio_runner: ApioRunner):
    """Test "apio api get-system" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio api get-system -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(apio, ["api", "get-system", "-t", "xyz"])
        sb.assert_result_ok(result)
        assert "xyz" in result.output
        assert '"apio-cli-version"' in result.output
        assert '"python-version"' in result.output

        # -- Execute "apio api get-system -t xyz -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-system", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert data["system"]["remote-config-file-url"].endswith(".jsonc")
        # -- APIO_DEFINITIONS may be predefined by the developer.
        expected_dir = env_options.get(
            env_options.APIO_DEFINITIONS, str(sb.packages_dir / "definitions")
        )
        assert Path(data["system"]["apio-definitions-dir"]) == Path(
            str(expected_dir)
        )


def test_apio_api_get_project(apio_runner: ApioRunner):
    """Test "apio api get-project" """

    with apio_runner.in_sandbox() as sb:

        # -- Create a fake apio project
        sb.write_default_apio_ini()

        sb.write_file("synth0.v", "")
        sb.write_file("tb_0.sv", "")

        os.makedirs("src1")
        sb.write_file("src1/synth1.sv", "")
        sb.write_file("src1/synth2.sv", "")
        sb.write_file("src1/tb1_tb.sv", "")

        # -- Execute "apio api get-project -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(apio, ["api", "get-project", "-t", "xyz"])
        sb.assert_result_ok(result)
        assert '"default"' in result.output
        assert '"envs"' in result.output

        # -- Execute "apio api get-project -t xyz  -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-project", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)

        print("\nActual data:")
        print(json.dumps(data, indent=2))
        print()

        print(data)

        assert data == {
            "timestamp": "xyz",
            "project": {
                "active-env": {
                    "name": "default",
                    "options": {"board": "alhambra-ii", "top-module": "main"},
                },
                "envs": ["default"],
                "synth-files": [
                    "synth0.v",
                    "tb_0.sv",
                    f"src1{os.sep}synth1.sv",
                    f"src1{os.sep}synth2.sv",
                ],
                "test-benches": [f"src1{os.sep}tb1_tb.sv"],
                "board": {
                    "id": "alhambra-ii",
                    "is-custom": False,
                    "definition": {
                        "description": "Alhambra II",
                        "fpga-id": "ice40hx4k-tq144-8k",
                        "programmer": {
                            "id": "openfpgaloader",
                            "extra-args": "-b ice40_generic --vid ${VID} "
                            + "--pid ${PID} --busdev-num ${BUS}:${DEV}",
                        },
                        "usb": {
                            "vid": "0403",
                            "pid": "6010",
                            "product-regex": "^Alhambra II.*",
                        },
                    },
                },
                "fpga": {
                    "id": "ice40hx4k-tq144-8k",
                    "is-custom": False,
                    "definition": {
                        "arch": "ice40",
                        "vendor-part": "ICE40HX4K-TQ144",
                        "size": "8k",
                        "ice40-params": {
                            "nextpnr-type": "hx8k",
                            "nextpnr-package": "tq144:4k",
                        },
                    },
                },
                "programmer": {
                    "id": "openfpgaloader",
                    "is-custom": False,
                    "definition": {
                        "command": "openFPGALoader",
                        "args": "--force-terminal-mode --verify",
                    },
                },
            },
        }


def test_apio_api_get_build_report(apio_runner: ApioRunner):
    """Test "apio api get-project" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio examples fetch alhambra-ii/blinky"
        result = sb.invoke_apio_cmd(
            apio, ["examples", "fetch", "alhambra-ii/blinky"]
        )
        sb.assert_result_ok(result)

        # -- Execute "apio build"
        result = sb.invoke_apio_cmd(apio, ["build"])
        sb.assert_result_ok(result)

        # -- Execute "apio api get-build-report -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-build-report", "-t", "xyz"]
        )
        sb.assert_result_ok(result)

        # -- Sanity check the output
        assert '"env": "default"' in result.output
        assert '"ICESTORM_LC":' in result.output
        assert '"sys_clk":' in result.output
        assert '"fmax_mhz":' in result.output

        # -- Execute "apio api get-build-report -t xyz  -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-build-report", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and sanity check the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        print(data)

        assert data["timestamp"] == "xyz"
        assert data["build-report"]["env"] == "default"
        assert (
            data["build-report"]["resources"]["ICESTORM_LC"]["available"]
            == 7680
        )
        assert "fmax_mhz" in data["build-report"]["clocks"]["sys_clk"]


def test_apio_api_get_build_report_invalid_utilization(
    apio_runner: ApioRunner,
):
    """Test "apio api get-build-report" with invalid utilization values in
    hardware.pnr. Percentages that can't be computed or are out of range
    should be reported as null."""

    with apio_runner.in_sandbox() as sb:

        sb.write_default_apio_ini()
        sb.write_json_file(
            "_build/default/hardware.pnr",
            {
                "utilization": {
                    "ICESTORM_LC": {"available": 7680, "used": 768},
                    "ICESTORM_PLL": {"available": 0, "used": 2},
                    "SB_IO": {"available": 10, "used": 20},
                },
                "fmax": {},
            },
        )

        # -- Execute "apio api get-build-report -o <file>"
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-build-report", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Check the percentages.
        resources = json.loads(sb.read_file_text(path))["build-report"][
            "resources"
        ]
        assert resources["ICESTORM_LC"]["percentage"] == 10.0
        assert resources["ICESTORM_PLL"]["percentage"] is None
        assert resources["SB_IO"]["percentage"] is None


def test_apio_api_get_examples(apio_runner: ApioRunner):
    """Test "apio api get-examples" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio api get-examples -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(apio, ["api", "get-examples", "-t", "xyz"])
        sb.assert_result_ok(result)
        assert "xyz" in result.output
        assert '"alhambra-ii"' in result.output
        assert '"blinky"' in result.output

        # -- Execute "apio api get-examples -t xyz -s boards -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "get-examples", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert (
            data["examples"]["alhambra-ii"]["blinky"]["description"]
            == "Blinking led"
        )


def test_apio_api_scan_path(apio_runner: ApioRunner):
    """Test "apio api scan-path" """

    with apio_runner.in_sandbox() as sb:
        # -- Execute "apio api scan-path -t xyz"  (stdout)
        result = sb.invoke_apio_cmd(apio, ["api", "scan-path", "-t", "xyz"])
        sb.assert_result_ok(result)
        assert "xyz" in result.output
        assert '"conflicts"' in result.output
        assert '"duplicates"' in result.output

        # -- Execute "apio api scan-path -t xyz -o <path>"
        path = sb.proj_dir / "apio.json"
        result = sb.invoke_apio_cmd(
            apio, ["api", "scan-path", "-t", "xyz", "-o", str(path)]
        )
        sb.assert_result_ok(result)

        # -- Read and verify the file.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert len(data["apio-path-scan"]["path-dirs"]) > 0


@pytest.mark.parametrize(
    ("args", "expected_exit"),
    [
        ([], 0),
        (["--fail-on-findings"], 1),
        (["--fail-on-findings", "--allow-conflict", "tool"], 1),
        (["--fail-on-findings", "--allow-duplicate", "copy"], 1),
        (
            ["--fail-on-findings", "--allow-conflict", "tool",
             "--allow-duplicate", "copy"],
            0,
        ),
        (["--fail-on-findings", "--allow-duplicate", "tool"], 1),
    ],
)
def test_scan_path_findings(tmp_path, monkeypatch, args, expected_exit):
    """Only strict scans fail, and exceptions apply only to the named group."""
    first = tmp_path / "first"
    second = tmp_path / "second"
    for directory, data in ((first, b"one"), (second, b"two")):
        directory.mkdir()
        (directory / "tool").write_bytes(data)
        (directory / "copy").write_bytes(b"same")
    (first / "unique").write_bytes(b"unique")
    mutations = SimpleNamespace(add_to_path=[str(first), str(second)])
    monkeypatch.setattr(
        apio_api, "ApioContext",
        lambda **_kwargs: SimpleNamespace(
            get_env_mutations_for_subprocess=lambda **_opts: mutations
        ),
    )
    report = tmp_path / "report.json"
    result = CliRunner().invoke(apio_api._scan_path_cli, args + ["-o", str(report)])
    assert result.exit_code == expected_exit, result.output
    scan = json.loads(report.read_text(encoding="utf-8"))["apio-path-scan"]
    assert list(scan["conflicts"]) == ["tool"]
    assert list(scan["duplicates"]) == ["copy"]


def test_apio_api_scan_devices(apio_runner: ApioRunner):
    """Test "apio api scan-devices" """

    with apio_runner.in_sandbox() as sb:

        # -- Execute "apio api scan-devices -t xyz". We run it in a
        # -- subprocess such that it releases the libusb1 file it uses.
        # -- This also means that it's not included in the pytest test
        # -- coverage report.
        result = sb.invoke_apio_cmd(
            apio, ["api", "scan-devices", "-t", "xyz"], in_subprocess=True
        )
        sb.assert_result_ok(result)

        assert "xyz" in result.output
        assert "usb-devices" in result.output
        assert "serial-devices" in result.output

        # -- Execute "apio api get-boards -t xyz -s boards -o <dir>"  (file)
        path = sb.proj_dir / "apio.json"

        result = sb.invoke_apio_cmd(
            apio,
            ["api", "scan-devices", "-t", "xyz", "-o", str(path)],
            in_subprocess=True,
        )
        sb.assert_result_ok(result)

        # -- Read and verify the output file. Since we don't know what
        # -- devices the platform has, we just check for the section keys.
        text = sb.read_file_text(path)
        data = json.loads(text)
        assert data["timestamp"] == "xyz"
        assert "usb-devices" in data
        assert "serial-devices" in data


def test_apio_api_echo(apio_runner: ApioRunner):
    """Test "apio api echo" """

    with apio_runner.in_sandbox() as sb:
        result = sb.invoke_apio_cmd(
            apio,
            ["api", "echo", "-t", "Hello world", "-s", "OK"],
            in_subprocess=True,
        )
        sb.assert_result_ok(result)

        assert "Hello world" in result.output
