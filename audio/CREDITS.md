# Lacuna soundtrack

'Memories Of Stone' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au

The orchestral cue is a continuous excerpt from [Scott Buckley's recording](https://www.scottbuckley.com.au/library/memories-of-stone/) under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The edit starts about 4m 48s into the track. The mix lowers its level, fades the ends and layers the following five recorded sounds underneath. The musical performance and tempo are unchanged.

Each Freesound page below identifies its recording as [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The sound mix uses excerpts of their high-quality MP3s with filtering, level changes and fades.

| Recording | Recordist | Place in the film |
| --- | --- | --- |
| [cave dripping water](https://freesound.org/people/mentos987/sounds/818888/) | mentos987 | The opening and closing drops are two different sections of this cave recording. |
| [Water dripping after the rain](https://freesound.org/people/xkeril/sounds/628404/) | xkeril | Natural courtyard reflections run throughout the hall. |
| [water lake waves light gentle lap at boats on beach.flac](https://freesound.org/people/kyles/sounds/637945/) | kyles | Water rises in the mix by the skiff and recedes near the fountain. |
| [ship_creak.mp3](https://freesound.org/people/Walter_Odington/sounds/31574/) | Walter_Odington | This edited wood and wave recording accompanies the skiff from 7.68 to 12.53 seconds. |
| [small water fountain 2](https://freesound.org/people/Juno24/sounds/683330/) | Juno24 | Splashing over stone builds from 11.5 seconds, peaks as the camera approaches the sculpture and fades away by 33.5 seconds. |

## Sharing the film

Keep the music credit with the video. The short text in [credit.txt](credit.txt) is ready to copy into the description. [Scott Buckley's attribution guidance](https://www.scottbuckley.com.au/library/using-this-music/) specifically asks for the credit in the video description for YouTube uploads.

## Rebuilding the mix

Run `audio/mix.sh` from the repository root with FFmpeg and ffprobe installed. The included [clips](clips/) are MP3 excerpts copied from the original files without re-encoding. An optional `audio/clips.sh` downloads the six originals, verifies SHA-256 checksums and extracts the clips again. A new copy of a recording published by its author may have a different checksum.

The 24-bit stereo master contains 1,920,000 samples per channel at 48 kHz, exactly 40 seconds. FFmpeg 7.1.5 measured −16.4 LUFS integrated, 10.2 LU loudness range and −1.5 dBTP. A 256 kb/s AAC test encode also measured −1.5 dBTP.
