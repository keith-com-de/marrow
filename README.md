<p align="center">
  <img src="docs/marrow.svg" alt="ASCII art of a sliced bone with glowing red marrow" width="720">
</p>

<h1 align="center">Marrow</h1>

<p align="center">
  <b>A system monitor with memory.</b><br>
  Written in Blood.
</p>

> **Status: early.** Two commands work today: `marrow record` and `marrow doctor`. Everything else below is planned. There is no release yet, and recordings made now may become unreadable.

## Try it

You need Linux on x86-64, [Blood 0.0.27](https://github.com/anomalyco/blood/releases/tag/v0.0.27) and `clang`.

```sh
blood build
./marrow record     # stop with Ctrl-C
./marrow doctor     # what was recorded, and what Marrow cannot see here
```

The history is in `~/.local/state/marrow`. Delete that directory to remove it.

## The idea

Your computer was slow three hours ago. Every system monitor can tell you what it is doing now. Marrow is meant to tell you what it was doing then, and which program was responsible.

It will record system and process activity on your own machine, in a file that never grows past the size you set. You move back through that history with the arrow keys.

```
marrow                    live view, press ← to go back in time
marrow --at 14:30         the machine as it was at 14:30
marrow history            load spikes of the last day and who caused them
marrow inspect firefox    one program over time
marrow fetch              system summary with the bone
```

The commands are a proposal and may change before the first release.

## What we want to get right

- **The culprit survives.** Old data gets coarser, but a spike keeps the names of the programs that caused it.
- **Private by default.** Command-line arguments and environment variables are never recorded unless you ask for it. Nothing leaves your machine.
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
| [MVP](docs/MVP.md) | The first version and how we decide whether it works |
| [Roadmap](docs/ROADMAP.md) | Order of work |
| [Architecture](docs/ARCHITECTURE.md) | Modules, data model, data sources |
| [Storage](docs/STORAGE.md) | How history is kept small |
| [Blood](docs/BLOOD.md) | Feasibility, measurements, upgrade policy |
| [Design](docs/DESIGN.md) | Terminal and fetch mockups, colours |
| [Benchmarks](docs/BENCHMARKS.md) | What we measure and how |
| [Probes](probes/README.md) | The small experiments behind the first numbers |
| [Decisions](docs/DECISIONS.md) | What is decided, what is open |

## License

[Apache-2.0](LICENSE)
