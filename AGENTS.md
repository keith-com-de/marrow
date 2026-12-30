# Working on Marrow

Marrow is a local system monitor that records history, written in Blood. The project is in the planning phase. Do not add product code before the maintainer approves the first milestone.

## Read first

- `docs/MVP.md` for what is being built now.
- `docs/ARCHITECTURE.md` before touching module boundaries or the data model.
- `docs/STORAGE.md` before touching anything that is written to disk.
- `docs/DECISIONS.md` before reopening a settled question. Add an entry when you settle a new one.

## Rules

- Everything public is in English: docs, code, comments, commits, issues.
- Separate planned from implemented. A feature is implemented when it is on `main` with a test.
- Never invent a Blood API. Check it with `blood map --sig`, `blood show` or the source of the pinned release.
- Never publish a number without the command, machine and version that produced it. Publish bad results too.
- Never record command-line arguments, environment variables or file contents by default. A test must cover this for every output, including logs and exports.
- Missing data is a gap with a reason. It is never zero.
- Look at how other tools behave, but do not copy code from GPL projects (atop, htop, netdata). Record the origin of any borrowed code or artwork.
- Prefer deleting to abstracting. A new dependency or module needs a reason in the commit message.

## Toolchain

The Blood version is pinned exactly. The baseline for the first milestone is **0.0.27**. Upgrades follow `docs/BLOOD.md#upgrade-policy` and never share a commit with other work.

Once there is code, the gate before every commit is:

```sh
blood test
blood check
blood lint
```

## Commits

One topic per commit, imperative subject line, body only when the reason is not obvious.
