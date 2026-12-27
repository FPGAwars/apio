# This file is part of the Apio project
# (C) 2016-present FPGAwars
# Project authors:
#   * Jesús Arroyo (Jesus89) (2016-2019)
#   * Juan Gonzalez (obijuan) (2019-2024)
#   * The Apio Team (2024-present)
# License: GPLv2

"""Implementation of 'apio format' command"""

import os
import subprocess
from pathlib import Path
from glob import glob
import click
from apio.common.apio_console import cout, cstyle, fatal_error
from apio.common.apio_styles import EMPH3, SUCCESS
from apio.common.common_util import (
    PROJECT_BUILD_PATH,
    project_file_included,
    sort_files,
    cmd_in_env,
)
from apio.apio_context import (
    ApioContext,
    PackagesPolicy,
    ProjectPolicy,
    RemoteConfigPolicy,
)
from apio.commands import options
from apio.utils import util, cmd_util

# -------------- apio format

# -- Text in the rich-text format of the python rich library.
APIO_FORMAT_HELP = """
The command 'apio format' formats the project's source files to ensure \
consistency and style without altering their semantics. The command accepts \
the names of specific source files to format or formats all project source \
files by default.

Examples:[code]
  apio format                    # Format all source files.
  apio format -v                 # Same but with verbose output.
  apio format main.v main_tb.v   # Format the two files.[/code]

[NOTE] The file arguments are relative to the project directory, even if \
the --project-dir option is used.

The format command utilizes the format tool from the Verible project, which \
can be configured by setting its flags in the apio.ini project file \
For example:


[code]format-verible-options =
    --column_limit=80
    --indentation_spaces=4
    --line_terminator LF[/code]

If needed, sections of source code can be protected from formatting using \
Verible formatter directives:

[code]// verilog_format: off
... untouched code ...
// verilog_format: on[/code]

Another useful option provides a workaround for the Verible formatter \
error 'Some token partitions failed to complete within the search limit':

[code]format-verible-options =
    --max_search_states=2000000[/code]

For a full list of Verible formatter flags, refer to the documentation page \
online or use the command 'apio raw -- verible-verilog-format --helpfull'.
"""

# -- File types that the format support. 'sv' indicates System Verilog
# -- and 'h' indicates an includes file.
_FILE_TYPES = [".v", ".sv", ".vh", ".svh"]


@click.command(
    name="format",
    cls=cmd_util.ApioCommand,
    short_help="Format verilog source files.",
    help=APIO_FORMAT_HELP,
)
@click.argument("files", nargs=-1, required=False)
@options.env_option_gen()
@options.project_dir_option
@options.verbose_option
def cli(
    *,
    # Arguments
    files: tuple[str],
    env: str | None,
    project_dir: Path | None,
    verbose: bool,
):
    """Implements the format command which formats given or all source
    files to format.
    """

    # pylint: disable=too-many-locals

    # -- Create an apio context with a project object.
    apio_ctx = ApioContext(
        project_policy=ProjectPolicy.PROJECT_REQUIRED,
        remote_config_policy=RemoteConfigPolicy.CACHED_OK,
        packages_policy=PackagesPolicy.ENSURE_PACKAGES,
        project_dir_arg=project_dir,
        env_arg=env,
    )

    # -- Get the optional formatter options from apio.ini
    cmd_options = apio_ctx.project.get_list_option(
        "format-verible-options", default=[]
    )

    # -- Add verbose option if needed.
    if verbose and "--verbose" not in cmd_options:
        cmd_options.append("--verbose")

    # -- Prepare the packages for use.
    tools_env = apio_ctx.get_env_for_subprocess(
        include_apio_packages=True,
        quiet=not verbose,
    )

    # -- Convert the tuple with file names into a list.
    _files: list[str] = list(files)

    # -- Change to the project's folder.
    os.chdir(apio_ctx.project_dir)

    # -- If user didn't specify files to format, all all source files to
    # -- the list.
    if not _files:
        rules = apio_ctx.project.get_list_option("project-files", [])
        for ext in _FILE_TYPES:
            _files.extend(glob("**/*" + ext, recursive=True))

        # -- Filter out files that are under the _build directory.
        _files = [
            f
            for f in _files
            if PROJECT_BUILD_PATH not in Path(f).parents
            and project_file_included(f, rules)
        ]

        # -- Error if no file to format.
        if not _files:
            fatal_error(f"No files of types {_FILE_TYPES}")

    # -- Sort files, case insensitive.
    _files = sort_files(_files)

    # -- Find length of longest file name. We use it to align the
    # -- status of each file.
    width = max((len(str(f)) for f in _files), default=0)

    # -- Iterate the files and format one at a time. We could format
    # -- all of them at once but this way we can make the output more
    # -- user friendly.
    for f in _files:
        # -- Convert to a Path object.
        path = Path(f)

        # -- Check the file extension.
        _, ext = os.path.splitext(path)
        if ext not in _FILE_TYPES:
            fatal_error(
                f"'{f}' has an unexpected extension.",
                info=f"Should be one of {_FILE_TYPES}",
            )

        # -- Check that the file exists and is a file.
        if not path.is_file():
            fatal_error(f"'{f}' is not a file.")

        # -- Construct the formatter command line.
        command = (
            ["verible-verilog-format", "--nofailsafe_success", "--inplace"]
            + cmd_options
            + [f]
        )
        if verbose:
            cout(str(command))

        # -- Remember bytes  before
        bytes_before = path.read_bytes()

        # -- Execute the formatter command line.

        result = subprocess.run(
            cmd_in_env(command, tools_env),
            shell=False,
            check=False,
            env=tools_env,
        )
        if result.returncode != 0:
            fatal_error(f"Formatting of '{f}' failed")

        # -- Report
        styled_fname = cstyle(f"{f:{width}}", style=EMPH3)
        if path.read_bytes() != bytes_before:
            cout(f"{styled_fname} formatted.")
        else:
            cout(f"{styled_fname} already formatted.")

    # -- All done ok.
    cout(f"Processed {util.plurality(_files, 'file')}.", style=SUCCESS)
