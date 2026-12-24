# evidence — what stands behind the persona pack's grades

A grade is a claim about evidence (`../entry.py`), and every piece of that evidence is in this package, so a grade can
be checked from an install: `personapack.get(<name>).evidence` is the folder an entry's receipt names.

- **`proven-in-forge`** — the persona is seated through `chainaios.make_gba` and the agent it makes is closed. The
  proof is `personapack.prove(<name>)`, which does both (with the extra `forge`, which brings chainaios); the package's
  own test runs it on every entry of the pack, on every release.
- **`tested-with-receipt`** — a live model ran seated as the persona and left what it made:
  - `siddhi-test/` — Bodhisattva. `build_siddhi.py` seats the persona into an agent; `TASK-build.md` is the task the
    seated session was given; `deliverable.md` is what it wrote, its fourteen moves performed in order before the code.
  - `geom-test/` — SamayaReviewer. `buggy2.py` is the file under review, `BUGS-KEY2.md` the fourteen defects planted in
    it, `found-B-geometry.md` what the seated reviewer found, and `found-A-words.md` what a session given the same
    file without the persona found.

A persona whose evidence is not here carries the grade its evidence here supports: ParamitaReader was seated into an
agent and run over a small codebase, and no record of what that session found was kept, so it is `proven-in-forge`.
