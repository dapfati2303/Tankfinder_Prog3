"""Tests for the Application dataclass."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from tankfinder.application import APP, Application  # noqa: E402


def test_status_contains_name_version_team_and_tags():
    app = Application(
        name="Testfinder",
        version="9.9.9",
        description="Nur ein Test",
        developers=["Anna", "Ben"],
        maintainer="Anna",
        tags=["a", "b"],
    )
    assert app.status() == (
        "Testfinder 9.9.9: Nur ein Test\n"
        "Team: Anna, Ben (Maintainer: Anna)\n"
        "Tags: a, b"
    )


def test_constructor_uses_given_values():
    """Before the dataclass, developers/maintainer/tags were hard-coded and ignored."""
    app = Application(name="X", version="1", description="d", developers=["Solo"], maintainer="Solo")
    assert app.developers == ["Solo"]
    assert app.maintainer == "Solo"
    assert app.tags == []


def test_dataclass_features():
    a = Application(name="X", version="1", description="d")
    b = Application(name="X", version="1", description="d")
    assert a == b                              # __eq__ is generated
    assert "Application(name='X'" in repr(a)   # __repr__ is generated
    a.developers.append("Neu")
    assert b.developers == []                  # default_factory: every object gets its own list


def test_app_object():
    assert APP.name == "Tankfinder"
    assert "Paul Thurner" in APP.developers