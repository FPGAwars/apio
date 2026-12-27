# The apio.ini project file

Every Apio project is required to have in its root directory a text
file named `apio.ini` that contains the project configuration. At
minimum, the file looks like the example below with a single `env`
section and the require configuration options.

```
[env:default]
board = alhambra-ii
top-module = Main
```

Below is a more complex `apio.ini` file that contains two `[env:name]` sections named `env1` and `env2`, a `[common]` section with settings that are shared by all envs, and an `[apio]` section the selects the `env2` as the default env.

```
; Optional [apio] section.
[apio]
default-env = env2

; Optional [common] section.
[common]
board = alhambra-ii
top-module = Main

; Required first env section.
[env:env1]
default-testbench = main_tb.v

; Optional additional env section(s).
[env:env2]
default-testbench = io_module_tb.v
```

At runtime, apio select the env to use based using the following rules in decreasing priorities:

1. The value of the flag `--env`, if specified.
2. The value of the `default-env` option in the `[apio]` section, if exists.
3. The first env that is listed in `apio.ini`.

When apio determines the env to use, it collects its options
from the `[common]` and the [env:name] section, with options in the `[env:name]` section
having higher priority, and executes the command with the resolved set options.

## Project macros

When processing env values in apio.ini, apio replaces the following macros with their
respective values.

| MACRO_NAME     | VALUE                                                            |
| :------------- | :--------------------------------------------------------------- |
| `${SEMICOLON}` | The character `;`                                                |
| `${HASH}`      | The character `#`                                                |
| `${ENV_NAME}`  | The env name, e.g. `my-env`.                                     |
| `${ENV_BUILD}` | The posix path of the env build directory, e.g. `_build/my-env`. |

> Hint: The `${SEMICOLON}` and `${HASH}` macros are provided to avoid interpretation as comment markers.

---

## The \[apio] section

The `[apio]` section is optional and currently supports the following options

### default-env

This is an optional option that species the name of the default env. Without this option, the default option is the first one that is listed in `apio.ini`.

```
[apio]
default-env = env2
```

---

## The \[common\] section

The `[common]` section is optional and supports any option that is also supported by the `[env:name]` sections. Any option defined in the `[common]` section will be shared by all `[env:name]` sections that do not explicitly define that option.

---

## The \[env:name] sections

The `[env:name]` section defines a name build environment and every Apio project should include at least one
`[env:name]` section. For projects with a single env, it's common to call it `[env:default]`. Following is
the list of options that can appear in an `[env:name]` section and/or in the `[common]` section.

### board (required)

The required `board` option specifies the ID of the board that is used in with this env.
The board ID must be one of the board IDs that are listed by the command `apio boards` (e.g. `alhambra-ii`).

```
[env:default]
board = alhambra-ii
```

Apio uses the board ID to determine information such as the FPGA part
number and the programmer command to use to upload the design to the
board.

If your project contains a `boards.jsonc` file with custom board definition, the
board ID must be from that file.

### constraint-file

The optional `constraint-file` option allows to specify the constraint file
(aka pinout file) and to use different constraint file for different envs. Its
value is a relative path to a constraint file under the project's root.
The constraint file extension must be the one expected by the
FPGA architecture, for example `.lpf` for ICE40 architecture.

If `constraint-file` is not specified and the project directory tree
contains exactly one file with the expected extension, that files is used
automatically as the constraint file, otherwise Apio exists with an error
message.

```
; ICE40 board.
[env:env1]
board = alhambra-ii
constraint-file = alhambra-ii.lpf

; Gowin board.
[env:env2]
board = sipeed-tang-nano-9k
constraint-file = board1/tang-nano-9k.cst
```

### default-testbench

The optional `default-testbench` string option is useful with Apio projects that contain more than one testbench and it allows to specify the testbench that `apio sim` should simulate by default if a no testbench is specified. The value of the option is the relative path
to the testbench file from the project root dir.

```
[env:default]
default-testbench = tests/main_tb.v
```

### project-files

Use `project-files` to select source files, testbenches and automatically
discovered constraint files for each environment. Paths start at the project
root. Use forward slashes and case-sensitive patterns. A `*` also matches
directory separators.

Files start included. Apio applies rules in order, so the last match wins.
For example, to build only one board implementation alongside shared sources:

```
[env:board1]
board = alhambra-ii
project-files =
    exclude: lib/boards/*
    include: lib/boards/board1/*
```

Rules also apply when formatting all sources. Explicit file arguments and
`constraint-file` take precedence. The build directory stays excluded and
Apio always reads the project's `apio.ini`.

### defines

The optional `defines` string list option allows to specify Verilog macros that are passed
to verilog parsers such as Yosys and Iverilog.

Each macro is specified in a separate lines and the marcors are passed to the
Verilog parsers as `-D` command lines options. For example the marocs below
are passed as `-DDEBUG_MODE -D45`.

```
[env:default]
defines =
    DEBUG_MODE
    SPEED=45
```

In the following example, the `defines` option is use to select the blinking rate in a project with two envs.

```
; Env for build with fast blink.
[env:fast]
defines =
    CLK_DIV=3_000_000

; Env for build with slow blink.
[env:slow]
defines =
    CLK_DIV=12_000_000
```

### format-verible-options

The optional `format-verible-options` string list option allows to control the operation
of the `apio format` command by specifying additional options to the
underlying Verible formatter.

```
[env:default]
format-verible-options =
    --column_limit=80
    --indentation_spaces=4
    --line_terminator LF
```

For the list of the Verible formatter options, run the command `apio 
raw -- verible-verilog-format --helpfull`

### gtkwave-extra-options

The optional `gtkwave-extra-options` string list option allows adding options to the
gtkwave command that that is invoked by the `apio sim`.
For example, the option below disables the var `do_initial_zoom_fit` to prevent
gtkwave from forcing a fully-out zoom upon start.

```
[env:default]
gtkwave-extra-options =
    --rcvar=do_initial_zoom_fit 0
```

### nextpnr-extra-options

The optional `nextpnr-extra-options` string list option allows adding options to the
place-and-route nextpnr command that used by the `apio build` command.
In the example below, it adds the option `--freq 50` to indicates the target
clock speed. If multiple options are specified, each should be on its own line.
This is an advanced option that is typically not needed.

```
[env:default]
nextpnr-extra-options =
    --freq 50
```

> Some architectures use variants of nextpnr such as
> `nextpnr-ecp5` or `nextpnr-himbaechel`. This option applies to them as well.

### programmer-cmd

he optional `programmer-cmd` string option allows to override the programmer command
used by the `apio upload` command. It is intended for special cases and should be
avoided if possible.

```
[env:default]
programmer-cmd = iceprog -d i:0x${VID}:0x${PID} ${BIN_FILE}
```

The list of supported placeholders is available in the Apio
standard boards definitions files [programmers.jsonc](https://github.com/FPGAwars/apio-definitions/blob/main/definitions/programmers.jsonc).

> The placeholder `${BIN_FILE}` is not appended automatically to the
> programmer-cmd option and need to be added explicitly if needed.

### top-module (required)

The optional `top-module` string option specifies the name of the top module of the
design.

```
[env:default]
top-module = Blinky
```

### verilator-extra-options

The optional `verilator-extra-options` string list option allows adding options to the
verilator command that that is invoked by the `apio lint`. For a list of
verilator's command line options type `apio raw -- verilator --help`.

Example:

```
[env:default]
verilator-extra-options =
    -Wpedantic
    -Wno-fatal
```

### yosys-extra-options

The optional `yosys-extra-options` string list option allows adding options to the
Yosys synth command used by the `apio build` command. In the example below, it adds the option `-dsp`,
which enables on some FPGAs the use of `DSP` cells to implement
multiply operations. This is an advanced option that is
typically not needed.

```
[env:default]
yosys-extra-options =
    -dsp
    -verbose
```

In the example below, the command `write_verilog` is added to the Yosys
build command to generate all file `_build/default/yosys-synth.v` with
a flattened representation of the synthesized design. This is helpful when
diagnosing Yosys related synthesis issues.

```
[env:my-env]
board = alhambra-ii
top-module = leds
yosys-extra-options =
  ${SEMICOLON} write_verilog ${ENV_BUILD}/yosys-synth.v
```
