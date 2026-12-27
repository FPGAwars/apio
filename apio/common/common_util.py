# This file is part of the Apio project
# (C) 2016-present FPGAwars
# Project authors:
#   * Jesús Arroyo (Jesus89) (2016-2019)
#   * Juan Gonzalez (obijuan) (2019-2024)
#   * The Apio Team (2024-present)
# License: GPLv2

"""Utilities that are available for both the apio (parent) process and the
scons (child) process."""

import os
import sys
import shutil
from collections.abc import MutableMapping, Sequence
from fnmatch import fnmatchcase
from pathlib import Path
from glob import glob
from typing import Any
import debugpy
from apio.common.apio_console import cout, fatal_error, cwarning
from apio.common.apio_styles import EMPH3
from apio.common.debug_util import is_debug

# -- A list with the file extensions of the source files.
SRC_SUFFIXES = [".v", ".sv"]

# -- The root dir of all the env build directory. Relative to the
# -- project dir. 'ALL' to distinguish from individual env build dirs.
PROJECT_BUILD_PATH = Path("_build")


def env_build_path(env_name: str) -> Path:
    """Given an env name, return a relative path from the project dir to the
    env build dir."""
    return PROJECT_BUILD_PATH / env_name


def maybe_wait_for_remote_debugger(env_var_name: str):
    """A rendezvous point for a remote debugger. If the environment variable
    of given name is set, the function will block until a remote
    debugger (e.g. from Visual Studio Code) is attached.
    """
    if os.getenv(env_var_name) is not None:
        # NOTE: This function may be called before apio_console.py is
        # initialized, so we use print() instead of cout().
        print(f"Env var '{env_var_name}' was detected.")
        print(
            "Setting PYDEVD_DISABLE_FILE_VALIDATION=1 to disable frozen "
            "modules warning."
        )
        os.environ["PYDEVD_DISABLE_FILE_VALIDATION"] = "1"
        port = 5678
        print(f"Apio SCons for remote debugger on port localhost:{port}.")
        debugpy.listen(port)
        print(
            "Attach Visual Studio Code python remote python debugger "
            f"to port {port}."
        )
        # -- Make sure the messages to the user are flushed.
        sys.stdout.flush()
        sys.stderr.flush()

        # -- Block until the debugger connects.
        debugpy.wait_for_client()
        # -- Here the remote debugger is attached and the program continues.
        print("Remote debugger is attached, program continues...")


def file_sort_key_func(f: str | Path) -> Any:
    """Given a file name or path, return a key to sort a file list.
    The order is lexicography and case sensitive."""
    path = Path(f)
    # -- List of directory names in lower case.
    parents: list[str] = [s.lower() for s in path.parent.parts]
    # -- File name in lower case.
    name: str = path.name.lower()
    # -- Sort by directory and then by file name.
    return [parents, name]


def is_source_file(file_name: str) -> bool:
    """Given a file name, determine by its extension if it's a verilog
    source file (testbenches included)."""
    _, ext = os.path.splitext(file_name)
    return ext in SRC_SUFFIXES


def has_testbench_name(file_name: str) -> bool:
    """Given a file name, return true if it's base name indicates a
    testbench. For example abc_tb.v or _build/abc_tb.out. The file extension
    is ignored.
    """
    name, _ = os.path.splitext(file_name)
    return name.lower().endswith("_tb")


def sort_files(files: list[str]) -> list[str]:
    """Sort a list of files by directory and then by file name.
    A new sorted list is returned.
    """
    # -- Sort the files by directory and then by file name.
    return sorted(files, key=file_sort_key_func)


def project_file_included(file: str, rules: Sequence[str]) -> bool:
    """Apply project-files rules to a project-relative path in order."""
    path = Path(file).as_posix()
    included = True
    for rule in rules:
        action, _, pattern = rule.partition(":")
        if fnmatchcase(path, pattern.strip()):
            included = action == "include"
    return included


def get_project_source_files(
    rules: Sequence[str] = (),
) -> tuple[list[str], list[str]]:
    """Get the list of source files in the directory tree under the current
    directory, splitted into synth and testbench lists.
    If source file has the suffix _tb it's is classified st a testbench,
    otherwise as a synthesis file.
    """
    # -- Get a list of all source files in the project dir.
    # -- Ideally we should use the scons env.Glob() method but it doesn't
    # -- work with the recursive=True option. So we use the glob() function
    # -- instead.
    files: list[str] = []
    for ext in SRC_SUFFIXES:
        files.extend(glob(f"**/*{ext}", recursive=True))

    # -- Sort the files by directory and then by file name.
    files = sort_files(files)

    # -- Split file names to synth files and testbench file lists
    synth_srcs = []
    test_srcs = []
    for file in files:
        if PROJECT_BUILD_PATH in Path(file).parents:
            # -- Ignore source files from the _build directory.
            continue
        if not project_file_included(file, rules):
            continue
        if has_testbench_name(file):
            # -- Handle a testbench file.
            test_srcs.append(file)
        else:
            # -- Handle a synthesis file.
            synth_srcs.append(file)

    return (synth_srcs, test_srcs)


def dump_env(msg: str, env: MutableMapping[str, str]) -> None:
    """Dump a given env dict."""
    cout()
    cout(msg, style=EMPH3)
    for key in sorted(env, key=str.casefold):
        cout(f"* {key}={env[key]}")
    cout("----\n", style=EMPH3)


def cmd_in_env(
    cmd: list[str], env: MutableMapping[str, str], *, strict: bool = True
) -> list[str]:
    """Given a subprocess command in a form of list parts, and an env for
    that subprocess, change the first part of the command for the full
     path of that program using the env PATH. This is useful for windows
     where the command is searched with the parent env and not with the
     subprocess env."""
    assert isinstance(cmd, list)
    assert len(cmd) > 0

    # -- Search the command in the env path.
    cmd_abs_path = shutil.which(cmd[0], path=env.get("PATH"))

    # -- Make a fresh copy of the list
    result = cmd.copy()

    if cmd_abs_path is None:
        # -- handle the case where the command was not found in PATH.
        msg = f"Command {cmd[0]} not found in env."
        if strict:
            fatal_error(msg)
        else:
            cwarning(msg)

    else:
        # -- Command found, replace the command with the full path
        result[0] = cmd_abs_path

    # -- Dump for debugging
    if is_debug(1):
        cout("cmd_in_env():", style=EMPH3)
        cout(f"  Before: {str(cmd)}")
        cout(f"  After: {str(result)}")

    # -- All done.
    return result
