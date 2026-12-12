"""Portable matched-camera comparison. Prefer the sampled 4K stills."""
from pathlib import Path
import json
from base64 import b64encode
import sys
import zipfile
import os
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.compare import encode, PAGE

notes=[
    (377,'Fountain','Six marble dolphins carry the fluted shell. Bronze lamps pick out the foliage between the piers.'),
    (228,'Skiff','Look for the rug fringe at the waterline, the charts at the stern and the brass sighting circle.'),
    (526,'Clock','Two seven-wheel trains travel around the polar axis. Small enamel dials mark the zodiac.'),
    (61,'Gate','The radiating fanlight rises above the gate. Stone dolphins flank the stair on inlaid panels.'),
    (744,'Vault','Rows of curved tesserae form a halo around the opening. The ribs carry inset gilded coffers.'),
    (674,'Basin','Light refracts through the ripples onto a twelve-petalled mosaic and scattered coins.'),
    (128,'Aisle','Ferns and flowers follow the waterline. The lamps reflect in the water behind them.'),
    (861,'Retreat','Arcades extend along both sides of the hall. Follow the line of the arches into the distance.'),
]


def details():
    plates=[
        ('gearwork','Polar drive','Two trains of enamelled gear wheels travel with the outer cage.'),
        ('fringe','Woven border','Fine threads cross the skiff rail, above the waterline.'),
        ('dolphin','Marble carving','A carved dolphin carries the shell under the fountain rim.'),
        ('rosette','Vault mosaic','A fixed camera and a smaller aperture reveal the individual tiles around the skylight.'),
    ]
    if not all(Path('out/opus',title+'.png').is_file() for title,_,_ in plates):
        return ''
    cards=[]
    for title,heading,caption in plates:
        p=Path('out/opus',title+'.png')
        pic='data:image/png;base64,'+b64encode(p.read_bytes()).decode('ascii')
        cards.append(f'<article><img src="{pic}" alt="{heading}"><h3>{heading}</h3><p>{caption}</p></article>')
    opening="""<section class="plates"><h2>Opus in detail</h2>
<p>Four close views, ray traced at 24 samples per pixel. Each shows an 864 × 504 window of a 6144 × 2688 camera frame.</p>
<div>"""
    return opening+''.join(cards)+'</div></section>'


def build():
    data=[]
    originals=[]
    for frame,title,caption in notes:
        path=Path(f'out/opus/master/frame-{frame:04d}.png')
        first=Path(f'out/cinema/master/frame-{frame:04d}.png')
        finished=path.exists() and path.with_suffix('.json').exists()
        if finished:originals.append(path)
        else:
            path=Path(f'out/opus/proof-{frame}.png')
        if not path.is_file() or not first.is_file():continue
        with Image.open(path) as img:
            width=img.width
        detail='4K source' if finished else f'{width} px study'
        data.append(dict(name=title,note=caption,time=f'00:{frame//24:02d}:{frame%24:02d}',
            frame=frame,source=detail,first=encode(first,width),second=encode(path,width)))
        print(title,detail,flush=True)
    if data:
        dest=Path('out/Lacuna-Opus-comparison.html')
        tmp=dest.with_suffix(f'.{os.getpid()}.new')
        html=(PAGE.replace('Cinema cut','Opus').replace('First cut','Cinema')
              .replace('first cut','Cinema cut').replace('Two exposures','Opus')
              .replace('Shot comparison','Cinema &nbsp; / &nbsp; Opus')
              .replace('value="42"','value="30"').replace('--split:42%','--split:30%')
              .replace('main{width:min(94vw,1536px);','main{width:min(94vw,2000px);'))
        controls=Path('opus/inspect.html').read_text()+details()
        script=Path('opus/inspect.js').read_text()
        html=html.replace('<p>Drag across the shot or use the arrow keys to move the divider.</p>',controls)
        html=html.replace('select(0);', script+'\nselect(0);')
        tmp.write_text(html.replace('__SHOTS__',json.dumps(data,separators=(',',':'))))
        tmp.replace(dest)
    if len(originals)==8:
        dest=Path('out/Lacuna-Opus-stills.zip')
        tmp=dest.with_suffix(f'.{os.getpid()}.new')
        with zipfile.ZipFile(tmp,'w') as archive:
            for path in originals:archive.write(path,path.name)
        tmp.replace(dest)


if __name__=='__main__':build()
