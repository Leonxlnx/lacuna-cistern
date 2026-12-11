#!/usr/bin/env bash
# Optional. The short original MP3 extracts are already packaged in clips/.
# To re-create them, obtain byte-identical originals and copy audio frames
# without transcoding. The extra handles keep the edit away from MP3 boundaries.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p clips sources
extract() {
    local file="sources/$1.mp3"
    if [[ ! -s "$file" ]]; then
        curl --fail --location --retry 2 --output "$file" "$5"
    fi
    printf '%s  %s\n' "$4" "$file" | sha256sum --check
    ffmpeg -y -loglevel error -nostdin -ss "$2" -i "$file" -t "$3" \
        -map 0:a:0 -c:a copy -map_metadata -1 "clips/$1.mp3"
}
extract MemoriesOfStone 286 44 1ad908e4c0e0c2a311300f6b69f2587f9161e15990ee01f18e00992f25d1b252 \
    https://www.scottbuckley.com.au/library/wp-content/uploads/2026/02/MemoriesOfStone.mp3
extract cave 0 29 32c870200a863234c0c5732a4b48b119337144eb7b0b8dc3b045646323c1d904 \
    https://cdn.freesound.org/previews/818/818888_15684938-hq.mp3
extract courtyard 44 44 588b9d143ee457ccd75c9b38f58c6b7b3243bca14b1ee95ab209e60407db6bf2 \
    https://cdn.freesound.org/previews/628/628404_13504080-hq.mp3
extract lake 6 44 07a3543ac4af9b2dcf79520fb4f3bac565cd9536e76f34d8cab8092785c2ab4f \
    https://cdn.freesound.org/previews/637/637945_612689-hq.mp3
extract fountain 6 26 a288b6abd2035dbe79264250d423d72ae75d644e280ee3e9dab91374e65e2958 \
    https://cdn.freesound.org/previews/683/683330_8872754-hq.mp3
extract timbers 10 9 0aac7a74e592768d6acb5b007c875e33c7404ec529dce23fd63566649809e9d6 \
    https://cdn.freesound.org/previews/31/31574_48671-hq.mp3
