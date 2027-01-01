# Vision

**A system monitor with memory.**

## The problem

A slow computer is usually noticed after the fact. By the time you open a monitor, the process has finished, the memory is free and the fan is quiet. Live monitors keep their graphs in memory, and only while they are open.

Tools that do keep history exist, but they grew up on servers. Their services run as root, atop and below store command-line arguments, and none of them tells you after a month which program caused a spike. [RESEARCH.md](RESEARCH.md) has the details.

## What Marrow is

One program for one machine that answers three questions:

1. **What is happening?** A live terminal view.
2. **What happened?** The same view, moved back in time.
3. **Who did it?** The programs, services and containers behind a spike, even weeks later.

Live and history are the same screen. The only difference is where the time cursor stands.

## Two sizes

**Minimal** is the recorder in the background and the terminal view. **Full** adds a window and a monitor in the taskbar. The person who installs it chooses. Whatever Full adds stays out of Minimal: no graphics libraries, no extra background programs. [ROADMAP.md](ROADMAP.md#two-ways-to-install-it) says what exists.

## Who it is for

First, developers and Linux enthusiasts on their own workstation. They have one machine, no monitoring stack, and a concrete annoyance.

Next, people running a home server with containers. They need the same answers plus "which container".

System administrators with fleets are not the target. They are well served by Netdata, Prometheus or Performance Co-Pilot.

## Principles

- **Useful without the recorder.** Live view and fetch work with no service installed.
- **Useful without root.** Whatever needs more rights is optional, and the interface says what is missing.
- **Local.** No network access, no telemetry, no account.
- **Bounded.** Disk, memory and CPU have limits that are tested.
- **Truthful.** Gaps, estimates and unexplained load are shown as such.
- **Private.** What is not recorded cannot leak.

## What Marrow is not

- A monitoring platform with alerts, agents and dashboards for many hosts.
- A profiler. It tells you which program, not which function.
- An audit log. Short-lived processes can be missed, and that is documented.
- An AI product. Every answer comes from recorded numbers and plain rules.

## How we know it works

A person who has never used Marrow finds the cause of a spike from three hours ago in under a minute, without reading the manual. [MVP.md](MVP.md) turns this into a test.

If people only ever use the live view, the idea has failed, however good that view looks.
