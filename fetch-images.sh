#!/usr/bin/env bash
# Downloads the images and videos from the old Wix site into static/, then rebuilds docs/.
# Run once from the repo folder BEFORE Jan 15, 2027, while the Wix files are still online:  bash fetch-images.sh
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p static/images/wix static/videos
fail=0
get() { # url dest
  if [ -s "$2" ]; then echo "have $2"; return; fi
  if curl -fsSL --retry 3 -o "$2" "$1"; then echo "got  $2"; else echo "FAILED $1"; rm -f "$2"; fail=1; fi
}
get "https://static.wixstatic.com/media/2281de_044c955259a1467ebe815cd90a5ab684~mv2.png" "static/images/wix/2281de_044c955259a1467ebe815cd90a5ab684.png"
get "https://static.wixstatic.com/media/2281de_083c0fe47d7246f3af1e4f2f3d9fb279~mv2.png" "static/images/wix/2281de_083c0fe47d7246f3af1e4f2f3d9fb279.png"
get "https://static.wixstatic.com/media/2281de_0ae10627153348bb86c990145dbc5e38~mv2.png" "static/images/wix/2281de_0ae10627153348bb86c990145dbc5e38.png"
get "https://static.wixstatic.com/media/2281de_1d0aa29558b3470ca0635dd3149fb957~mv2.png" "static/images/wix/2281de_1d0aa29558b3470ca0635dd3149fb957.png"
get "https://static.wixstatic.com/media/2281de_31d3c4bbef7643aaaaca2f9cb68835be~mv2.png" "static/images/wix/2281de_31d3c4bbef7643aaaaca2f9cb68835be.png"
get "https://static.wixstatic.com/media/2281de_325d4b1c1010449f98232be8259f15a1~mv2.jpg" "static/images/wix/2281de_325d4b1c1010449f98232be8259f15a1.jpg"
get "https://static.wixstatic.com/media/2281de_3a83d44256cf41fe8f1e3d9ced891e98~mv2.png" "static/images/wix/2281de_3a83d44256cf41fe8f1e3d9ced891e98.png"
get "https://static.wixstatic.com/media/2281de_42759448de9445b2ad39faa3b5374394~mv2.jpg" "static/images/wix/2281de_42759448de9445b2ad39faa3b5374394.jpg"
get "https://static.wixstatic.com/media/2281de_467cf1e3c67846a1913cab2755fa7a3f~mv2.png" "static/images/wix/2281de_467cf1e3c67846a1913cab2755fa7a3f.png"
get "https://static.wixstatic.com/media/2281de_4c833741fb22446c800799b3b531339d~mv2.png" "static/images/wix/2281de_4c833741fb22446c800799b3b531339d.png"
get "https://static.wixstatic.com/media/2281de_5f00b7cdbe6e4681994d57d7a9a73a0b~mv2.png" "static/images/wix/2281de_5f00b7cdbe6e4681994d57d7a9a73a0b.png"
get "https://static.wixstatic.com/media/2281de_6064f9629d164322b02a495d78ba1edf~mv2.png" "static/images/wix/2281de_6064f9629d164322b02a495d78ba1edf.png"
get "https://static.wixstatic.com/media/2281de_7462d4b3ebef41bcb4eacf6dd117ec85~mv2.png" "static/images/wix/2281de_7462d4b3ebef41bcb4eacf6dd117ec85.png"
get "https://static.wixstatic.com/media/2281de_770ebbc7fcd94ac198cd393efc8f9114~mv2.webp" "static/images/wix/2281de_770ebbc7fcd94ac198cd393efc8f9114.webp"
get "https://static.wixstatic.com/media/2281de_7adf3b7b6cf44cff894037d7c8d3f2b5~mv2.png" "static/images/wix/2281de_7adf3b7b6cf44cff894037d7c8d3f2b5.png"
get "https://static.wixstatic.com/media/2281de_890ebc992fb94499b38613f7806b680b~mv2.png" "static/images/wix/2281de_890ebc992fb94499b38613f7806b680b.png"
get "https://static.wixstatic.com/media/2281de_99fdb69b2a6144638f47a97965397a5e~mv2.png" "static/images/wix/2281de_99fdb69b2a6144638f47a97965397a5e.png"
get "https://static.wixstatic.com/media/2281de_9a610720351b4e3fb289421d1420ea5c~mv2.png" "static/images/wix/2281de_9a610720351b4e3fb289421d1420ea5c.png"
get "https://static.wixstatic.com/media/2281de_9c5ed7c32a5d4de6a2d9b517a70a41b7~mv2.gif" "static/images/wix/2281de_9c5ed7c32a5d4de6a2d9b517a70a41b7.gif"
get "https://static.wixstatic.com/media/2281de_a09c9e571e2945fe9b34809581f64e81~mv2.gif" "static/images/wix/2281de_a09c9e571e2945fe9b34809581f64e81.gif"
get "https://static.wixstatic.com/media/2281de_a643071a59a24c2e80296601cbbd4f4b~mv2.png" "static/images/wix/2281de_a643071a59a24c2e80296601cbbd4f4b.png"
get "https://static.wixstatic.com/media/2281de_b9f0495c646a46f6bf6dff7c016428b2~mv2.png" "static/images/wix/2281de_b9f0495c646a46f6bf6dff7c016428b2.png"
get "https://static.wixstatic.com/media/2281de_c23cdeee0ae64a4c8bb51aec1bb2a45b~mv2.png" "static/images/wix/2281de_c23cdeee0ae64a4c8bb51aec1bb2a45b.png"
get "https://static.wixstatic.com/media/2281de_c63a172dbeb04a0d94eee0719af2fdaa~mv2.png" "static/images/wix/2281de_c63a172dbeb04a0d94eee0719af2fdaa.png"
get "https://static.wixstatic.com/media/2281de_cd26ea7267b548b3bdaa0cdd784c540e~mv2.png" "static/images/wix/2281de_cd26ea7267b548b3bdaa0cdd784c540e.png"
get "https://static.wixstatic.com/media/2281de_dcedce17b1ae4fb4b162493467956bff~mv2.jpg" "static/images/wix/2281de_dcedce17b1ae4fb4b162493467956bff.jpg"
get "https://static.wixstatic.com/media/2281de_deb3865e9d5649c59463eab33462e9d1~mv2.png" "static/images/wix/2281de_deb3865e9d5649c59463eab33462e9d1.png"
get "https://static.wixstatic.com/media/2281de_e1b9f91941bb4b17b2cfdcc0a73b0904~mv2.png" "static/images/wix/2281de_e1b9f91941bb4b17b2cfdcc0a73b0904.png"
get "https://static.wixstatic.com/media/2281de_fc34258be79449728c1ee2fd86fd9d4a~mv2.gif" "static/images/wix/2281de_fc34258be79449728c1ee2fd86fd9d4a.gif"
get "https://video.wixstatic.com/video/2281de_5a5d7fbf8fa54dccb551feed03741e4d/1080p/mp4/file.mp4" "static/videos/2281de_5a5d7fbf8fa54dccb551feed03741e4d.mp4"
get "https://video.wixstatic.com/video/2281de_75c7c44f26684ea0b69622599919c470/1080p/mp4/file.mp4" "static/videos/2281de_75c7c44f26684ea0b69622599919c470.mp4"
get "https://video.wixstatic.com/video/2281de_8802f022510f434284d09bbc6829633d/720p/mp4/file.mp4" "static/videos/2281de_8802f022510f434284d09bbc6829633d.mp4"
get "https://video.wixstatic.com/video/2281de_316669dd187b471e87529f6e178e281d/1080p/mp4/file.mp4" "static/videos/2281de_316669dd187b471e87529f6e178e281d.mp4"
python3 build.py
# GitHub rejects files over 100 MB. List any big videos so you can shrink them (e.g. with ffmpeg) first.
find static/videos -size +90M -print | sed "s/^/Too big for GitHub, shrink this: /" || true
[ "$fail" = 0 ] && echo "All files downloaded." || echo "Some downloads failed; see FAILED lines above."
