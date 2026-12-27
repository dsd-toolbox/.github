<img src="https://raw.githubusercontent.com/dsd-toolbox/dsd-toolbox/main/docs/assets/icon-256.png" alt="" width="96">

# DSD Toolbox

Free tools to play Super Audio CD images (ISO files) and to convert DSD audio. This page is a
short summary; the full guide is in [dsd-toolbox/dsd-toolbox](https://github.com/dsd-toolbox/dsd-toolbox).

## Quick start

**To play your SACD images, use one tool: [sacdfs](https://github.com/dsd-toolbox/sacdfs#quick-start).**
It runs on a NAS, Linux, Windows and macOS. It shows each ISO file as a folder of DSF and WAV
tracks, with tags, without extracting or changing the images. See the
[full guide and quick-start table](https://github.com/dsd-toolbox/dsd-toolbox#quick-start) to
pick a tool for another task.

## Projects

### For listeners

| Project | What it does |
|---|---|
| [sacdfs](https://github.com/dsd-toolbox/sacdfs) | Shows SACD images as folders of DSF and WAV tracks, with tags, without extracting them (NAS, Linux, Windows, macOS). Optional `--upsample` for stereo DSD128, DSD256 and DSD512 |
| [dsd2pcm-rs](https://github.com/dsd-toolbox/dsd2pcm-rs) | Converts 44.1 kHz-family DSD64, DSD128 and DSD256 files (DSF, DFF) to 24-bit or 32-bit float PCM. Command line tool, Rust library and C library |
| [dsd-upsample-rs](https://github.com/dsd-toolbox/dsd-upsample-rs) | Converts DSF, DFF, WAV and FLAC files to DSD128, DSD256, DSD512 or DSD1024 (and PCM to DSD64). Command line tool, Rust library and C library |
| [dsdbox](https://github.com/dsd-toolbox/dsdbox) | In development, no release yet. Desktop app, terminal app and command line tool to copy SACD discs and convert DSD audio; it is to replace pysacd |

### For developers

| Project | What it does |
|---|---|
| [scarletbook-rs](https://github.com/dsd-toolbox/scarletbook-rs) | Clean-room Rust and C library that reads SACD images, decodes DST, and lays out DSF and DSDIFF files. Written only from sacd-spec |
| [audioproof](https://github.com/dsd-toolbox/audioproof) | Rust library and command line tool that checks the audio quality of DSD and PCM converters in CI. Its name was dsd-measure until December 2026 |
| [sacd-spec](https://github.com/dsd-toolbox/sacd-spec) | Clean-room specification of the SACD disc format, with a conformance corpus of test images and expected results |
| [pysacd](https://github.com/dsd-toolbox/pysacd) | Extracts and converts SACD images (and PS3 SACD Ripper servers) to DSF, DFF, WAV or FLAC from Python, and includes `pysacd-extract`. In maintenance: fixes only; dsdbox is to replace it |

`scarletbook-rs` is written only from `sacd-spec`, so that the permissively licensed library is
not derived from GPL code. If you contribute to `sacd-spec` or `scarletbook-rs`, work from
`sacd-spec` only and do not read the other DSD Toolbox repositories
([clean room rules](https://github.com/dsd-toolbox/dsd-toolbox/blob/main/docs/clean-room.md) and
[scarletbook-rs CLEANROOM.md](https://github.com/dsd-toolbox/scarletbook-rs/blob/main/CLEANROOM.md)).

### Related

[chiltuipa](https://github.com/chiltuipa/chiltuipa) is a music player for the terminal, by the same people. Its automated
checks measure the sound with audioproof.

### Retired

These repositories are archived and receive no further updates.

| Project | What it was | What to use today |
|---|---|---|
| [beets-pysacd](https://github.com/dsd-toolbox/beets-pysacd) | Imported SACD images into a beets music library, with MusicBrainz matching | Nothing replaces beets import. For playback with tags, `sacdfs` can look up tags with MusicBrainz |
| [dsdup-gst](https://github.com/dsd-toolbox/dsdup-gst) | GStreamer elements (`dsdupsample`, `dsdfilesrc`, `dsfsink`) for `dsd-upsample` | Nothing replaces the GStreamer plug-in. Use `dsd-upsample-rs` directly |
| [ffmpeg-dsf](https://github.com/dsd-toolbox/ffmpeg-dsf) | FFmpeg patches for a `libdsdupsample` encoder and a DSF muxer and demuxer | Nothing replaces the FFmpeg patches. Use `dsd-upsample-rs` directly |
| [dsdup-recipes](https://github.com/dsd-toolbox/dsdup-recipes) | Install recipes for `dsd-upsample` (Homebrew, Scoop, winget, RPM) | Nothing replaces the separate recipes repository. Use the release archives or `cargo install dsd-upsample-cli` from `dsd-upsample-rs` |

Questions and ideas: [Discussions](https://github.com/dsd-toolbox/dsd-toolbox/discussions).
Latest releases: [DSD Toolbox project table](https://github.com/dsd-toolbox/dsd-toolbox#projects).

## How we work

- **Measured automatically.** Converters are checked with
  [audioproof](https://github.com/dsd-toolbox/audioproof), a Rust library and command line tool
  for continuous integration.
- **Tested before release.** Releases follow a written release test plan.
- **Security.** Report vulnerabilities privately through the Security tab of the repository
  concerned ([security policy](https://github.com/dsd-toolbox/dsd-toolbox/blob/main/SECURITY.md)).

## Licence and citing

Code is under each project's own licence. Documentation and published measurement data are
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse them freely, with attribution.
Each repository has a citation file; use GitHub's "Cite this repository".
