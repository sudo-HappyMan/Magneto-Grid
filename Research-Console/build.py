"""Export manufacturing parts with an installed OpenSCAD. No third-party deps."""
from pathlib import Path
import subprocess, concurrent.futures, json, sys
ROOT=Path(__file__).resolve().parent
SCAD=ROOT/'magneto_grid_v2.scad'
OPENSCAD=Path(r'C:\Program Files\OpenSCAD\openscad.com')
PARTS=['base','feeder','gate','gate_guide_cap','servo_gate_bracket','return_inlet_cap','outlet_receiver','outlet_receiver_lid','outlet_mount_bridge','splice','core_guide','core_guides','dummy_plug','fit_coupon','collection_cup','alignment_pins','drive_cheek','support_cheek','motor_mount_plate']
for folder in ['stl','templates','renders','logs']:(ROOT/folder).mkdir(exist_ok=True)
def run(part,output,options=()):
    cmd=[str(OPENSCAD),'-D',f'part="{part}"','-o',str(output),*options,str(SCAD)]
    p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    (ROOT/'logs'/f'{output.stem}_{output.suffix[1:]}.log').write_text(p.stdout,encoding='utf-8')
    ok=p.returncode==0 and output.exists() and output.stat().st_size>0 and not any(s in p.stdout for s in ['ERROR:','WARNING:'])
    print(f'{output.name}: {"OK" if ok else "FAILED"}',flush=True)
    return {'part':part,'output':str(output.relative_to(ROOT)),'ok':ok,'returncode':p.returncode}
jobs=[]
if '--renders-only' not in sys.argv:
    jobs += [(p,ROOT/'stl'/f'{p}.stl',()) for p in PARTS]
    jobs += [(p,ROOT/'templates'/f'{p}.svg',()) for p in ['main_lid2d','feeder_lid2d']]
jobs += [
    ('gate_preview',ROOT/'renders'/'gate_closed.png',('--imgsize=1400,1100','--camera=0,25,17,65,0,25,130','--projection=o','-D','gate_preview_angle=-30')),
    ('gate_preview',ROOT/'renders'/'gate_open.png',('--imgsize=1400,1100','--camera=0,25,17,65,0,25,130','--projection=o','-D','gate_preview_angle=30')),
    ('receiver_preview',ROOT/'renders'/'receiver_underside.png',('--imgsize=1200,1000','--camera=0,-15,0,125,0,35,120','--projection=o','--viewall','--autocenter')),
    ('mounts_preview',ROOT/'renders'/'mounts_preview.png',('--imgsize=1500,1200','--camera=0,-53,0,55,0,30,280','--projection=o','--viewall','--autocenter')),
    ('base',ROOT/'renders'/'base_top.png',('--imgsize=1500,1500','--camera=0,-53,0,0,0,0,255','--projection=o','--viewall','--autocenter')),
    ('base',ROOT/'renders'/'base_isometric.png',('--imgsize=1600,1200','--camera=0,-53,0,45,0,30,280','--projection=o','--viewall','--autocenter')),
    ('assembly',ROOT/'renders'/'assembly.png',('--imgsize=1400,1500','--camera=0,20,-30,48,0,25,500','--projection=o','--viewall','--autocenter')),
    ('fit_coupon',ROOT/'renders'/'fit_coupon.png',('--imgsize=1400,1000','--camera=0,0,0,35,0,20,120','--projection=o','--viewall','--autocenter')),
    ('feeder',ROOT/'renders'/'feeder.png',('--imgsize=800,1500','--camera=0,76,0,0,0,0,200','--projection=o','--viewall','--autocenter')),
]
if '--parts' in sys.argv:
    selected=sys.argv[sys.argv.index('--parts')+1].split(',')
    jobs=[j for j in jobs if j[0] in selected]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    results=list(ex.map(lambda job:run(*job),jobs))
previous=json.loads((ROOT/'export_report.json').read_text()) if (ROOT/'export_report.json').exists() else []
by_output={r['output']:r for r in previous if (ROOT/r['output']).exists()}
by_output.update({r['output']:r for r in results})
(ROOT/'export_report.json').write_text(json.dumps(list(by_output.values()),indent=2))
sys.exit(0 if all(r['ok'] for r in results) else 1)
