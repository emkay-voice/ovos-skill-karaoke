import io

import mido

from ovos_skill_karaoke.song import kar_words_track, load


def test_shipped_songs_read(kar):
    for name in ("daisy_bell", "hey_emkay", "jingle_bells", "emkay_rock", "goodnight_emkay",
                 "offline_island", "hey_emkay.da", "hey_emkay.eu", "jerusalem", "frere_jacques",
                 "frere_jacques.da", "frere_jacques.eu", "happy_birthday", "twinkle", "silent_night"):
        s = load(kar(name))
        assert s.title and s.language == (name.split(".")[1] if "." in name else "en")
        assert s.melody_track == 2                    # found, not told
        assert len(s.syllables) > 20
        assert all(syl.notes for syl in s.syllables)  # every syllable has its note


def test_words_and_lines(kar):
    s = load(kar("daisy_bell"))
    first = s.lines[0]
    assert [x.text for x in first[:2]] == ["Dai", "sy"]
    assert first[0].word_start and not first[1].word_start
    assert first[0].verse_start and first[0].line_start
    assert len(s.lines) == 6          # the long last line is broken in two


def test_written_chords_and_poem_lines(kar):
    s = load(kar("jerusalem"))          # chords as markers; Blake's lines kept
    assert [c.name for c in s.chords][:4] == ["D", "G", "A7", "D"]
    assert " ".join("".join(x.text for x in w) for w in s.words(s.lines[2])) == \
        "And was the Holy Lamb of God"


def test_chords_found_from_the_band(kar):
    s = load(kar("jingle_bells"))
    assert [c.name for c in s.chords] == ["G", "C", "G", "A7", "D7", "G", "C", "G", "D7", "G"]
    s = load(kar("goodnight_emkay"))     # 6/8, a music box doubling the melody
    assert [c.name for c in s.chords][:4] == ["F", "C", "Bb", "F"]


def test_a_foreign_kar_file():
    """A .kar as other programs write it: lyrics with '/' and '\\', the melody
    on another track than ours, a tied note (melisma) and cp1252 text."""
    mid = mido.MidiFile(ticks_per_beat=96)
    t0 = mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=600000, time=0)])
    band = mido.MidiTrack([mido.Message("program_change", program=0, channel=1)])
    for _ in range(8):
        for p in (48, 52, 55):
            band.append(mido.Message("note_on", note=p, velocity=60, channel=1, time=0))
        band.append(mido.Message("note_off", note=48, channel=1, time=96))
        band.append(mido.Message("note_off", note=52, channel=1, time=0))
        band.append(mido.Message("note_off", note=55, channel=1, time=0))
    melody = mido.MidiTrack()
    words = [(0, "\\Hej"), (96, " med"), (192, " dig,"), (288, "/Fø"), (384, "dsels"), (480, "dag"),
             (576, " i"), (672, " dag")]
    for i, p in enumerate([60, 62, 64, 65, 67, 69, 71, 72]):
        melody.append(mido.Message("note_on", note=p, velocity=90, time=0 if i == 0 else 0))
        melody.append(mido.Message("note_off", note=p, time=96))
    lyr = mido.MidiTrack([mido.MetaMessage("text", text="@TFødselsdag".encode("cp1252").decode("latin-1"))])
    last = 0
    for t, w in words:
        lyr.append(mido.MetaMessage("text", text=w.encode("cp1252").decode("latin-1"), time=t - last))
        last = t
    mid.tracks += [t0, lyr, band, melody]
    buf = io.BytesIO()
    mid.save(file=buf)
    s = load(buf.getvalue())
    assert s.title == "Fødselsdag"
    assert s.melody_track == 3
    assert [x.text for x in s.lines[1]] == ["Fø", "dsels", "dag", "i", "dag"]
    assert [x.word_start for x in s.lines[1]] == [True, False, False, True, True]
    assert s.syllables[0].notes[0].pitch == 60
    assert s.chords and s.chords[0].name == "C"


def test_words_track_round_trip():
    tr = kar_words_track([(0, "Dai", True, True, True), (10, "sy", False, False, False),
                          (20, "give", True, True, False)], "Daisy", "en")
    texts = [m.text for m in tr if m.type == "text"]
    assert texts[:4] == ["@KMIDI KARAOKE FILE", "@V0100", "@LEN", "@TDaisy"]
    assert texts[4:] == ["\\Dai", "sy", "/give"]


def test_lyrics_without_line_breaks_get_lines():
    """MIDI lyric events (FF 05) with words but no line breaks, and the title
    only as a track's name: lines are made at sentences and long commas."""
    mid = mido.MidiFile(ticks_per_beat=96)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("track_name", name="")]))
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("track_name", name="A Long Song")]))
    words = ("one two three four five six seven, eight nine ten eleven. "
             "twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty").split()
    mel = mido.MidiTrack()
    for w in words:
        mel.append(mido.MetaMessage("lyrics", text=w + " ", time=0))
        mel.append(mido.Message("note_on", note=60, velocity=80, time=0))
        mel.append(mido.Message("note_off", note=60, time=96))
    mid.tracks.append(mel)
    buf = io.BytesIO()
    mid.save(file=buf)
    s = load(buf.getvalue())
    assert s.title == "A Long Song"
    lines = [[x.text for x in ln] for ln in s.lines]
    assert lines[0] == ["one", "two", "three", "four", "five", "six", "seven,"]
    assert lines[1][-1] == "eleven."
    assert all(len(ln) <= 12 for ln in lines)


def test_spoken_lines_and_the_band_coming_in(kar):
    """Emkay's Swing: lines said, not sung, at their bars; drums, then bass,
    then the whole band."""
    s = load(kar("emkay_swing"))
    assert [round(t) for t, _ in s.spoken][:3] == [0, 10, 19]
    assert s.spoken[0][1].startswith("Okay")
    first_sung = s.syllables[0].time
    bar = 4 * 60 / 140
    assert 16 * bar <= first_sung < 16.5 * bar          # bar 16 (after a rest)
    starts = {}
    for i, tr in enumerate(s.midi.tracks):
        name = next((m.name for m in tr if m.type == "track_name"), "")
        t, first = 0, None
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity and first is None:
                first = t
        if first is not None:
            starts[name] = first / s.midi.ticks_per_beat / 4      # in bars
    assert round(starts["Drums"]) == 4 and round(starts["Bass"]) == 9 and round(starts["Trumpets"]) == 14
    assert all(x.notes for x in s.syllables)


def test_the_tango(kar):
    """Emkay's Tango: a line said in the break after verse 3, a screen line
    per w: line, the bandoneon starting alone, in every language."""
    from pathlib import Path
    s = load(kar("emkay_tango"))
    assert len(s.spoken) == 2 and "nobody talks like me" in s.spoken[1][1]
    assert " ".join(x.text for x in s.lines[0]) == "It all be gan with My croft so long a go"
    assert all(x.notes for x in s.syllables)
    langs = sorted(p.name.split(".")[1] for p in (Path(__file__).parents[1] / "songs").glob("emkay_tango.*.kar"))
    assert langs == ["ca", "da", "de", "es", "eu", "fr", "gl", "it", "nl", "pt"]


def test_get_an_emkay_is_talked_with_a_choir(kar):
    """Get an Emkay: every line is talked (not sung), the hooks by a choir,
    and the band has a written-out guitar solo."""
    song = load(kar("get_an_emkay"))
    assert song.talk and song.talk[0][0] == 0
    assert all(any(a - 0.05 <= ln[0].time < b for a, b in song.talk) for ln in song.lines)
    assert len(song.choir) == 4
    hooks = [" ".join(s.text for s in ln) for ln in song.lines if any(a - 0.05 <= ln[0].time < b for a, b in song.choir)]
    assert "Get an Em kay" in hooks and "to night" in hooks
    assert any(m.name == "Lead guitar" for tr in song.midi.tracks for m in tr if m.type == "track_name")
