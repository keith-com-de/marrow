<p align="center">
  <img src="docs/marrow.svg" alt="ASCII art of a sliced bone with glowing red marrow" width="720">
</p>

<h1 align="center">Marrow</h1>

<p align="center">
  <b>A system monitor with memory.</b><br>
  Written in Blood.
</p>

Your computer was slow three hours ago. Every system monitor can tell you what it is doing now. Marrow tells you what it was doing then, and which program most likely caused it. Part of its answer for an invented day:

```
$ marrow history
Fri 01 Jan 11:16:53   9 min   cpu 99%, waiting for disks 20%
    rustc ×15                   +612% cpu   +8.7G memory   34M/s written

Fri 01 Jan 13:20:53   40 s   cpu 99%, waiting for disks 96%
    rg                          +490% cpu   +86M memory   212M/s read
```

The first line of each is the whole machine. Below it, 100% is one processor core, and + is more than in the ten minutes before.

It records every ten seconds on your own machine, in files that never grow past the size you set, and nothing leaves it. You move back through that history with the arrow keys.

> **This is 0.2.0-beta.1, a trial version.** The ordinary one is [0.1.1](https://github.com/keith-com-de/marrow/releases/tag/v0.1.1). Marrow was tested mostly on Linux, and on macOS and Windows hardly by people. Recordings made now may become unreadable before 1.0. [How far it is](#how-far-it-is)

## Try it

[Install it in one line](docs/INSTALL.md), also through a coding agent. To build Marrow yourself you need Linux on x86-64, macOS 15 on Apple silicon or Windows on x86-64, [Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28) and `clang`.

```sh
blood build
./marrow record     # in one terminal, stop with Ctrl-C
./marrow            # in another: live, press ← to go back in time
./marrow doctor     # what was recorded, and what Marrow cannot see here
```

To look around without waiting for something to go wrong, use an invented day. The pictures below show it.

```sh
python3 probes/demo.py /tmp/demo
./marrow --dir /tmp/demo --at 'yesterday 13:21:30'
```

To choose how much to keep and to record in the background, put `marrow` where it can stay, such as `~/.local/bin`, and run

```sh
marrow setup
```

It asks two questions and changes nothing before you say yes. `marrow setup --mode login --limit 256MB` shows the same as a preview, and `--yes` does it. `marrow setup --mode manual --yes` stops the background recorder and removes it.

The history is in `~/.local/state/marrow` and the settings are in `~/.config/marrow`, on Windows in `%LOCALAPPDATA%\marrow` and `%APPDATA%\marrow`. Stop the recorder and delete both directories to remove everything. The history is readable by you only. On Windows this holds for the usual place, a directory given with `--dir` has the rights of the one above it.

![The main view: a day as ribbons of heat, below it the hour around a load spike, the program behind it, and what ran at that moment](docs/images/core.png)

Press `o` for the overview of a day or a month, and Enter on a program to follow it through time.

![The overview: layers of heat over a day and a list of load spikes with their causes](docs/images/strata.png)

![One program over three hours: its memory grows until it is restarted](docs/images/program.png)

Marrow comes in two sizes. **Minimal** is the recorder and the terminal view above. **Full** adds a [window](desktop/README.md) with the history and the settings, [icons with numbers in the taskbar](tray/README.md), and a wider display for the panel of KDE. The installer asks which one you want.

![The window of Full: nine hours as graphs, looking back at a load spike, with invented data](docs/images/window.png)

![Its settings: recording in the background, the space for the history and the interval](docs/images/settings.png)

## Commands

```
marrow                    live view, press ← to go back in time
marrow --at 14:30         the same view at 14:30, or as text with --plain
marrow history            load spikes of the last day and who caused them
marrow inspect firefox    one program or service over time
marrow setup              how much to keep, and recording in the background
marrow fetch              system summary with the bone        (planned)
```

`--json` turns the answers of `--at`, `history` and `inspect` into JSON. The commands may change before 1.0.

## How far it is

Recording, looking back in the terminal, `history` and `inspect` work on Linux, and in tests on macOS and Windows. In [ten test runs](docs/BENCHMARKS.md#five-incidents), five loads we wrote ourselves and ran twice on one Linux server, `history` named the right culprit first every time. Real slowdowns are messier, and then it can be wrong. See [where we are](docs/ROADMAP.md#where-we-are) and [what 0.2.0-beta.1 can and cannot do](https://github.com/keith-com-de/marrow/releases/tag/v0.2.0-beta.1).

When the history reaches its limit, 256 MB unless you choose another, Marrow deletes the oldest part. Keeping old data in a coarser form, and with it the culprits of old spikes, is planned for 0.3.

## What we want to get right

- **The culprit survives.** Old data should get coarser, while a spike keeps the names of the programs that caused it. Planned for 0.3.
- **Private by default.** Command-line arguments and environment variables are never recorded. Nothing leaves your machine.
- **A hard size limit.** Every file Marrow writes counts.
- **Honest gaps.** If Marrow did not see something, it says so instead of showing zero.
- **Small.** One native binary. No server, no browser, no account.

[atop](https://github.com/Atoptool/atop) and [below](https://github.com/facebookincubator/below) already record and replay Linux systems, and they do it well. If you need this today, use one of them. [Our comparison](docs/RESEARCH.md) explains where we think there is room for something else.

## Why Blood

[Blood](https://github.com/anomalyco/blood) is a young compiled language, currently early pre-alpha. Marrow is also a public test of how far it carries real systems software. We publish the [measurements](docs/BLOOD.md) whether they look good or not.

## Documents

| | |
|---|---|
| [Vision](docs/VISION.md) | What Marrow is for, and what it is not |
| [Research](docs/RESEARCH.md) | Nine existing tools, read from source |
| [Installing](docs/INSTALL.md) | One line, or one sentence for a coding agent. |
| [MVP](docs/MVP.md) | The first version and how we decide whether it works |
| [Roadmap](docs/ROADMAP.md) | Where we are, order of work |
| [Architecture](docs/ARCHITECTURE.md) | Modules, data model, data sources |
| [Storage](docs/STORAGE.md) | How history is kept small |
| [Blood](docs/BLOOD.md) | Feasibility, measurements, upgrade policy |
| [Design](docs/DESIGN.md) | How it looks and why, fetch mockups |
| [Benchmarks](docs/BENCHMARKS.md) | What we measure and how |
| [Probes](probes/README.md) | The small experiments behind the first numbers |
| [Decisions](docs/DECISIONS.md) | What is decided, what is open |

## License

[Apache-2.0](LICENSE)
