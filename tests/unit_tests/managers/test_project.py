# This file is part of the Apio project
# (C) 2016-present FPGAwars
# Project authors:
#   * Jesús Arroyo (Jesus89) (2016-2019)
#   * Juan Gonzalez (obijuan) (2019-2024)
#   * The Apio Team (2024-present)
# License: GPLv2

"""
Tests of project.py
"""

import pytest
from tests.conftest import ApioRunner
from apio.managers.project import Project, ENV_OPTIONS_SPEC
from apio.apio_context import (
    ApioContext,
    PackagesPolicy,
    ProjectPolicy,
    RemoteConfigPolicy,
)

# TODO: Add more tests.


def load_apio_ini(
    apio_ini: dict[str, dict[str, str]],
    env_arg: str | None,
    apio_runner: ApioRunner,
) -> tuple[Project, str]:
    """A helper function load apio.ini.  Returns (project, log-text)"""

    with apio_runner.in_sandbox() as sb:
        # -- Create the apio.ini file
        sb.write_apio_ini(apio_ini)

        # -- Try to create the context with the project info while
        # -- capturing log.
        with apio_runner.with_logger() as log:
            apio_ctx = ApioContext(
                project_policy=ProjectPolicy.PROJECT_REQUIRED,
                remote_config_policy=RemoteConfigPolicy.CACHED_OK,
                packages_policy=PackagesPolicy.ENSURE_PACKAGES,
                env_arg=env_arg,
            )

        # -- Return the values.
        return (apio_ctx.project, log.out)


def test_env_options_specs():
    """Tests the option spec keys match options specs names"""

    for name, env_options_spec in ENV_OPTIONS_SPEC.items():
        assert name == env_options_spec.name


def test_all_options_env(apio_runner: ApioRunner):
    """Tests an apio.ini with all options"""

    apio_ini = {
        "[env:default]": {
            "board": "alhambra-ii",  # required.
            "default-testbench": "main_tb.v",
            "defines": "\n  aaa=111\n  bbb=222",
            "format-verible-options": "\n  --aaa bbb\n  --ccc ddd",
            "programmer-cmd": "iceprog ${VID}:${PID}",
            "top-module": "my_module",
            "yosys-extra-options": "-dsp -xyz",
            "nextpnr-extra-options": "--freq 13",
            "gtkwave-extra-options": "--rcvar=do_initial_zoom_fit 1",
            "verilator-extra-options": "-Wno-fatal",
            "project-files": "\n  exclude: lib/*\n  include: lib/main.v",
            "constraint-file": "pinout.lpf",
        }
    }

    # -- Make sure we covered all the options.
    assert len(apio_ini["[env:default]"]) == len(ENV_OPTIONS_SPEC)

    project, _ = load_apio_ini(
        apio_ini=apio_ini,
        env_arg=None,
        apio_runner=apio_runner,
    )

    assert project.env_name == "default"
    assert project.env_options == {
        "board": "alhambra-ii",
        "default-testbench": "main_tb.v",
        "defines": ["aaa=111", "bbb=222"],
        "format-verible-options": ["--aaa bbb", "--ccc ddd"],
        "programmer-cmd": "iceprog ${VID}:${PID}",
        "top-module": "my_module",
        "yosys-extra-options": ["-dsp -xyz"],
        "nextpnr-extra-options": ["--freq 13"],
        "gtkwave-extra-options": ["--rcvar=do_initial_zoom_fit 1"],
        "verilator-extra-options": ["-Wno-fatal"],
        "project-files": ["exclude: lib/*", "include: lib/main.v"],
        "constraint-file": "pinout.lpf",
    }

    # -- Try a few as dict lookup on the project object.
    assert project.get_str_option("board") == "alhambra-ii"
    assert project.get_str_option("top-module") == "my_module"
    assert project.get_str_option("constraint-file") == "pinout.lpf"


def test_required_options_only_env(apio_runner: ApioRunner):
    """Tests a minimal apio.ini with required only options."""

    project, _ = load_apio_ini(
        apio_ini={
            "[env:default]": {
                "board": "alhambra-ii",
                "top-module": "main",
            }
        },
        env_arg=None,
        apio_runner=apio_runner,
    )

    assert project.env_name == "default"
    assert project.env_options == {
        "board": "alhambra-ii",
        "top-module": "main",
    }


def test_list_options(apio_runner: ApioRunner):
    """Tests list options."""

    project, _ = load_apio_ini(
        apio_ini={
            "[env:default]": {
                "board": "alhambra-ii",
                "top-module": "my_top_module",
                "yosys-extra-options": "  k1=v1  k2=v2 \n\n k3=v3 \n\n",
                "nextpnr-extra-options": "  k5=v5  k6=v6 \n\n k7=v7 \n\n",
            }
        },
        env_arg=None,
        apio_runner=apio_runner,
    )

    assert project.get_list_option("yosys-extra-options") == [
        "k1=v1  k2=v2",
        "k3=v3",
    ]

    assert project.get_list_option("nextpnr-extra-options") == [
        "k5=v5  k6=v6",
        "k7=v7",
    ]


def test_macro_expansion(apio_runner: ApioRunner):
    """Tests the expansion of macros within values."""

    project, _ = load_apio_ini(
        apio_ini={
            "[env:default]": {
                "board": "alhambra-ii",
                "top-module": "my_top_module",
                "constraint-file": " ${SEMICOLON} value ",
                "yosys-extra-options": "  k1=${ENV_BUILD}/v1  k2=v2; \n ; "
                "Comment \n k3=v3${HASH} ${ENV_NAME}\n\n",
            }
        },
        env_arg=None,
        apio_runner=apio_runner,
    )

    assert project.get_str_option("constraint-file") == "; value"

    assert project.get_list_option("yosys-extra-options") == [
        "k1=_build/default/v1  k2=v2;",
        "k3=v3# default",
    ]


def test_legacy_env_section_rejected(apio_runner: ApioRunner):
    """A bare [env] section is rejected with a rename hint."""

    error_tester(
        env_arg=None,
        apio_ini={
            "[env]": {
                "board": "alhambra-ii",
                "top-module": "main",
            }
        },
        expected_error="Rename it to [env:default]",
        apio_runner=apio_runner,
    )


def test_first_env_is_default(apio_runner: ApioRunner):
    """Tests that with no --env and no default-env, the first env in
    apio.ini is selected"""

    project, _ = load_apio_ini(
        apio_ini={
            "[common]": {
                "default-testbench": "main_tb.v",
            },
            "[env:env1]": {
                "board": "alhambra-ii",
                "top-module": "module1",
            },
            "[env:env2]": {
                "board": "ice40-hx8k",
                "top-module": "module2",
            },
        },
        env_arg=None,
        apio_runner=apio_runner,
    )

    assert project.env_name == "env1"
    assert project.env_options == {
        "default-testbench": "main_tb.v",
        "board": "alhambra-ii",
        "top-module": "module1",
    }


def test_env_selection_from_apio_ini(apio_runner: ApioRunner):
    """Tests that with no --env, and with default env defined in apio.ini
    using default-env option."""

    project, _ = load_apio_ini(
        apio_ini={
            "[apio]": {
                "default-env": "env2",
            },
            "[common]": {
                "default-testbench": "main_tb.v",
            },
            "[env:env1]": {
                "board": "alhambra-ii",
                "top-module": "module1",
            },
            "[env:env2]": {
                "board": "ice40-hx8k",
                "top-module": "module2",
            },
        },
        env_arg=None,
        apio_runner=apio_runner,
    )

    assert project.env_name == "env2"
    assert project.env_options == {
        "default-testbench": "main_tb.v",
        "board": "ice40-hx8k",
        "top-module": "module2",
    }


def test_env_selection_from_env_arg(apio_runner: ApioRunner):
    """Tests that with --env overriding default-env in apio.ini."""

    project, _ = load_apio_ini(
        apio_ini={
            "[apio]": {
                "default-env": "env1",
            },
            "[common]": {
                "default-testbench": "main_tb.v",
            },
            "[env:env1]": {
                "board": "alhambra-ii",
                "top-module": "module1",
            },
            "[env:env2]": {
                "board": "ice40-hx8k",
                "top-module": "module2",
            },
        },
        env_arg="env2",  # --env env2
        apio_runner=apio_runner,
    )

    assert project.env_name == "env2"
    assert project.env_options == {
        "default-testbench": "main_tb.v",
        "board": "ice40-hx8k",
        "top-module": "module2",
    }


def error_tester(
    env_arg: str | None,
    apio_ini: dict[str, dict[str, str]],
    expected_error: str,
    apio_runner: ApioRunner,
):
    """A helper function to tests apio.ini content that is expected to
    exit with an error."""

    with apio_runner.in_sandbox() as sb:
        # -- Create the apio.ini file
        sb.write_apio_ini(apio_ini)

        # -- Try to create the context with the project info.
        with apio_runner.with_logger() as log:
            with pytest.raises(SystemExit) as e:
                ApioContext(
                    project_policy=ProjectPolicy.PROJECT_REQUIRED,
                    remote_config_policy=RemoteConfigPolicy.CACHED_OK,
                    packages_policy=PackagesPolicy.ENSURE_PACKAGES,
                    env_arg=env_arg,
                )

        # -- Check the errors.
        assert e.value.code == 1
        assert expected_error in log.out


def test_validation_errors(apio_runner: ApioRunner):
    """Tests the validation of apio.ini errors."""

    # -- No [env:name] section.
    error_tester(
        env_arg=None,
        apio_ini={
            "[common]": {
                "board": "alhambra-ii",
                "top-module": "main",
            }
        },
        expected_error=(
            "Error: Project file 'apio.ini' should have at "
            "least one [env:name] section."
        ),
        apio_runner=apio_runner,
    )

    # -- Unknown board id.
    error_tester(
        env_arg=None,
        apio_ini={
            "[env:default]": {
                "board": "no-such-board",
            }
        },
        expected_error="Error: Unknown board id 'no-such-board' in apio.ini",
        apio_runner=apio_runner,
    )

    # -- Env name has an invalid char (Uppercase).
    error_tester(
        env_arg=None,
        apio_ini={
            "[env:Default]": {
                "board": "alhambra-ii",
                "top-module": "main",
            }
        },
        expected_error="Error: Invalid env name 'Default'",
        apio_runner=apio_runner,
    )

    # -- Env name has an extra space.
    error_tester(
        env_arg=None,
        apio_ini={
            "[env: default]": {
                "board": "alhambra-ii",
                "top-module": "main",
            }
        },
        expected_error="Error: Invalid env name ' default'",
        apio_runner=apio_runner,
    )

    # -- default-env points to a non existing env.
    error_tester(
        env_arg=None,
        apio_ini={
            "[apio]": {
                "default-env": "no-such-env",
            },
            "[env:default]": {
                "board": "alhambra-ii",
                "top-module": "main",
            },
        },
        expected_error="Error: Env 'no-such-env' not found in apio.ini",
        apio_runner=apio_runner,
    )

    # -- Missing required option.
    error_tester(
        env_arg=None,
        apio_ini={
            "[env:default]": {"top-module": "main"},
        },
        expected_error="Error: Missing required option 'board' for "
        "env 'default'.",
        apio_runner=apio_runner,
    )

    # -- env_arg has a non existing env name.
    error_tester(
        env_arg="no-such-env",
        apio_ini={
            "[env:default]": {
                "board": "alhambra-ii",
                "top-module": "main",
            },
        },
        expected_error="Error: Env 'no-such-env' not found in apio.ini",
        apio_runner=apio_runner,
    )

    # -- env_arg has an env name with an invalid char (upper case).
    error_tester(
        env_arg="Default",
        apio_ini={
            "[env:default]": {
                "board": "alhambra-ii",
                "top-module": "main",
            },
        },
        expected_error="Error: Invalid --env value 'Default'",
        apio_runner=apio_runner,
    )
