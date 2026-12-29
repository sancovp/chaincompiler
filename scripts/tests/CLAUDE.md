# scripts/tests/ — the tests of the repository's own tools

`test_check_versions.py` plants each refusal of `../check_versions.py` in a copy of the tree and sees it caught, the
tree itself passing; `test_plugin_proof.py` holds the plugin proof's grader to its negative controls — a baseline
transcript passes, and one planted failure each fails exactly its check — to the seconds it records from the
session's start, and to what it keeps of the base skill package: the package found where named and refused where it is
not, a listing that could not be read refused as unread and never as an absent package, a session's seat refused below 0.2.1, each of the plugin's own install checks failing alone, the structure check
the package's own; `test_server_launch.py` runs the plugin's server launcher against a fake `uv` and checks its stored
answers against the real server; `test_examples_are_acts.py` holds what a reader copies to acts; `test_the_pages_lead_to_an_agent.py` runs `make-agent`'s commands as they stand; `test_commands_run_in_any_terminal.py` holds a page's commands to what a Mac's Terminal takes; `test_skill_examples.py` runs every Python block of the README, of the eight capability skills and of
`bandit-chain-system` alone, piped into `python3 -` in an empty folder, as a skill's uv line says to;
`test_upload_release.py` holds the upload driver's order and its decisions against a stand-in PyPI, and its reading of
whether PyPI holds a release against a PyPI whose project JSON trails its version JSON, whose simple index lists a
release in one form and not the other, and whose cache can still serve a copy from before the upload; `test_release_check.py` plants
each kind of finding of `../release_check.py` and sees it named, each part finding nothing on a clean stand-in, and the
command itself exiting 1 naming a finding, 0 with none; `test_usage_hook.py` runs the plugin's usage hook as Claude
Code runs it and reads the line it logs; `test_build_dev_skills.py` holds the dev skills' tree to its sources, a node edited by hand named;
`test_skill_files_through_skilltree.py` reads every package's source and refuses a `SKILL.md` parsed or written by hand, and holds the base's `write_skill` to the bytes APE renders and the gates to what Claude Code's loader reads;
`test_persona_aios_texts.py` reads every persona AIOS folder the git tree holding the repository tracks (the source home's whole tree, or the clone), recovers each one's inputs from its `CLAUDE.md`, writes it again from them and refuses one whose three written files differ from that write by a byte, an old text, a stale section under its marker, an unreadable text and an edited `kb/README.md` planted and named, and is skipped, naming why, where glyphsteer is not installed;
`test_gba_role_texts.py` reads every GBA the git tree holding the repository tracks and refuses one whose role or lord `CLAUDE.md` is not what `chainaios.role_texts` gives from its own manifest, a role written as plain text and a lord's section edited under its marker planted and named;
`test_update_site.py` holds the site's generator to naming a phase whose status and evidence disagree and writing nothing then, and to leaving the board as it stands; the board's phases and versions to the id registry; and the README's roadmap to every phase;
`test_whereimport.py` holds `../whereimport.py` to naming every package it is asked about, a missing one among them, and failing that session;
`test_superseded_installs.py` holds `../superseded_installs.py` to naming an old name beside its rename and a package the checkout no longer has, and nothing installed from elsewhere; `test_bigdog_build.py` builds bigdog's rule export twice in a copy of its
folder and sees the same bytes, with no time in them (`DESIGN.md` §16 · §17 · §18 · §19). `test_design_names_every_file.py` refuses a code file named neither in `DESIGN.md` nor in a page of `design/`;
`test_build_readme.py` holds the README to its two homes; `test_what_a_stranger_reads.py` does what the design's seven sections for a stranger say;
`test_site_and_examples.py` holds the site's archetypes and posts to what writes them and runs
`examples/wisdom_world.py` to the end of its own check (`DESIGN.md` §17 · §19). Run them from the repository root: `python3 -m pytest scripts/tests`.
