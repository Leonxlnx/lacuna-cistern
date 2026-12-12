#!/usr/bin/env python3
"""Make a self-contained, offline comparison from corresponding ray-traced frames."""
from base64 import b64encode
import json
from pathlib import Path
import subprocess as sp
import os

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)

# During production, use only inspected previews of the same view. A finished
# native frame takes precedence as soon as its checkpoint has been recorded.
shots = [
    (377, "The fountain", "Watch the shafts of daylight, the stone bowl and the spray where the jets hit the pool.", "motion"),
    (228, "The skiff", "Follow the curve of the bow, the grain under the brasswork and the lantern’s reflection.", "d"),
    (526, "The clock", "Look at the reflected alcoves in the gold sphere and the worn edges of the moving rings.", "motion"),
    (61, "The gate", "Look through the bars at the new courtyard, its stone steps, cypress and olive branches.", "gate"),
    (744, "The vault", "Look past the stone rim for branches above the opening and along the arch for mineral stains.", "tree"),
    (674, "The basin", "Follow the shadow of the rings across the surface and the ripples below the bowl.", None),
    (128, "The aisle", "Compare the waterline on the columns and the long reflections on the pool.", None),
    (861, "The retreat", "Compare the distant arches and the scatter of light around the clock.", None),
]


def encode(p, width):
    data = sp.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-i", p,
        "-filter_threads", "1", "-vf", f"scale={width}:-1:flags=lanczos",
        "-frames:v", "1", "-c:v", "mjpeg", "-pix_fmt", "yuvj444p",
        "-q:v", "2", "-threads", "1", "-f", "image2pipe", "-"
    ])
    return 'data:image/jpeg;base64,' + b64encode(data).decode('ascii')


def prepare():
    data = []
    for frame, name, note, fallback in shots:
        first = Path(f'out/master/frame-{frame:04d}.png')
        cinema = Path(f'out/cinema/master/frame-{frame:04d}.png')
        finished = cinema.is_file() and cinema.with_suffix(".json").is_file()
        if not finished:
            if not fallback:
                continue
            cinema = Path(f"out/cinema/{fallback}-{frame}.png")
        if not (first.exists() and cinema.exists()):
            continue
        width = 1920 if finished else {"tree": 960, "d": 1152}.get(fallback, 1280)
        data.append(dict(name=name, note=note, time=f'00:{frame//24:02d}:{frame%24:02d}',
                         frame=frame, source='4K source' if finished else 'Test exposure',
                         first=encode(first, width), second=encode(cinema, width)))
        print(name, data[-1]['source'])
    if not data:
        raise SystemExit("No corresponding shots available.")
    return data


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lacuna · Two exposures</title>
<style>
*{box-sizing:border-box}
:root{color-scheme:dark;--ink:#f2edde;--metal:#e4bf87;--dim:#b3bdb9;--line:#ffffff2e}
body{margin:0;background:#0a1012;color:var(--ink);font:15px/1.5 system-ui,sans-serif}
main{width:min(94vw,1536px);margin:3vh auto}
header,footer,.legend{display:flex;justify-content:space-between;align-items:center;gap:12px}
h1{font:400 clamp(23px,3vw,44px) Georgia,serif;letter-spacing:.25em;margin:0}
header{margin-bottom:20px}
header span,.legend,output{letter-spacing:.12em;text-transform:uppercase;font:12px/1.55 ui-monospace,monospace;color:var(--metal)}
nav{display:flex;flex-wrap:wrap;gap:6px 20px;margin-top:8px;margin-bottom:16px;border-bottom:1px solid var(--line)}
button{font:inherit;background:none;border:0;border-bottom:2px solid transparent;color:var(--dim);cursor:pointer;padding:9px 0}
button:hover,button[aria-pressed=true]{color:var(--ink);border-color:var(--metal)}
.legend{margin-bottom:10px;font-size:11px}
figure{margin:0;height:auto;aspect-ratio:16/7;position:relative;overflow:hidden;--split:42%;background:#030607}
figure img,figure input{position:absolute;inset:0;width:100%;height:100%;margin:0}
#first{clip-path:inset(0 calc(100% - var(--split)) 0 0)}
i{display:block;position:absolute;left:var(--split);width:1px;height:100%;background:#fff7de;filter:drop-shadow(0 1px 3px #000)}
i:after{content:"‹  ›";position:absolute;top:50%;left:0;transform:translate(-50%,-50%);white-space:pre;text-align:center;background:#101718db;border:1px solid #fff7de;border-radius:50%;font:20px/38px Georgia,serif;width:38px;height:38px}
input{cursor:ew-resize;opacity:0;touch-action:pan-y}
figure:focus-within{outline:2px solid var(--metal);outline-offset:3px}
footer{align-items:flex-start;padding:15px 0 24px}
p{margin:0;color:var(--dim)}output{flex:none;color:var(--dim)}
@media(max-width:680px){header span{font-size:10px}nav{gap:4px 12px;font-size:13px}footer{flex-direction:column}.legend{letter-spacing:.05em}body{font-size:14px}}
</style></head>
<body><main>
<header><h1>LACUNA</h1><span>Shot comparison</span></header>
<nav aria-label="Choose a shot"></nav>
<div class="legend"><span>First cut</span><span id="time"></span><span>Cinema cut</span></div>
<figure><img id="second" alt="Cinema cut"><img id="first" alt="First cut">
<i aria-hidden="true"></i><input id="split" type="range" min="0" max="100" step="0.1" value="42" aria-label="Reveal more of the first cut"></figure>
<footer><p id="note"></p><output id="source"></output></footer>
<p>Drag across the shot or use the arrow keys to move the divider.</p>
</main><script>
const shots=__SHOTS__;
const get=id=>document.getElementById(id);
const nav=document.querySelector('nav'),figure=document.querySelector('figure');
function select(index){
 const shot=shots[index];
 for(let i=0;i<nav.children.length;i++)nav.children[i].setAttribute('aria-pressed',String(i===index));
 get('first').src=shot.first;get('second').src=shot.second;
 get('note').textContent=shot.note;get('time').textContent=shot.time;
 get('source').textContent=shot.source+' · '+String(shot.frame).padStart(4,'0');
}
shots.forEach((s,i)=>{
 const b=document.createElement('button');b.textContent=s.name;b.onclick=()=>select(i);nav.appendChild(b);
});
get('split').oninput=e=>figure.style.setProperty('--split', e.target.value+'%');
select(0);
</script></body></html>"""


if __name__ == "__main__":
    path = Path("out/Lacuna-comparison.html")
    pending = path.with_suffix(".new")
    pending.write_text(PAGE.replace("__SHOTS__", json.dumps(prepare(), separators=(',', ':'))))
    pending.replace(path)
    print(path)
