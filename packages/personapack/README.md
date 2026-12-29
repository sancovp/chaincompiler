# personapack — a library of ready personas to seat as agents

`personapack` is a library of ready personas for the agents [ChainCompiler](https://github.com/sancovp/chaincompiler)
builds. Each entry is a whole persona — a `PersonaBundle` from [`personacc`](https://pypi.org/project/personacc/):
description blocks, attention chains and at least one chain of reasoning that uses them — carried with

- its invocation terms (the names it answers to),
- its provenance,
- its domain,
- and an activation grade, `seed` < `proven-in-forge` < `tested-with-receipt`, with the receipt behind the grade.

`seat(name)` returns the keyword arguments `chainaios.make_gba` takes, so one call seats a persona as an agent. The library holds ten: the three seed personas, five proven in the forge (Aegis, SdnaSynth, OfferAegis,
FrameBudgetGuardian and ParamitaReader) and two tested with a live model (Bodhisattva and SamayaReviewer). What stands
behind each grade is in the package: `personapack.prove(name)` seats a persona into an agent and checks it closed, and
`personapack.get(name).evidence` is the folder that holds the build script, the task and what a tested persona made.

## Install

```bash
python3 -m venv chaincompiler-env
source chaincompiler-env/bin/activate
pip install "personapack[forge]"
```

`personapack` brings [`personacc`](https://pypi.org/project/personacc/) and [`corcc`](https://pypi.org/project/corcc/) at
the same release, and its extra `forge` brings [`chainaios`](https://pypi.org/project/chainaios/), which seats a persona as
an agent. To work on it,
clone the [repository](https://github.com/sancovp/chaincompiler) and run `./install.sh`, which installs all fifteen
packages editable.

## Use

```python
import personapack
from chainaios import make_gba

print(personapack.get("samayareviewer").activation_grade)       # tested-with-receipt
gba = make_gba("review", "./reviewer", **personapack.seat("samayareviewer"))   # its chains, persona and role
print(gba.closed)                                                # True
```

## Its design

The repository's [`DESIGN.md`](https://github.com/sancovp/chaincompiler/blob/main/DESIGN.md) §6.

## License

MIT.
