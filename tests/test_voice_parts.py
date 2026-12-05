import numpy as np

from ovos_skill_karaoke.dsp import midi_hz, yin_f0
from ovos_skill_karaoke.nuclei import find_syllables
from ovos_skill_karaoke.singer import Singer, choose_key, mouth, tts_text
from ovos_skill_karaoke.song import load


def test_finds_the_syllables(speak):
    x, sr = speak("bicycle")             # three vowel groups: i, y, e
    sy = find_syllables(x, sr, 3)
    centres = [(s.nucleus[0] + s.nucleus[1]) / 2 / sr for s in sy]
    # vowels at 0.05 + k*0.21 + 0.05 .. +0.21
    for k, c in enumerate(centres):
        assert 0.1 + k * 0.21 - 0.03 < c < 0.26 + k * 0.21 + 0.03


def test_word_text_for_another_language():
    assert tts_text("won't", "da", "en") == "wont"
    assert tts_text("It", "da", "en") == "it"
    assert tts_text("It", "en", "en") == "It"


def test_key_suits_the_voice(kar):
    s = load(kar("daisy_bell"))
    t, o = choose_key(s, 110.0)               # a low voice
    assert -6 <= t <= 6 and o <= -1


def test_mouth():
    assert mouth("you") == "2" and mouth("Dai") == "0"


def test_sings_in_tune(kar, speak):
    s = load(kar("hey_emkay"))
    vocal, visemes, (t, o) = Singer(speak, "en").sing(s, 24000)
    shift = t + 12 * o
    f0, hop, _ = yin_f0(vocal, 24000)
    hits = total = 0
    for syl in s.syllables:
        for n in syl.notes:
            if n.end - n.start < 0.3:
                continue
            seg = f0[int((n.start + 0.08) * 24000 / hop): int((n.end - 0.08) * 24000 / hop)]
            seg = seg[seg > 0]
            total += 1
            if len(seg) and abs(12 * np.log2(np.median(seg) / midi_hz(n.pitch + shift))) < 0.5:
                hits += 1
    assert total > 10 and hits / total > 0.9
    assert visemes and all(visemes[i][1] <= visemes[i + 1][1] for i in range(len(visemes) - 1))


def test_talked_lines_keep_the_voice_and_start_on_time(kar, speak):
    """A talked line is said whole, starting on its first note, in the voice's
    own tone (150 Hz for the stand-in voice) - and the choir adds voices."""
    song = load(kar("get_an_emkay"))
    singer = Singer(speak, "en")
    sr = 22050
    vocal, _, _ = singer.sing(song, sr)
    first = song.lines[0][0].notes[0].start
    count_in = song.spoken[0][0] + 2.5                                 # "One, two, three, four!"
    assert np.abs(vocal[int(count_in * sr): int((first - 0.1) * sr)]).max() < 0.01   # nothing before it
    seg = vocal[int(first * sr): int((first + 1.0) * sr)]
    f0, _, _ = yin_f0(seg, sr)
    assert abs(np.median(f0[f0 > 0]) - 150) < 10                         # its own tone
    hook = next(ln for ln in song.lines if any(a - 0.05 <= ln[0].time < b for a, b in song.choir))
    song.choir = []
    alone, _, _ = singer.sing(song, sr)
    a, b = int(hook[0].time * sr), int((hook[0].time + 1.0) * sr)
    assert np.std(vocal[a:b] - alone[a:b]) > 0.01                        # the choir sings too


def test_every_song_is_talked_unless_set_to_sing(kar, speak, tmp_path):
    """By default the words are said in time (every line), in the voice's own
    tone; voice_style "sing" sings them on the melody - each kept apart."""
    from ovos_skill_karaoke import stage
    data = kar("hey_emkay")
    talked = stage.prepare(data, "sing", tmp_path, Singer(speak, "en"), voice_id="v")
    sung = stage.prepare(data, "sing", tmp_path, Singer(speak, "en"), voice_id="v", talk=False)
    assert talked.vocal != sung.vocal
    assert talked.song.talk and not sung.song.talk


def test_clarify_brings_out_a_muffled_voice_only():
    """A voice with little 1-4 kHz gets it brought out; a clear one is left alone."""
    from ovos_skill_karaoke.dsp import clarify
    sr = 22050
    t = np.arange(sr * 2) / sr
    muffled = np.sin(2 * np.pi * 150 * t) + 0.02 * np.sin(2 * np.pi * 2000 * t)
    clear = np.sin(2 * np.pi * 150 * t) + 0.6 * np.sin(2 * np.pi * 2000 * t)
    y, boost = clarify(muffled, sr)
    assert boost > 2
    spec = np.abs(np.fft.rfft(y))
    assert spec[4000] / spec[300] > 2 * (0.02 / 1.0)        # 2 kHz bin up, 150 Hz bin kept
    same, none = clarify(clear, sr)
    assert none == 1.0 and np.array_equal(same, clear)
