"""CAD collision checks for the bottom receiver and direct SG90 gate.

OpenSCAD computes solid intersections; a remote 1 mm cube makes an empty
intersection exportable. Any volume beyond that cube is a failed check.
These checks do not establish printed fit, servo torque, or granular flow.
"""
from pathlib import Path
import json
import subprocess
import sys
from geometry_check import stl_check

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'checks'
OUT.mkdir(exist_ok=True)
OPENSCAD = r'C:\Program Files\OpenSCAD\openscad.com'
cases = {
    'gate_motion': '''
      for(theta=[-30:10:30]) intersection(){
        gate_installed(theta);
        union(){
          feeder();
          translate([0,0,9.8])gate_guide_cap();
          servo_bracket_installed();
          translate([0,0,9.8])linear_extrude(3)feeder_lid_2d();
        }
      }
    ''',
    'receiver_mount': '''
      union(){
        // Exclude intended mating faces with 0.01 mm numerical separation.
        intersection(){receiver_installed();translate([0,0,-.01])receiver_lid_installed();}
        intersection(){receiver_lid_installed();translate([0,0,-6.01])outlet_mount_bridge();}
        intersection(){
          intersection(){translate([0,140,0])base();
                        translate([-100,.01,.01])cube([200,200,20]);}
          union(){receiver_installed();receiver_lid_installed();
                  translate([0,0,-6])outlet_mount_bridge();}
        }
      }
    ''',
    'receiver_bead_passage': '''
      intersection(){
        union(){
          for(y=[0,-6,-12,-19])translate([0,y,7.5])sphere(d=3,$fn=32);
          for(z=[5,0,-6,-12,-18])translate([0,-19,z])sphere(d=3,$fn=32);
        }
        union(){receiver_installed();receiver_lid_installed();
                translate([0,0,-6])outlet_mount_bridge();}
      }
    ''',
}
results=[]
for name, body in cases.items():
    if len(sys.argv)>1 and name not in sys.argv[1:]:
        continue
    src=OUT/f'{name}.scad'
    stl=OUT/f'{name}.stl'
    src.write_text('use <../magneto_grid_v2.scad>\n'
                   'union(){ translate([100,100,100])cube(1);\n'+body+'\n}\n')
    proc=subprocess.run([OPENSCAD,'-o',str(stl),str(src)],capture_output=True,text=True)
    (OUT/f'{name}.log').write_text(proc.stdout+proc.stderr)
    mesh=stl_check(stl) if proc.returncode==0 and stl.exists() else {}
    ok=(proc.returncode==0 and not any(s in proc.stderr for s in ['WARNING:','ERROR:'])
        and mesh.get('connected_shells')==1 and mesh.get('dimensions_mm')==[1.,1.,1.]
        and abs(mesh.get('volume_mm3',0)-1)<.0001)
    results.append({'check':name,'passed':ok,'mesh':mesh})
    print(name, 'PASS' if ok else 'FAIL',flush=True)
previous=json.loads((ROOT/'mechanism_report.json').read_text()) if (ROOT/'mechanism_report.json').exists() else []
by_name={r['check']:r for r in previous}
by_name.update({r['check']:r for r in results})
(ROOT/'mechanism_report.json').write_text(json.dumps(list(by_name.values()),indent=2))
raise SystemExit(0 if all(r['passed'] for r in results) else 1)
