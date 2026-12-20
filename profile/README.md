<img src="https://raw.githubusercontent.com/dsd-toolbox/dsd-toolbox/main/docs/assets/icon-256.png" alt="" width="96">

# DSD Toolbox

Open tools for Super Audio CD disc images and DSD audio: two apps to copy, convert, upsample and
play DSD, plus the libraries and measurement toolkit behind them.

## Projects

### Apps

| Project | What it does |
|---|---|
| [dsdbox](https://github.com/dsd-toolbox/dsdbox) | The toolbox's one app: desktop app, terminal app and CLI (no GitHub release yet, no CLI subcommands yet). Copies SACD images to DSF or DFF (`scarletbook`), converts DSD64 (DSF, DFF) to PCM (`dsd2pcm`), upsamples DSD or PCM (`dsd-upsample`), and analyses DSD files for levels, dynamic range, bands and spectrum (`dsd-measure`, written as `.analysis.json`). The source on `main` also has PS3 network copy and MusicBrainz lookup. Converter measurement is not yet in the app; the full measurement toolkit stays [dsd-measure](https://github.com/dsd-toolbox/dsd-measure). Takes over [pysacd](https://github.com/dsd-toolbox/pysacd)'s role over time. |
| [dsdamp](https://github.com/dsd-toolbox/dsdAmp) | DSD and PCM music player with a classic skinned window, a terminal UI and a CLI. Native DSD output (tested on simulated devices only so far) and network outputs (Sonos, Cast, AirPlay 1 and the dsdamp network endpoint). First beta: [0.1.0-beta.1](https://github.com/dsd-toolbox/dsdAmp/releases/tag/v0.1.0-beta.1) (pre-release). Linux has Flatpak, RPM and deb; Windows has an unsigned MSI and zip. The skinned window ships in the Flatpak only, until beta.2. |

### Libraries and tools

| Project | What it does |
|---|---|
| [sacdfs](https://github.com/dsd-toolbox/sacdfs) | Plays SACD images as DSF and WAV tracks in any player, without extracting them (Linux, NAS, Windows, macOS). Optional DSD128 and DSD256 view since 0.10.0 (Linux x86-64, stereo, DSF). |
| [pysacd](https://github.com/dsd-toolbox/pysacd) | Extracts and converts SACD images to DSF, DSDIFF, FLAC or WAV, from the command line or Python. Still active; dsdbox takes over its role over time (pysacd is planned to become a thin Python package over `dsdbox extract`). |
| [dsd2pcm‑rs](https://github.com/dsd-toolbox/dsd2pcm-rs) | Rust and C library and CLI: DSD to PCM, and DSF, DFF and WAV files |
| [dsd‑measure](https://github.com/dsd-toolbox/dsd-measure) | Full measurement toolkit for DSD and PCM converters, with one readable report |
| [dsd‑upsample‑rs](https://github.com/dsd-toolbox/dsd-upsample-rs) | Converts DSF, DFF, WAV and FLAC files to DSD128 or DSD256, and PCM to DSD64 (Linux x86_64 library and command line; other systems follow) |

### Archived

These repositories are archived (public and read-only).

- [beets-pysacd](https://github.com/dsd-toolbox/beets-pysacd): imports SACD images into a beets music library, with MusicBrainz matching (archived)
- [dsdup-gst](https://github.com/dsd-toolbox/dsdup-gst): GStreamer plug-in for dsd-upsample (archived)
- [dsdup-recipes](https://github.com/dsd-toolbox/dsdup-recipes): install recipes for dsd-upsample (archived)
- [ffmpeg-dsf](https://github.com/dsd-toolbox/ffmpeg-dsf): FFmpeg patches for DSD upconversion (archived)

### The clean room

| Project | What it does |
|---|---|
| [sacd‑spec](https://github.com/aclater/sacd-spec) | Specification of the SACD disc format, written without reading other implementations' code, with a test corpus |
| [scarletbook‑rs](https://github.com/aclater/scarletbook-rs) | Rust and C library that reads SACD images and decodes DST, written from sacd-spec only |

These two are part of DSD Toolbox but live under the aclater account by design, kept apart, so that the permissively licensed library is
not derived from GPL code. If you contribute to them, please work from sacd-spec only and don't
read the other DSD Toolbox repositories
([how the clean room works](https://github.com/aclater/scarletbook-rs/blob/main/CLEANROOM.md)).

Where to start, how the projects fit together, and every release:
[DSD Toolbox](https://github.com/dsd-toolbox/dsd-toolbox). Questions and ideas:
[Discussions](https://github.com/dsd-toolbox/dsd-toolbox/discussions).

## How we work

- **Measured, not claimed.** We check audio quality with
  [dsd-measure](https://github.com/dsd-toolbox/dsd-measure), our measurement toolkit; its
  methodology is open, and we encourage other projects to use it.
- **Tested before release.** Releases follow a written release test plan.
- **Security.** Report vulnerabilities privately through the Security tab of the repository
  concerned.

## Licence and citing

Code is under each project's own licence. Documentation and published measurement data are
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse them freely, with attribution.
Each repository has a citation file; use GitHub's "Cite this repository".
