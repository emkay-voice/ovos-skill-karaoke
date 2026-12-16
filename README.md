# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-karaoke/main/icon.png' card_color='#ffcc33' width='50' height='50' style='vertical-align:bottom'/> Karaoke

Your OVOS performs songs with a band behind it, in its own voice: it says
the words in time with the music, so you can understand every word - or,
if you set it to, sings them, autotuned onto the melody. Or it plays the
band and you sing: karaoke, with the words, the chords and the melody on the
screen.

Songs are ordinary MIDI-karaoke files (`.kar`). A few come with the skill,
more are in the online songbook, and your own `.kar` files are welcome.
Everything is made on the device. The voice is the device's own TTS, put in
time with the band (or sung) in Python. The band is [ovos-phal-plugin-midi](https://github.com/emkay-voice/ovos-phal-plugin-midi),
the device's MIDI instrument, which comes with the skill. Nothing is sent
anywhere, and it works on any [OpenVoiceOS](https://openvoiceos.org): a
Mark II, a Raspberry Pi, a PC, Docker, or [Emkay](https://github.com/emkay-voice/emkay)
in a browser, where it was made.

[![Build](https://github.com/emkay-voice/ovos-skill-karaoke/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-karaoke/actions/workflows/publish.yml)
[![PyPI version](https://img.shields.io/pypi/v/ovos-skill-karaoke.svg)](https://pypi.org/project/ovos-skill-karaoke/)

## Said in time, or sung

A TTS voice singing a melody is fun, but the words get hard to make out. So
by default every song is *said in time*: each line is spoken whole, in the
voice's normal tone, starting on its beat and fitted to end with its last
note - in every language, and your own `.kar` files too. In the control
panel (*How it performs the song*) it can be set to sing the melody instead,
autotuned (`"voice_style": "sing"` in settings.json). A song can also say
only some of its bars and sing the rest (`%%talk` in its source, see
DEVELOPMENT.md).

## Usage
```
"sing Daisy Bell"                   the device performs it
"karaoke Jingle Bells"              you sing
"start karaoke"
"what songs can you sing"
"find a song about christmas"       by title, kind or words of the song
"can you sing a song?"              it's shy - say "come on"
"sing it again" / "encore"          the last song once more
"stop"

"syng Hej Emkay"                    (Danish)
"find en sang om sommer"
"kan du synge en sang?"
```

It speaks every language Emkay does: English, Danish, German, Spanish,
French, Italian, Dutch, Portuguese (Portugal and Brazil), Catalan, Basque,
Galician, Swedish and Norwegian Bokmål. (The songs themselves are not in Swedish
or Norwegian yet, so those languages sing the English versions.)

Asked to sing just *a* song, it is a little shy at first - "Oh no, you'll
just laugh at me" - until you encourage it. Then it gives in with *Emkay's
Swing*: "Okay... okay, I'll sing. But first... we need some drums!" The drums
start. "Yeah! That's good. Now just a little bit of bass..." The bass comes
in. "Ohhh, listen to that swing! And now... the whole orchestra!" BAM, the
big band, and it sings. Afterwards: "thank you for listening" or "now you
try", lines from Mycroft's own singing skill, which the Mark 1 demo used to
sing every two minutes. (In a language with no Emkay's Swing it says, as
Mycroft did, "I'm a bit nervous about my voice, but here goes nothing".)

The first time a song is asked for, it takes a few seconds to get ready (the
device says it is warming up its voice); after that it starts at once.

## The songs

| Song | | |
|---|---|---|
| Daisy Bell (Bicycle Built for Two) | waltz | ships with the skill |
| Emkay's Swing | swing (big band) | ships with the skill, in 11 languages |
| Emkay's Tango | tango | ships with the skill, in 11 languages |
| Hey Emkay | disco | ships with the skill, in 11 languages |
| Goodnight from Emkay | lullaby | ships with the skill |
| Jerusalem | hymn | ships with the skill |
| Are You Sleeping (Frère Jacques) | round | ships with the skill, in 12 languages |
| Happy Birthday | waltz | ships with the skill |
| Twinkle, Twinkle, Little Star | nursery | ships with the skill |
| Silent Night | lullaby | online songbook |
| Emkay Rock | rock'n'roll | online songbook |
| Get an Emkay | heavy rock, with a guitar solo | online songbook, in 11 languages |
| Offline Island | reggae | online songbook |
| Jingle Bells | sleigh ride | online songbook |

*Daisy Bell* (Harry Dacre, 1892) was the first song a computer ever sang -
an IBM 7094 in 1961, the song HAL sings in *2001: A Space Odyssey*. *Jingle
Bells* is James Lord Pierpont's (1857). *Jerusalem* - Blake's "And did those
feet in ancient time", set by Hubert Parry in 1916 - is a nod to Mycroft:
its singing skill, which the Mark 1 demo played every two minutes, sang it;
the melody is taken from Curwen's first edition of 1916
([IMSLP #28456](https://imslp.org/wiki/Jerusalem_(Parry,_Charles_Hubert_Hastings))).
*Frère Jacques* (sung as a round: a flute starts it again two bars later),
*Happy Birthday*, *Twinkle, Twinkle* and *Silent Night* are old enough to be
free everywhere. All of these are in the public domain; the
Emkay songs are new, written for this songbook. All arrangements are the
songbook's own and free to use (CC0).

*Get an Emkay* is a nod to Gasolin', the Danish band that sang rock in
English: a new song (none of theirs, words or melody). It is always said, never sung: the
device says the words in its own normal voice, each line starting on its
beat, with a choir of four of its own voices on "Get an Emkay ... tonight!",
over heavy rock - busy drums and bass carrying it, a guitar running up and
down the scale, a guitar solo and an ending that won't end. It is in all
the languages Emkay speaks ("Få en Emkay", "Hol ein Emkay", "Prends un
Emkay", ...), each a rewrite as silly as the English, not a translation.

### In other languages

A song can come in several languages - `hey_emkay.kar`, `hey_emkay.da.kar`,
... - and they count as one song: the device sings the version in its own
language, or English when there is none. *Hey Emkay* is in English, Danish,
German, Spanish, French, Italian, Dutch, Portuguese, Catalan, Basque and
Galician - the languages Emkay speaks - and so are *Emkay's Swing* and
*Emkay's Tango*, spoken lines included. The tango is Emkay's own story, from
Mycroft to OpenVoiceOS, and a night in the kitchen: a tango with the robot
vacuum, a hot date with the toaster, the hairdryer in its hair - "nobody
talks like me!" They are singable rewrites rather than translations
(same melody, a syllable per note); corrections from native speakers are
very welcome.

### Your own songs

Put `.kar` (or `.mid` with lyrics) files in the skill's `songs` folder:

```
~/.local/share/mycroft/filesystem/skills/ovos-skill-karaoke.emkay-voice/songs/
```

or add folders to the `song_folders` setting. They are found by their title
(the `@T` line of a .kar file, else the file name), and your own come first.
Any karaoke file works: the skill finds the lyrics, works out which track is
the melody (a .kar file doesn't say) and which chords the band plays (or
reads them from marker events, as the songbook's own files have them).

Please only use files you are allowed to use. Most `.kar` files on the
internet are of songs still under copyright, which is why none of those are
in the songbook.

### The online songbook

[`songbook/`](https://github.com/emkay-voice/ovos-skill-karaoke/blob/main/songbook/) in this repository: `index.json` lists the songs,
each a `.kar` file. The skill fetches the list when a song isn't on the
device, and keeps a song once it has been sung. Another songbook can be set
with `songbook_url`; an empty one keeps the skill offline.

The songbook's sources are the ABC files in [`tools/songs/`](https://github.com/emkay-voice/ovos-skill-karaoke/blob/main/tools/songs/)
(melody, chords and lyrics), arranged into `.kar` files by
`tools/arrange.py` - see [DEVELOPMENT.md](https://github.com/emkay-voice/ovos-skill-karaoke/blob/main/DEVELOPMENT.md) to add a song.

## How it sings

1. Every word of the lyrics is spoken on its own by the device's TTS - asked
   from ovos-audio over the bus (`speak:b64_audio`), or, where nothing
   answers that (Emkay), with the TTS plugin loaded in the skill. Spoken
   alone, a word's borders are certain whatever TTS it is, and it comes out
   clearly, as a singer would say it.
2. The syllables are found in the sound itself: a vowel is loud, voiced and
   has its energy where vowels do, so there is a hump for each one.
3. Each syllable goes on its notes: the vowel on the beat, the consonants
   just before and after. TD-PSOLA moves the pitch and stretches the
   vowels, with a little glide between notes and a light vibrato on long
   ones. The key is chosen so the melody sits where the voice is happy.
4. The band plays everything but the melody, in that key.

A voice reading another language's lyrics keeps its accent - a Danish voice
singing *Daisy Bell* is charming rather than correct.

## On a screen

- **Karaoke:** the line being sung - chords on top, the melody as a small
  piano roll, the words underneath lighting up as they are sung, the next
  line below. Drawn as SVG on the fly and shown with the stock
  `SYSTEM_ImageFrame` page, so any OVOS GUI shows it.
- **When the device sings:** the face, its mouth moving with the vowels
  (`enclosure.mouth.viseme_list`). The words of each line go on the bus as
  `ovos.karaoke.lyrics` (`title`, `line`, `next`, `mode`), and
  `ovos.karaoke.ended` when the song is over, so a GUI can show them under
  the face - Emkay does. With `sing_screen` set to `lyrics` the words are
  shown as in karaoke instead.
- **The face's expressions**, with [ovos-gui-web](https://github.com/emkay-voice/ovos-gui-web):
  `singing` as it starts to sing, `happy` when the band plays alone between
  two lines, `proud` when a song is over and `laughing` at *"sing it again"*.
  Each is an `ovos.face.expression` message for a few seconds; a GUI without
  faces ignores it.

## From another skill

`ovos.karaoke.sing` with `song` (a title, or nothing for one of its own
choosing) and `mode` (`sing`, the default, or `karaoke`) starts a song as if
it had been asked for – a block in Emkay Blocks uses it.

## The band

The band is [ovos-phal-plugin-midi](https://github.com/emkay-voice/ovos-phal-plugin-midi).
It is installed with the skill and runs in OVOS' PHAL service, so restart
OpenVoiceOS once after installing (Emkay starts it by itself). Until then the
skill says its band isn't ready.

The skill gives it the song's file, and when the device sings, the sung
voice as well, both to start at the same moment. The plugin plays them from
one output, in time with each other, and turns them down while OVOS speaks
or listens. Nothing is rendered first, so a song starts at once. The first
time a song is sung takes longer, because the voice is made first. After
that it is kept.

How it sounds is up to the plugin. Its own synth needs nothing installed.
With [FluidSynth](https://www.fluidsynth.org) and a General MIDI SoundFont it
uses real instrument samples:

```bash
pip install "ovos-phal-plugin-midi[fluidsynth]"
sudo apt install fluidsynth fluid-soundfont-gm
```

It can also play on a real instrument plugged into the device. See the
plugin's README.

## Settings

| setting | default | |
|---|---|---|
| `songbook_url` | this repository's `songbook/` | the online songbook; empty = offline only |
| `song_folders` | `[]` | more folders with your own `.kar` files |
| `sing_screen` | `face` | `face`: the face sings; `lyrics`: show the words |

The settings also have a page in the [control panel](https://github.com/OpenVoiceOS/ovos-control-panel), under Music, in the languages
the skill speaks (`controlpanel.json`).

**Time to think** (`answer_seconds`, 30 seconds): the questions are answered without the
wake word – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening) – but never while the music plays; then the wake word is the way in.

## Install
```bash
pip install ovos-skill-karaoke
```

## Development

See [DEVELOPMENT.md](https://github.com/emkay-voice/ovos-skill-karaoke/blob/main/DEVELOPMENT.md).

## Searching

"find a song about christmas", "do you have a song about the moon", "find a
reggae song": the skill looks through the titles, the tags (`@Itags:` in a
.kar file, `tags` in the songbook) and the words of the songs, shows what it
found as tiles on the screen and asks which one to sing.

## Category
**Entertainment**

## Tags
#karaoke #singing #music #midi #fun

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-karaoke/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
