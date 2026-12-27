# This file is part of the Apio project
# (C) 2016-present FPGAwars
# Project authors:
#   * Jesús Arroyo (Jesus89) (2016-2019)
#   * Juan Gonzalez (obijuan) (2019-2024)
#   * The Apio Team (2024-present)
# License: GPLv2

"""
Tests of the scons manager scons.py
"""

from google.protobuf import text_format
from tests.conftest import ApioRunner
from apio.common.proto.stubs.apio_scons_pb2 import (
    SconsParams,
    Verbosity,
    TargetParams,
    LintParams,
)
from apio.apio_context import (
    ApioContext,
    PackagesPolicy,
    ProjectPolicy,
    RemoteConfigPolicy,
)
from apio.managers.scons_manager import SConsManager

TEST_APIO_INI_DICT = {
    "[env:default]": {
        # -- Required.
        "board": "alhambra-ii",
        # -- Optional.
        "top-module": "my_module",
        "project-files": "exclude: old/*",
        "format-verible-options": "\n  --aaa bbb\n  --ccc ddd",
        "yosys-extra-options": "-dsp -xyz",
        "nextpnr-extra-options": "--freq 13",
        "gtkwave-extra-options": "--rcvar=do_initial_zoom_fit 1",
        "verilator-extra-options": "-Wno-fatal",
    }
}

# -- The non determinisitc values marked with TBD are patched by the test
# -- at runtime.
EXPECTED1 = """
timestamp: "TBD"
fpga_definition {
  arch: ice40
  vendor_part: "ICE40HX4K-TQ144"
  size: "8k"
  ice40_params {
    nextpnr_type: "hx8k"
    nextpnr_package: "tq144:4k"
  }
}
environment {
  platform_id: "TBD"
  terminal_mode: FORCE_TERMINAL
  theme_name: "light"
  yosys_path: "TBD"
  trellis_path: "TBD"
  scons_shell_id: ""
  xilinx_prjxray_db_path: "TBD"
  tools_env_mutations {
    pyinstaller_linux_fix: false
  }
}
apio_env_params {
  env_name: "default"
  board_id: "alhambra-ii"
  top_module: "my_module"
  yosys_extra_options: "-dsp -xyz"
  nextpnr_extra_options: "--freq 13"
  gtkwave_extra_options: '--rcvar=do_initial_zoom_fit 1'
  verilator_extra_options: "-Wno-fatal",
  project_files: "exclude: old/*"
}
"""

EXPECTED2 = """
timestamp: "TBD"
fpga_definition {
  arch: ice40
  vendor_part: "ICE40HX4K-TQ144"
  size: "8k"
  ice40_params {
    nextpnr_type: "hx8k"
    nextpnr_package: "tq144:4k"
  }
}
verbosity {
  all: true
  synth: true
  pnr: true
}
environment {
  platform_id: "TBD"
  terminal_mode: FORCE_TERMINAL
  theme_name: "light"
  yosys_path: "TBD"
  trellis_path: "TBD"
  scons_shell_id: ""
  tools_env_mutations {
    pyinstaller_linux_fix: false
  }
}
apio_env_params {
  env_name: "default"
  board_id: "alhambra-ii"
  top_module: "my_module"
  yosys_extra_options: "-dsp -xyz"
  nextpnr_extra_options: "--freq 13"
  gtkwave_extra_options: '--rcvar=do_initial_zoom_fit 1'
  verilator_extra_options: "-Wno-fatal"
  project_files: "exclude: old/*"
}
target {
  lint {
    top_module: "my_module"
  }
}
"""


def test_default_params(apio_runner: ApioRunner):
    """Tests the construct_scons_params() with default values."""

    with apio_runner.in_sandbox() as sb:

        # -- Setup a Scons object.
        sb.write_apio_ini(TEST_APIO_INI_DICT)
        apio_ctx = ApioContext(
            project_policy=ProjectPolicy.PROJECT_REQUIRED,
            remote_config_policy=RemoteConfigPolicy.CACHED_OK,
            packages_policy=PackagesPolicy.ENSURE_PACKAGES,
        )
        scons = SConsManager(apio_ctx)

        # -- Get the actual value.
        scons_params = scons.construct_scons_params()

        # -- Construct the expected value. We fill in non deterministic values.
        expected = text_format.Parse(EXPECTED1, SconsParams())
        expected.timestamp = scons_params.timestamp
        expected.environment.platform_id = apio_ctx.platform.id
        # expected.environment.is_windows = apio_ctx.is_windows
        expected.environment.yosys_path = str(
            sb.packages_dir / "oss-cad-suite/share/yosys"
        )
        expected.environment.trellis_path = str(
            sb.packages_dir / "oss-cad-suite/share/trellis"
        )
        expected.environment.scons_shell_id = apio_ctx.scons_shell_id()

        expected.environment.xilinx_prjxray_db_path = str(
            sb.packages_dir / "openxc7/share/nextpnr/external/prjxray-db"
        )
        expected.environment.tools_env_mutations.CopyFrom(
            apio_ctx.get_env_mutations_for_subprocess(
                include_apio_packages=True
            )
        )

        # -- Compare actual to expected values.
        assert str(scons_params) == str(expected)


def test_explicit_params(apio_runner: ApioRunner):
    """Tests the construct_scons_params() method with values override.."""

    with apio_runner.in_sandbox() as sb:

        # -- Setup a Scons object.
        sb.write_apio_ini(TEST_APIO_INI_DICT)
        apio_ctx = ApioContext(
            project_policy=ProjectPolicy.PROJECT_REQUIRED,
            remote_config_policy=RemoteConfigPolicy.CACHED_OK,
            packages_policy=PackagesPolicy.ENSURE_PACKAGES,
        )
        scons = SConsManager(apio_ctx)

        # -- Get the actual value.
        target_params = TargetParams(
            lint=LintParams(
                top_module="my_module",
            )
        )
        verbosity = Verbosity(all=True, synth=True, pnr=True)
        scons_params = scons.construct_scons_params(
            verbosity=verbosity, target_params=target_params
        )

        # -- Construct the expected value. We fill in non deterministic values.
        expected = text_format.Parse(EXPECTED2, SconsParams())
        expected.timestamp = scons_params.timestamp
        expected.environment.platform_id = apio_ctx.platform.id
        # expected.environment.is_windows = apio_ctx.is_windows
        expected.environment.yosys_path = str(
            sb.packages_dir / "oss-cad-suite/share/yosys"
        )
        expected.environment.trellis_path = str(
            sb.packages_dir / "oss-cad-suite/share/trellis"
        )
        expected.environment.scons_shell_id = apio_ctx.scons_shell_id()

        expected.environment.xilinx_prjxray_db_path = str(
            sb.packages_dir / "openxc7/share/nextpnr/external/prjxray-db"
        )

        expected.environment.tools_env_mutations.CopyFrom(
            apio_ctx.get_env_mutations_for_subprocess(
                include_apio_packages=True
            )
        )

        # -- Compare actual to expected values.
        assert str(scons_params) == str(expected)
