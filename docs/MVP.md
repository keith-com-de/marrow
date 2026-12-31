# MVP

**The first version answers one question: why was my computer slow three hours ago?**

It is a recorder and a few commands with plain text output. The terminal view was built early (D16 in [DECISIONS.md](DECISIONS.md)), but the first version is judged without it. That is deliberate. If recorded data cannot answer the question in text, a beautiful interface will not save it.

How far each test is: [ROADMAP.md](ROADMAP.md#where-we-are).

## In

- `marrow record`: system, processes, control groups and pressure every 10 seconds, as a normal user
- `marrow history [--last 24h]`: load spikes with time, length and the top programs
- `marrow --at 14:30`: the system at that moment, processes sorted by CPU, memory or disk
- `marrow inspect NAME`: one program or service over time
- `marrow doctor`: what is recorded, what cannot be seen, and why
- JSON output for all of them
- A hard size limit that deletes the oldest data
- `marrow setup`: size limit, and recording in the background, started by the system
- Linux on x86-64

## Out, for now

Fetch, downsampling, range comparison, GPU, temperatures, container names, themes, arm64 on Linux, desktop version.

macOS and Windows record and answer too (D20 in [DECISIONS.md](DECISIONS.md)). The tests below are for Linux, the others get their own round.

Without downsampling, 256 MB hold however many days they hold. Measuring that number is one of the goals.

## How a spike is found

Plain rules, no learning:

- CPU above 80 % of all cores for at least 30 seconds
- or memory or I/O pressure above 10 % for at least 30 seconds, meaning the kernel's `some` value: at least one task was waiting. We calculate it from the running total, not from the kernel's own averages
- neighbouring spikes less than a minute apart are one spike
- a spike is about the processor, memory or a disk, whichever is furthest above its limit. One that was above it for less than half as long as another does not count
- the culprits are the programs and groups with the largest increase over the ten minutes before

In this version spikes are found when you ask, from raw data. The numbers are first guesses. They get tuned with recorded data, and the output always shows which rule matched.

## It works when

| | Test | Goal |
|---|---|---|
| 1 | Five scripted incidents at known times, see below | every one is found, the right culprit is first for at least four, and the shell loops are shown as unexplained load or as their group, never blamed on another program |
| 2 | Recorder over 24 hours on a desktop and a server | under 0.1 % of one core and under 10 MB of memory for the process |
| 3 | Size limit during a process storm | never exceeded, measured after every write |
| 4 | `kill -9`, full disk, cut-off file | at most one minute lost, everything else readable |
| 5 | Secret in arguments and environment | found in no file, log or export |
| 6 | Three people who do not know Marrow look for one incident each | all three find it in under a minute |

The five incidents: a parallel compile, a program that uses more memory than is free, synced writes in a container, one shell loop per core starting tiny programs, one busy loop per core. Each script first checks that it really crosses a threshold on the test machine. **Finding a spike and naming its cause are scored separately,** so that a weak workload does not look like a failure, or hide one. The second one runs out of the memory of its own control group, not of the machine, because a full machine could end programs that have nothing to do with the test. The scripts are in [probes](../probes/README.md#incidents).

The resource goals follow from the first measurements: a process scan took 1.6 ms, which is 0.016 % of a core every 10 seconds. The rest of the budget is for control groups, encoding and writing.

## When we stop or change course

- **More than one incident is missed in test 1.** Then a recorder without root is too blind. We decide whether to require a privileged helper before building any interface.
- **A quiet desktop needs more than 20 MB per day.** Then the encoding is wrong and comes first.
- **below with its default settings answers all six tests as well.** Then the honest result is to improve below, or to narrow Marrow to what remains.

Test 1 and test 6 are run with atop and below too, with their defaults, and the results are published.
