"""Count verified native frames. Show CPU time separately from elapsed time."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import statistics
import struct

ROOT=Path(__file__).resolve().parents[1]
CUTS=(('Original','master',360),('Cinema','cinema/master',420),('Opus','opus/master',420))
N=960


def merge_seconds(intervals):
    """Union of wall-time intervals, never double-counting concurrent work."""
    end=-1e30
    total=0.
    for a,b in sorted(intervals):
        total+=max(0.,b-max(a,end))
        end=max(b,end)
    return total


def audit(label,directory,budget,deep=False):
    data=[]
    windows=[]
    for item in sorted((ROOT/'out'/directory).glob('frame-*.json')):
        f=json.loads(item.read_text())
        n=f['frame']
        path=item.with_suffix('.png')
        if not (0<=n<N and path.name==f'frame-{n:04}.png'):
            raise ValueError(f'Unrecognised checkpoint {item}')
        if f['trace_cpu_seconds']<budget or f['samples']<12:
            raise ValueError(f'Insufficient sampling in {item}')
        if f['trace_wall_seconds']<=0 or f['total_wall_seconds']<f['trace_wall_seconds']:
            raise ValueError(f'Timing inconsistency in {item}')
        with path.open('rb') as stream:
            header=stream.read(24)
            if header[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',header[16:])!=(3840,1680):
                raise ValueError(f'Invalid image {path}')
            if deep:
                stream.seek(0)
                if hashlib.file_digest(stream,'sha256').hexdigest()!=f['sha256']:
                    raise ValueError(f'Checksum failed for {path}')
        data.append(f)
        end=dt.datetime.fromisoformat(f['finished']).timestamp()
        windows.append((end-f['total_wall_seconds'],end))
    cpu=sum(f['trace_cpu_seconds'] for f in data)
    seconds=sum(f['trace_wall_seconds'] for f in data)
    spp=[f['samples'] for f in data]
    stats=dict(edition=label,frames=len(data),total=N,sampling_cpu_h=round(cpu/3600,4),
               four_core_equivalent_h=round(cpu/14400,4),frame_wall_h=round(seconds/3600,4),
               samples_min_mean_max=[min(spp),round(statistics.mean(spp),2),max(spp)] if spp else None,
               camera_samples=3840*1680*sum(spp),bytes_checked=deep)
    return stats,windows


def report(deep=False):
    cuts=[]
    windows=[]
    for name,directory,budget in CUTS:
        info,periods=audit(name,directory,budget,deep)
        cuts.append(info)
        windows+=periods
    # finished is recorded to the nearest whole UTC second. Wall intervals
    # include loading, acceleration structure construction, tracing and PNG I/O.
    return dict(cuts=cuts,combined_frame_job_wall_h_approx=round(merge_seconds(windows)/3600,4),
                excludes='Incomplete exposures, preview renders, retries and final encoding')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deep',action='store_true',help='Recompute all completed image checksums')
    print(json.dumps(report(parser.parse_args().deep),indent=2))
