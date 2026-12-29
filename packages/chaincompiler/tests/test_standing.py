"""The one question a writer asks of a folder (DESIGN.md §4): is this free, or as I left it? For a page, a shared folder and a whole one."""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from chaincompiler import after_writing, before_writing, not_as_left, take_away, wrote


@pytest.fixture
def book(tmp_path: Path) -> Path:
    folder = tmp_path / "book"
    before_writing(folder, by="binder")                                  # not there: free
    (folder / "pages").mkdir(parents=True)
    (folder / "pages/one.md").write_text("one")
    (folder / "index.md").write_text("index")
    after_writing(folder, by="binder")
    return folder


def test_a_folder_as_it_was_left_is_the_writers_to_make_again(book):
    before_writing(book, by="binder")
    assert not_as_left(book, by="binder") == [] and wrote(book, by="binder") == ["index.md", "pages/one.md"]
    (book / "index.md").unlink()                                         # one that is gone is nobody's loss
    before_writing(book, by="binder")


def test_a_strangers_file_and_a_changed_one_are_named_and_nothing_is_decided(book):
    (book / "letter.txt").write_text("mine")
    (book / "index.md").write_text("index, and my words")
    assert not_as_left(book, by="binder") == ["index.md", "letter.txt"]
    with pytest.raises(FileExistsError, match="letter.txt there was not made by this, and index.md changed since it was made.*Ask me"):
        before_writing(book, by="binder", instead="Ask me")
    assert (book / "letter.txt").read_text() == "mine"


def test_in_a_shared_folder_only_the_files_asked_for_count(book):
    (book / "letter.txt").write_text("mine")
    before_writing(book, ["index.md", "new.md"], by="binder")
    assert not_as_left(book, ["index.md", "letter.txt"], by="binder") == ["letter.txt"]


def test_each_writer_has_a_record_of_its_own_and_one_without_owns_nothing(book):
    assert not_as_left(book, by="another") == [".binder-wrote.json", "index.md", "pages/one.md"]
    after_writing(book, ["index.md"], by="another")                      # taken over, by whoever looked at it
    assert not_as_left(book, ["index.md"], by="another") == [] == not_as_left(book, ["index.md"], by="binder")
    assert not_as_left(book, by="binder") == [".another-wrote.json"], "whose folder it is alone sees that somebody else wrote there"


def test_what_other_writers_left_inside_goes_with_the_whole_folder_so_it_can_be_made_again(tmp_path):
    for _ in range(3):
        before_writing(tmp_path / "out", by="outer")
        take_away(tmp_path / "out", by="outer")
        assert not (tmp_path / "out").exists() or list((tmp_path / "out").iterdir()) == []
        before_writing(tmp_path / "out/inner", by="inner")
        (tmp_path / "out/inner").mkdir(parents=True)
        (tmp_path / "out/inner/page.md").write_text("page")
        after_writing(tmp_path / "out/inner", by="inner")
        after_writing(tmp_path / "out", by="outer")
    (tmp_path / "out/inner/page.md").unlink()
    take_away(tmp_path / "out", by="outer")
    assert list((tmp_path / "out").iterdir()) == []


def test_leavings_and_the_records_count_for_nothing_and_a_link_or_a_file_in_the_place_does(book, tmp_path):
    for name in ("build/x", "a.egg-info/y", "pages/__pycache__/z", ".DS_Store"):
        (book / name).parent.mkdir(exist_ok=True)
        (book / name).write_text("x")
    over = ("build", "*.egg-info", "__pycache__")
    assert not_as_left(book, by="binder", pass_over=over) == []
    os.symlink(tmp_path / "gone", book / "link")
    assert not_as_left(book, by="binder", pass_over=over) == ["link"]
    (tmp_path / "file").write_text("mine")
    assert not_as_left(tmp_path / "file", by="binder") == ["file"]
    with pytest.raises(ValueError):
        after_writing(book, by="../x")


def test_taking_away_removes_the_writers_own_unchanged_files_and_leaves_everything_else(book):
    for name in (".git/HEAD", "pages/letter.txt", "build/x"):
        (book / name).parent.mkdir(exist_ok=True)
        (book / name).write_text("mine")
    (book / "nothing").mkdir()
    (book / "index.md").write_text("index, and my words")
    assert take_away(book, by="another") == [] and take_away(book, by="binder") == ["pages/one.md"]
    assert sorted(p.relative_to(book).as_posix() for p in book.rglob("*") if not p.is_dir()) == [
        ".binder-wrote.json", ".git/HEAD", "build/x", "index.md", "pages/letter.txt"] and (book / "nothing").is_dir()


def test_a_folder_left_empty_goes_and_one_file_alone_can_be_taken(book):
    (book / "pages/two.md").write_text("two")
    after_writing(book, by="binder")
    assert take_away(book, ["pages/one.md"], by="binder") == ["pages/one.md"] and (book / "pages/two.md").is_file()
    assert take_away(book, by="binder") == ["index.md", "pages/two.md"] and not (book / "pages").exists() and book.is_dir()


def test_a_folder_that_cannot_be_read_is_an_error_and_never_passed_by(book):
    (book / "closed").mkdir()
    (book / "closed/letter.txt").write_text("mine")
    (book / "closed").chmod(0)
    try:
        if os.access(book / "closed", os.R_OK):
            pytest.skip("whoever runs this reads everything")
        with pytest.raises(PermissionError):
            before_writing(book, by="binder")
    finally:
        (book / "closed").chmod(0o755)
