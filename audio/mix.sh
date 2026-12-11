#!/usr/bin/env bash
# The entire mix uses existing audio recordings. See CREDITS.md for sources.
set -euo pipefail
cd "$(dirname "$0")"
ffmpeg -loglevel error -nostdin -y \
  -i clips/MemoriesOfStone.mp3 -i clips/lake.mp3 -i clips/courtyard.mp3 \
  -i clips/cave.mp3 -i clips/timbers.mp3 -i clips/fountain.mp3 \
  -filter_complex "
    [0:a]atrim=start=1.8:duration=40,asetpts=PTS-STARTPTS,aresample=48000,
         volume=-3.3dB,afade=t=in:d=1.75:curve=qsin,afade=t=out:st=38.6:d=1.4[score];
    [1:a]atrim=start=2:duration=40,asetpts=PTS-STARTPTS,
         highpass=f=70,lowpass=f=8100,
         volume='0.52+0.68*clip((15-t)/2,0,1)+0.4*clip((t-32)/3,0,1)':eval=frame,
         afade=t=in:d=0.65:curve=qsin,afade=t=out:st=36.8:d=3.2[lake];
    [2:a]atrim=start=2:duration=40,asetpts=PTS-STARTPTS,
         highpass=f=92,lowpass=f=9200,volume=9dB,
         afade=t=in:d=0.25,afade=t=out:st=38:d=2[court];
    [3:a]highpass=f=75,asplit=2[dripA][dripB];
    [dripA]atrim=start=5.8:duration=14,asetpts=PTS-STARTPTS,
         volume=16dB,afade=t=in:d=0.35,afade=t=out:st=10:d=4[near];
    [dripB]atrim=start=20:duration=8.5,asetpts=PTS-STARTPTS,
         volume=14dB,afade=t=in:d=3,afade=t=out:st=7:d=1.5,adelay=31500:all=1[far];
    [4:a]atrim=start=1.65:duration=4.85,asetpts=PTS-STARTPTS,aresample=48000,
         highpass=f=105,lowpass=f=4150,volume=-6dB,
         afade=t=in:d=0.62,afade=t=out:st=3.65:d=1.2,adelay=7680:all=1[boat];
    [5:a]atrim=start=2:duration=22,asetpts=PTS-STARTPTS,
         highpass=f=140,lowpass=f=7200,volume=-5dB,
         afade=t=in:d=7.6:curve=hsin,afade=t=out:st=13:d=9:curve=hsin,
         adelay=11500:all=1[fountain];
    [score][lake][court][near][far][boat][fountain]
         amix=inputs=7:normalize=0:duration=first,atrim=end_sample=1920000[final]
  " -map '[final]' -map_metadata -1 -metadata comment="$(cat credit.txt)" \
  -ar 48000 -ac 2 -c:a pcm_s24le mix.tmp.wav
[[ "$(ffprobe -v error -select_streams a:0 -show_entries stream=duration_ts \
      -of default=nw=1:nk=1 mix.tmp.wav)" == 1920000 ]]
mv mix.tmp.wav mix.wav
ffmpeg -hide_banner -nostats -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -15
