# Decisions

Newest last. A decision can be changed by a new entry that says why.

## Made

**D1. History comes before the interface.** (2026-12-30) The first version records and answers in plain text. The unknown is whether the data names the culprit, and that needs no interface. [ROADMAP.md](ROADMAP.md)

**D2. Live and history are one view.** (2026-12-30) One snapshot type and one screen with a time cursor. This replaces separate "live" and "replay" programs.

**D3. Files are the only connection between recorder and views.** (2026-12-30) No socket and no protocol. The cost is up to one minute of delay in recorded data. [ARCHITECTURE.md](ARCHITECTURE.md)

**D4. Works as a normal user.** (2026-12-30) Rights are optional extras. Disk use of other users' processes is therefore shown per service or container, not per process.

**D5. Control groups belong to the first version.** (2026-12-30) They are the best source of disk activity without root, with known limits listed in [ARCHITECTURE.md](ARCHITECTURE.md#where-the-numbers-come-from). cgroup v2 only.

**D6. No arguments, no environment.** (2026-12-30) Not recorded by default. atop and below do record arguments. [STORAGE.md](STORAGE.md#privacy)

**D7. Blood is pinned to 0.0.27.** (2026-12-30) Upgrades happen alone and for a reason. [BLOOD.md](BLOOD.md#upgrade-policy)

**D8. The desktop version is a separate binary after 1.0.** (2026-12-30) It shares data and logic, not views.

**D9. No shared view layer for terminal and window.** (2026-12-30) Blood's two packages have no common widgets, and inventing a layer now would be guesswork.

**D10. Coarse data is written while recording.** (2026-12-30) The first draft compacted fine data later. That cannot keep the true top programs, and needs temporary files and careful replacement. Separate append-only series avoid both. [STORAGE.md](STORAGE.md#keeping-the-culprit)

**D11. Apache-2.0.** (2026-12-30) Permissive, with a patent clause, and compatible with code from Blood (MIT) and below.

**D12. Visual direction A, "Core", with the wide overview from C, "Strata".** (2026-12-30) Needed from 0.2 on. [DESIGN.md](DESIGN.md)

**D13. A recorder never appends to a file it did not start.** (2026-12-30) The plan was to cut a damaged tail and continue the file. Starting a new file leaves nothing to repair, and every file belongs to one boot.

**D14. CPU time of finished children is recorded.** (2026-12-30) The kernel adds it to the parent, also for programs too short-lived for any sample, and it can be read without root. It will be shown as "children of", next to the unexplained load. A parent that never waits for its children does not get it.

**D15. The terminal view uses `terminal`, not `tui`.** (2026-12-30) One screen with graphs and a table needs cells, not widgets. It is one dependency less that can break. Text fields, if they come, may change this.

**D16. The terminal view was built before the end of 0.1.** (2026-12-30) While the first 24-hour recording runs, there was time for it. The order of the remaining tests does not change: 0.1 is done when they pass.

**D17. A window prototype lives in `desktop/`, as its own package.** (2026-12-30) It tests the framework early and is not a release target, D8 still holds. Blood packages may not link to files outside of themselves, so its build script copies the shared modules. If it stays, the modules become a package of their own.

**D18. `inspect` follows a name.** (2026-12-30) Programs of that name in any group count together, so restarts do not matter. If no program has the name, the group with that short name is followed.

**D19. The main view has two timelines and lists programs.** (2026-12-30) The far one shows the day, the near one the hour around the moment, so that one always sees where one is. Processes of the same name and group are one row, because a build with eleven compilers filled the table with one answer. Chosen from three drafts. The others were the old layout without lines, and boxes like btop's. [DESIGN.md](DESIGN.md#what-came-out-differently)

**D20. Linux, macOS and Windows.** (2026-12-30) Marrow is developed for all three from now on, and the first release with ready-made programs waits for all three. Continuous integration builds, tests and records on macOS 15 and Windows Server 2025. Blood itself calls Windows experimental. This replaces "macOS after 1.0".

**D21. `marrow setup` and a small settings file.** (2026-12-30) Flags in a service file would be a second place for the same settings and different on every system. The file has three lines. Recording in the background has to be chosen, Enter alone never starts it. With flags, setup shows a preview, and only `--yes` changes something, so scripts and coding agents can show a person what will happen. This settles O3.

**D22. The system starts the recorder, and the recorder says what it runs with.** (2026-12-30) systemd, launchd and the Windows Task Scheduler do the work, each as the user and without administrator rights. A recorder writes its settings and its program into a small file after its first snapshot. `marrow setup` compares that, because a settings file only tells what somebody wanted. On Windows, ending a task does not reach the program in it, so the recorder watches its console and ends with it.

**D23. The first release is not signed by Apple or Microsoft.** (2026-12-30) Signing costs money every year and needs accounts. Files that `curl` or PowerShell fetch are not marked as coming from the internet, so Gatekeeper and SmartScreen usually do not ask, and the linker's own signature is enough for Apple silicon. Files from a browser get a warning, and Smart App Control can refuse the program either way. [INSTALL.md](INSTALL.md#checking-it-first) says so. Not tried on an ordinary Mac or Windows computer yet. This settles O8 for now.

**D24. The Windows task keeps `conhost.exe --headless`.** (2026-12-30) It keeps a window from opening. Microsoft does not document the switch, and public detection rules of Elastic, Splunk and Sigma look for it, which [INSTALL.md](INSTALL.md#checking-it-first) says too. A second program without a console can replace it later. This settles O9 for now.

**D25. The installer changes the `Path` on Windows, but no shell profile elsewhere.** (2026-12-30) It only showed the command at first, and the first testers did not find `marrow` afterwards. The `Path` of a user is one value with one meaning. On Linux and macOS there are many profiles, and the directory is often there already.

**D26. A task on Windows says who may change it.** (2026-12-30) Made in a window with administrator rights, it could not be changed or removed in an ordinary one. So it names the system, administrators and its user. Nobody else gets rights through it.

**D27. Plain segment files instead of SQLite.** (2026-12-31) Measured advantage in memory, binary size and build time, and 24 hours of real recording needed 8.5 MB without a gap. The fallback stays SQLite with the same compressed blocks. This settles P1. [STORAGE.md](STORAGE.md)

**D28. 10 second interval, 256 MB limit.** (2026-12-31) On the machine of the first long run that is 0.043 % of a core and about 30 days of history. This settles P2.

**D29. The memory goal is about the process.** (2026-12-31) It counts the resident memory of the recorder. systemd also counts the files it wrote, as long as Linux keeps them in memory, and that part grows with the history. By that count the first run missed the goal, 11.2 MB instead of 10. The kernel can take this memory back at any time. We changed what the goal means after seeing the result, so both numbers are published. [BENCHMARKS.md](BENCHMARKS.md#first-24-hours)

**D30. Windows is asked what kind of window it is.** (2026-12-31) Up to 0.1.0-alpha.3 the view was ASCII in 16 colours on Windows, because it relied on variables that only exist elsewhere. Now it uses all colours there, and plain blocks if the console window is the old one, whose fonts lack the finer ones. The class of the window tells, because `WT_SESSION` is missing if Windows itself opens a program in Windows Terminal.

**D31. Blood is pinned to 0.0.28.** (2026-12-31) The reason is the tray icon of the desktop version: the package we want to try for it needs 0.0.28. This replaces the number in D7, not the rule. [BLOOD.md](BLOOD.md#upgrade-policy)

**D32. The desktop version moves forward to 0.2, as two more programs.** (2026-12-31) A window to look at the history and to switch things, and icons in the taskbar that show the load all the time. This replaces the "after 1.0" in D8. The process tree and the trial with new users move to 0.3. They are programs of their own, because the window needs more than 100 MB on some systems and may not run all the time, and because the recorder shall not link graphics libraries. Files are all they share: the window calls `marrow setup` for the recording, and the icon goes away when its file is gone. An experiment ran on all three systems in continuous integration before this was written. [tray/README.md](../tray/README.md)

**D33. The icons are drawn with an adapted copy of `blood-menubar`.** (2026-12-31) Blood has no taskbar icon. The package (MIT, 0.7.0) shows neither pictures of our own nor several icons of one program on Linux, both of which the design needs. So `tray/src/bar` holds the parts we use, about 1,000 lines, with pictures added and everything else removed. Its README names the origin and the commit. The price is that fixes from there have to be carried over by hand.

**D34. Settings are a small window of fixed size, apart from the history.** (2026-12-31) It cannot be made bigger where the system lets a program say so. Where it does not, the content stays in the middle. There is no main switch for the taskbar: it is on while at least one icon is. The texts exist in English and German.

**D35. The window and the icons are one more archive, and the installer asks.** (2026-12-31) Most of the download is the window, and a server needs neither. The answer without typing anything is no. An update brings along what is there. On macOS the window is an app in `~/Applications`, signed without a certificate like the other programs, see D23. Its icon there and on Windows is put in when packing, from the same drawing the window shows. On Linux everything but wgpu-native comes from the system, so the window needs glibc 2.38, more than the command does. [INSTALL.md](INSTALL.md)

**D36. Any program of the same user may talk to the icons.** (2026-12-31) On Linux they listen on the session bus and, like every tray icon, cannot tell who clicks. Another program can open the window, end the icons or remove them from the taskbar. It could do the same without them, so there is no check. What it sends must not break anything: messages are limited in length and answers are always written anew. Names of programs are cleaned before they reach a menu.

**D37. Blocks are synced every ten minutes, not every minute.** (2027-01-01) Every block is still written at once, so a crash of the recorder loses a minute at most and views see it immediately. Only a power failure can cost more. On a desktop with Btrfs the recorder wrote 57 MB a day for 15 MB of history, because every sync makes Btrfs write its own data too. [STORAGE.md](STORAGE.md)

**D38. Marrow comes in two sizes, Minimal and Full.** (2027-01-01) Minimal is the recorder and the terminal view, Full adds the window and the monitor in the taskbar. Minimal is 0.1, because it is nearly complete. Full is 0.2, because nobody has tried it on an ordinary computer yet. This replaces the "after 1.0" in D8. The process tree and the trial with new users move to 0.3. [ROADMAP.md](ROADMAP.md#two-ways-to-install-it)

**D39. A CPU goal missed by hundredths does not hold 0.1 back.** (2027-01-01) The goal stays 0.1 % of a core and the number is published as missed. Going further would mean reading less or less often, which costs answers.

**D40. The cheaper recorder gets no 24-hour test of its own.** (2027-01-02) 0.1.0-alpha.3 already ran 25 hours on a desktop without a gap, and what the new one saves was measured side by side. Open is only whether it stays stable over many hours, because it keeps files open now. Ordinary use for a day or two shows that, and the numbers are published too.

**D41. The installer asks for Minimal or Full, and `--minimal` takes the desktop part away again.** (2027-01-02) This carries out D38. Only Enter means Minimal, as the answer no did in D35. An update keeps the size and does not ask again. Going back removes only files that Marrow wrote, and never the history or the settings. There is no uninstaller for the command itself, [INSTALL.md](INSTALL.md#removing-it) says what to delete.

**D42. The icons show numbers, and KDE gets a wider display.** (2027-01-02) The first person with the icons on an ordinary desktop wanted numbers and percent instead of slices of bone with signs. So each icon is a number in the color of its value, with a line of marrow below it. Every size is drawn on its own, without a font. Disks and networks have no 100 %, so they show a rate, such as 12M or .3M. An icon is a small square everywhere, which leaves no room for names. KDE has widgets for that, so there is a small one in QML in [plasma](../plasma). It is the only part not written in Blood, because Plasma takes nothing else. It reads KDE's own ksystemstats and not ours, so that it needs no second process that measures, and its numbers can differ a little from the icons.

**D44. 0.1 goes out although not every test passed.** (2027-01-02) On a desktop the recorder writes about 28 MB a day instead of 20. Writing less would mean writing less often, and then a crash costs more than a minute of history. Three people looking for an incident, test 6, is still postponed to 0.3, and the programs stay unsigned as in D23. All of this is said in the release. D41 to D43 belong to parts that are not merged yet.

**D45. The window asks before a smaller limit, and nothing else.** (2027-01-02) A smaller limit deletes the oldest history at once, and that cannot be undone. `marrow setup` always said so, but the window went ahead after one click. Everything else there can be switched back. On Windows the installer also stopped starting the program in the taskbar to remove it: in a window with the rights of an administrator it would have passed them on to whatever lies under that name.

**D46. 0.2 starts as a beta, without trials on ordinary computers.** (2027-01-02) Its milestone asks that somebody installs both sizes on an ordinary Linux, macOS and Windows computer without help. We have only one such computer, a Fedora desktop with KDE, and there the programs were copied by hand. So continuous integration has to be enough for now: it installs both sizes on all three systems, and on Windows also as an ordinary account at a screen. The icons also miss their goals narrowly, with 0.224 % of a core and a short peak of 22 MB. So 0.2.0-beta.1 is a pre-release next to 0.1.1, which stays the version for everybody. It says what nobody tried. If people report no serious fault, it becomes 0.2.0.

**D47. Time works the same in the window as in the terminal.** (2027-01-02) The window had no far timeline, zoomed freely around the pointer, and a cursor that could not be dragged. The first person who used both found the terminal nicer. Now the window has the far timeline with the bracket, and the wheel goes through the same nine spans and keeps the cursor in its place. That gives up zooming around the pointer. One difference stays: dragging on the far timeline moves the bracket with the pointer, where the terminal waits until the cursor reaches its edge. [desktop/README.md](../desktop/README.md)

**D48. The window keeps one overview for all programs, and a program outlives its restarts.** (2027-01-02) In the overview of the window every row is a program and every place a stretch of time, where the terminal shows the whole machine and its spikes. Reading a month takes seconds, so it is read in portions of 10 ms, newest first, and once for everybody: after that the month of any program needs no reading. Nothing of it is written to the disk. On the first real history a browser was a new program after every start, because systemd puts a number into the name of its scope, and 82 hours had 155,178 programs. So the window leaves these numbers out. Services and containers keep their full names. [desktop/README.md](../desktop/README.md)

## Provisional

**P3. Commands.** Of the proposed list we would keep `record`, `history`, `inspect`, `compare`, `export`, `fetch` and `doctor`.

| Proposed | Instead | Why |
|---|---|---|
| `live` | `marrow` | the default |
| `replay` | `marrow --at 14:30` | same screen, other time |
| `daemon` | `record`, started by the service of `setup` | one way to run it |
| `config` | `setup`, or edit the file | nothing to add |
| `gui` | separate `marrow-desktop` | graphics libraries stay out |
| `version` | `--version` | convention |

## Open

| | Question | Suggestion | Needed by |
|---|---|---|---|
| O2 | Privileged helper: process accounting, kernel process events or eBPF | decide after measuring how much load stays unexplained | 0.6, earlier if the MVP test fails |
| O5 | Fetch directly after 0.1 for more visibility | possible, does not block anything | after 0.1 |
| O6 | Distribution logos | own artwork, trademark rules checked one by one | 0.4 |
| O7 | Container names need the Docker socket, which Blood counts as network access | keep the main program without network rights and put the lookup into a small separate helper | 0.5 |

## Risks

| Risk | Likelihood | Effect | What we do |
|---|---|---|---|
| Blood breaks things between releases | certain | medium | pin, wrapper modules, upgrades alone |
| Compiler or runtime bug in a long-running recorder | likely | high | 24 hour and 30 day runs, crash-safe files, systemd restart |
| Blood is abandoned or changes direction | possible | very high | documented file format, small code base, no hard dependency on its packages in `model` |
| Short-lived programs stay invisible without root | certain | high | show as unexplained, control group totals, optional helper |
| Not different enough from below | possible | high | run the same tests on below, publish, change course if needed |
| Wrong culprit is blamed | possible | high | show the rule and the numbers, never claim a cause |
| Private data in recordings | possible | high | collect less, private files, secret test |
| Few contributors know Blood | certain | medium | small modules, plain code, good documents |
| Scope grows | likely | high | one milestone at a time, "out" lists |
