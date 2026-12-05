# build history — Espgaluda II Omake Plus

The project's chronological record: **every build, every commit, and the reasoning behind it.**

This file is **append-only**. Never rewrite or reorder past entries — add new ones at the top. The current state of the project lives in [`dev_notes.md`](dev_notes.md); this file answers "what happened, and why."

> **Path convention:** all paths below are repo-relative, written `[repo]\...`. Never substitute a drive letter or absolute machine path. See [Path Conventions](dev_notes.md#path-conventions-repo-relative-paths-only).

## Why this file exists

This repo is a **template** that gets forked into a new project per game. When that happens, the whole `dev_notes/` directory is copied forward. The new project then needs to answer two different questions, and this split keeps each answer in the right place:

| Question | Answered by |
|----------|-------------|
| "How does this project work right now?" | [`dev_notes.md`](dev_notes.md) — current state, rewritten each build |
| "What has been done to it, and why?" | **this file** — chronological record, appended to each build |

A new project inherits the full engineering record without anyone having to dig through `git log`, guess what a build number means, or re-derive why a design decision was made.

## Relationship to the README

Three files, three audiences — do not duplicate content between them:

| File | Holds | Audience |
|------|-------|----------|
| `README.md` → **Change Notes** | Concise changelog: version, date, one-line summary | Someone browsing the repo on GitHub |
| `dev_notes/build_history.md` (this file) | Full engineering record: commits, files touched, reasoning, gotchas | Someone taking over the project, or you returning months later |
| `dev_notes/dev_notes.md` | Current state: structure, data, paths, workflow, findings | Anyone working on the project today |

The README says *what* changed. This file says *what changed, where, and why*. `dev_notes.md` describes the project as it stands.

## Entry format

Newest entry first, directly below the "Build N" heading:

```
### Build <N> — <YYYY-MM-DD>

**Commits:** `<short-hash>`, `<short-hash>`

**What changed:**
- `<file>` — what changed in it and why

**Why:** the reasoning behind the build

**Gotchas:** things that will cost time to rediscover
```

Rules:

- **One build = one logical commit** where practical. If a build needs several commits, list them all.
- **Commit messages** state *what* changed; these entries state *why*. Complementary, not duplicated.
- **Reference commits by short hash** (e.g. `a1b2c3d`). Use `git show <hash>` for the full diff.
- **Include the gotchas.** An entry that only lists files is nearly as useless as the commit log itself.

---

## Build 6 (second version) — 2026-12-05

**Commits:** `998b7f4`

**What changed:** `src/slow.s`: slowdown only, replacing the reverted first Build 6 (no bar, cooldown or 1 player lock); `.mra` is `B6`, `omake_u4` CRC `e2e58a99`.

**Why:** the owner asked for just the slowdown.

**Checked:** MAME 0.289, automated stage 1 runs: bullets near the ship at half speed, none far away; slowed bullets at most 33 px away, including during kakusei; bullet score and cancel matched their models; web and Python ZIPs hold the same files. Not tested on MiSTer, 2P, bosses, lasers or Zesshikai specifically.

---

## Build 6 reverted — 2026-12-05

The owner did not like Build 6 (bullet slowdown, bar, 1 player lock) and went back to Build 5. Build 6 was never committed; the entry below is kept as a record.

---

## Build 6 — 2026-12-05

**Commits:** none (reverted before commit).

**What changed:** `src/slow.s`: Omake Plus bullet slowdown near the ship, red bar in the bottom frame, player 2 Start ignored; patchers carry it; `.mra` is `B6`, `omake_u4` CRC `756bc9bb`.

**Why:** requested.

**Checked:** MAME 0.289, automated stage 1 runs: bullets near the ship measured at half speed; slowed bullets at most 32.9 px away, including during kakusei; drain lasted 120 frames; bar seen at four levels; player 2 could join in Original Arcade and not in Omake Plus, in game or from the mode menu; bullet scoring and cancel still matched their models; web and Python ZIPs hold the same files. Not tested on MiSTer, bosses, special bullets or lasers specifically, or Kakusei Zesshikai specifically.

**Gotchas:** the on-screen "press start" prompt for player 2 is not hidden.

---

## Build 5 — 2026-12-05

**Commits:** `0d9bc56`

**What changed:** Build 4's kill multiplier removed (`src/mult.s` deleted); cancelled bullets now score 40 x count with the `x` number (`src/cancel.s`, new `src/bscore.s`); `.mra` is `B5`, `omake_u4` CRC `5eccc6e2`.

**Why:** the owner chose to match kakusei, which scores cancelled bullets and does not multiply enemy points.

**Checked:** MAME 0.289, automated stage 1 runs: Omake Plus 185 bullet score calls matched a Lua model (cap 100 reached, count restarted after death and after kakusei, none during kakusei); Original Arcade made none; the cancel itself still matched its model. Numbers seen on screen. Web and Python ZIPs hold the same files. This build is not tested on MiSTer, 2P or bosses specifically.

**Gotchas:** the `0x0C0DF96C` hook needs its own re-pack window (`0x8E800`).

---

## Build 4 — 2026-12-05

**Commits:** `0d9bc56`

**What changed:** `src/mult.s` (kill multiplier and `x` number); patchers carry it; `.mra` is `B4`.

**Why:** requested.

**Checked:** MAME 0.289, one automated stage 1 run per mode: score adds matched a Lua model (Omake Plus 217 point events, highest count 25; Original unchanged); numbers seen on screen; web and Python ZIPs hold the same files. Not tested on MiSTer, 2P, bosses specifically, or the 500 cap.

**Gotchas:** re-pack windows must extend about 0x800 bytes past an edit, or later back-references copy changed data.

---

## Build 3 — 2026-12-05

**Commits:** `0d9bc56`

**What changed:** `src/cancel.s` (Omake Plus cascading bullet cancel into gold gems, 48/24 px, chain cap 64); patchers carry it (`CODE`, `HOOKS`, one more `WINDOWS` entry); `.mra` is `B3`.

- Output ZIP is now deflate-compressed (was stored) in both patchers, at the owner's request.

**Why:** requested; radii doubled from 24/10 by the owner, cap 64 to be judged in play.

**Checked:** MAME 0.289, one automated stage 1 run per mode: in Omake Plus 79 cancels (818 bullets) matched a Lua model of the rules exactly and gems were collected; no cancels in Original Arcade. Not tested on MiSTer, 2P, bosses specifically, or with kakusei active.

**Gotchas:** `0x0C06EB40` looks like the gem routine but only hides bullets. A PC-relative load in a delay slot silently broke the first version.

---

## Build 2 — 2026-12-05

**Commits:** `0d9bc56`

**What changed:** mode menu (`src/menu.s`), Omake Plus shield refill, kakusei exit loss removal and 9999 gold limit (`src/game.s`); both patchers carry the assembled code (`CODE`, `HOOKS`); `.mra` is `B2`, `omake_u4` CRC `1e5df526`.

**Why:** requested features. The cascading bullet cancel was requested too and is **not** in this build; the owner chose to release without it.

**Checked:** web (Node) and Python ZIPs identical; MAME 0.289: menu, shield refill, exit loss, gold limit. Not tested on MiSTer, 2P, free play or continue.

**Gotchas:** after changing a `.s` file, reassemble and update `CODE` in `patch.py`. The mode stays set in RAM until the menu next appears, so attract play may follow the last choice.

---

## Build 1 — 2026-12-05

**Commits:** `441b506`

**What changed:**
- `patch.py`, `src/patch.py` — new patcher for Espgaluda II.
- `index.html` — first-game (Espgaluda, IGS PGM) data removed; same logic as `patch.py`.
- `mister/Espgaluda II Omake Plus.mra` — `B1`, `omake_u4` CRC `67967a7c`.
- Boot date, warning message and footer, and `SALE BY AMI` -> `NOT FOR SALE`.

**Why:** requested tweaks; Build 1 is not a passthrough.

**Checked:** web (run under Node) and Python ZIPs identical; screens verified in MAME 0.289. Confirmed on MiSTer by the project owner.

**Gotchas:** text is packed (see dev_notes). The boot date sits half a character left of the original centre because the record is 20 bytes.

---

## Build 0 — Template state

**Commits:** the initial commit of this repository — the template as shipped, with no prior history.

**What it is:** the shipped template. All game-specific values are placeholders. `BUILD = 0`.

| File | Contents |
|------|----------|
| `index.html` | Web patcher — browser-based UI + patching logic. Constants are placeholders (`GAME_NAME`, `ROMSET_NAME`, `PATCHED_ZIP_NAME`, `MRA_NAME`), `BUILD = 0`, `PATCHED`/`OUT_NAMES` empty, `PATCHES` reduced to examples, `MRA_TEMPLATE` empty. |
| `patch.py` | **Empty placeholder** — the CLI patcher and its `--write-web` flag are not implemented yet. `index.html` comments still reference the flag. **Required for Build 1** — must be implemented in `src/` and deployed to repo root, matching `index.html` byte-for-byte. |
| `mister/example.mra` | A real, filled-in MiSTer core definition (CAVE `cv1k`, Build 29). Kept as the **worked example** of a complete core — it does **not** match the placeholder state of `index.html`. Replace it when starting a new project. |
| `roms/` | Holds only an empty `keep` placeholder so the folder survives a clone. **No ROM data is included.** |
| `dev_notes/` | These notes plus [`build_history.md`](build_history.md). |
| `src/` | Empty folder added for patch-making scripts — scripts *you create* when making patches (CLI patcher, helpers, patch generators). **Not** for ROM source files (those stay in `roms/`). **Tracked in git** — committed to GitHub so the patch tooling travels with the project. |

**Why it looks like this:** the template's architecture was distilled from a working CAVE `cv1k` implementation, which proved out the hard parts — program ROM interleaving, EEPROM patching, checksum fill, and MRA embedding. That is why `patch.py` and `index.html` must stay byte-for-byte identical: the Python side is intended to generate the web side's constants (`--write-web`).

**Gotchas:**
- `patch.py` is an **empty placeholder** — the CLI patcher is not implemented. The web patcher in `index.html` is the only working path.
- The `.mra` in `mister/` does **not** match the placeholder state of `index.html`. A new project replaces it.
- No ROM data is included; `roms/` holds only an empty `keep` placeholder.
- `.gitignore` excludes `roms/`, `.claude/`, and `work/`. `roms/keep` is force-tracked so the folder survives a clone.

---

### Reference: what a filled-in game looks like vs the template

The fastest way to see which parts of the template are structural and which are game-specific. The right-hand column is the shipped worked example.

| | Template state (Build 0) | example.mra (worked example) |
|---|---|---|
| Core | *(none — placeholder)* | CAVE `cv1k` |
| Program ROMs | *(empty)* | **16-way interleave** (`<interleave output="16">`) |
| Extra ROM types | *(empty)* | Program (interleaved) + EEPROM + sound + layer 0 + layer 1 + sprites |
| Patches | *(examples only)* | CRC skip, slow-loop skips, EEPROM C-button enable |
| Checksums | *(empty)* | CRC32 + **lane checksums** (`laneSum` helper) and `CHECKSUM_FILL` |
| NVRAM | *(none)* | 526 bytes + high-score RAM init |
| Build | 0 | 29 |

**Transferable lessons:**

- A `.mra` with an `<interleave>` block means the patcher must handle lane ordering — the Python and JS implementations have to agree exactly or the output ZIP differs.
- `FOOTER` and `CHECKSUM_FILL` are game-specific offsets; leaving them at `0x000000` is a valid template state but a real game needs the correct values from the `.mra` and the ROM.
- The `<rom zip="...">` attribute is the single source of truth for the output filename — do not derive it from the MRA filename.

### Build 7 — 2026/12/5

**Commit:** not committed yet.

**What changed:** the capped cancel number counts 90 to 100 (`src/count.s`) and keeps the smaller size (`src/size.s`); `omake_u4` CRC `1c727c83`.

**Why:** a static, oversized `x100` looked flat (owner request).
