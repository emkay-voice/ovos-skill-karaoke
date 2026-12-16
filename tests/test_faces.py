"""The face sings along: singing at the start, enjoying the band, proud at the end."""
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import ovos_skill_karaoke as sk

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_skill import sent, skill  # noqa: E402,F401 – the fixture


def faces(skill):
    return [d["name"] for d in sent(skill, sk.FACE)]


def syl(t, end=None):
    return SimpleNamespace(time=t, notes=[SimpleNamespace(end=end if end is not None else t + 0.5)])


def test_instrumental_parts_are_the_long_gaps():
    lines = [[syl(1.0), syl(2.0, 3.0)], [syl(4.0)], [syl(20.0)], [syl(21.0)]]
    # 4.5 -> 20.0 is the band alone; 3.0 -> 4.0 is just a breath
    assert sk.instrumentals(lines) == [5.5]
    assert sk.instrumentals([[SimpleNamespace(time=1.0, notes=[])], [syl(12.0)]]) == [2.0]
    assert sk.instrumentals([]) == []


def test_a_song_starts_singing_and_ends_proud(skill, monkeypatch):
    skill.handle_sing(MagicMock(data={"song": "the disco song"}))
    time.sleep(0.4)
    assert faces(skill)[0] == "singing"
    assert all(2 <= d["seconds"] <= 4 for d in sent(skill, sk.FACE))
    run = skill._run
    skill._finish(run, "sing")
    assert faces(skill)[-1] == "proud"


def test_karaoke_doesnt_pretend_to_sing(skill):
    skill.handle_karaoke(MagicMock(data={"song": "the disco song"}))
    time.sleep(0.4)
    assert "singing" not in faces(skill)


def test_stopping_has_no_proud(skill):
    skill.handle_sing(MagicMock(data={"song": "the disco song"}))
    time.sleep(0.2)
    skill.stop()
    assert "proud" not in faces(skill)


def test_sing_it_again_laughs_and_sings_the_same_song(skill):
    skill.handle_sing(MagicMock(data={"song": "the disco song"}))
    first = skill._last_song
    skill.stop()
    skill.bus.emit.reset_mock()
    skill.handle_again(MagicMock(data={}))
    assert faces(skill)[0] == "laughing"
    assert skill._last_song == first


def test_sing_it_again_with_nothing_sung_yet_sings_something(skill):
    skill.handle_again(MagicMock(data={}))
    assert faces(skill)[0] == "laughing" and skill._last_song is not None
