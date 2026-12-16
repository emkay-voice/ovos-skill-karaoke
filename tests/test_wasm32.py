"""On Pyodide (wasm32) numpy's default integers are 32 bits: an index times a
sample rate overflowed, and the whole voice came back as a few seconds cut and
repeated every 11 seconds ("Okay... okay" over and over, and no song)."""
from pathlib import Path

import numpy as np

from ovos_skill_karaoke import singer as S
from ovos_skill_karaoke import song as SONG
from ovos_skill_karaoke import stage

ROOT = Path(__file__).resolve().parent.parent


def test_the_voice_lasts_the_whole_song_with_32_bit_integers(monkeypatch):
    real = np.arange

    def arange32(*args, **kwargs):          # what wasm32 numpy does by default
        kwargs.setdefault("dtype", np.int32)
        return real(*args, **kwargs)

    class NP:                               # numpy, with 32-bit aranges
        def __getattr__(self, name):
            return arange32 if name == "arange" else getattr(np, name)

    monkeypatch.setattr(S, "np", NP())

    def speak(text):
        sr = 16000                          # Piper's "low" voices; the song is made at 24 kHz
        t = np.arange(int(sr * (0.25 + 0.07 * len(text)))) / sr
        return 0.4 * np.sin(2 * np.pi * 150 * t), sr

    song = SONG.load((ROOT / "songs" / "emkay_swing.kar").read_bytes())
    song.talk = [(0.0, song.length + 60.0)]
    vocal, _, _ = S.Singer(speak, "en").sing(song, stage.SR)
    half = stage.SR // 2
    heard = [np.sqrt(np.mean(vocal[i:i + half] ** 2)) > 0.02 for i in range(0, len(vocal), half)]
    # from the first sung line (27.9 s) to 60 s Emkay is (nearly) always singing
    window = heard[int(28 * 2):int(60 * 2)]
    assert sum(window) / len(window) > 0.8
