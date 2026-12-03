"""Planar clearance and exported STL checks; standard library + numpy only."""
import math, json, itertools, struct
from pathlib import Path
import numpy as np

EDGES=[(0,2),(1,4),(3,6),(2,5),(4,7),(6,8),
       (0,1),(1,3),(2,4),(4,6),(5,7),(7,8)]
def nodes(L):
    a=L/math.sqrt(2)
    return np.array([(0,0),(-a,-a),(a,-a),(-2*a,-2*a),(0,-2*a),
                     (2*a,-2*a),(-a,-3*a),(a,-3*a),(0,-4*a)])
def poly_rect(x0,y0,x1,y1):
    return np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)
def transform(poly, origin,u):
    n=np.array([-u[1],u[0]])
    return origin+poly[:,0,None]*u+poly[:,1,None]*n
def intersects(a,b):
    for p in (a,b):
        for i in range(len(p)):
            d=p[(i+1)%len(p)]-p[i]; ax=np.array([-d[1],d[0]])
            aa=a@ax; bb=b@ax
            if max(aa)<min(bb)-1e-8 or max(bb)<min(aa)-1e-8:return False
    return True
def segdist(p,a,b):
    t=np.clip(np.dot(p-a,b-a)/np.dot(b-a,b-a),0,1)
    return np.linalg.norm(p-(a+t*(b-a)))
def distance(a,b):
    if intersects(a,b): return 0.
    return min(segdist(p,q[i],q[(i+1)%len(q)]) for pset,q in ((a,b),(b,a)) for p in pset for i in range(len(q)))
def check(L=40, sensor_s=18, patch_s=26, verbose=True):
    pts=nodes(L); lanes=[]; pockets=[]; guides=[]; core=[]; wires=[]
    for i,(j,k) in enumerate(EDGES):
        u=(pts[k]-pts[j])/L
        lanes.append(transform(poly_rect(0,-5.2,L,5.2),pts[j],u))
        c=pts[j]+patch_s*u; core.append(c)
        guides.append(transform(poly_rect(-8,-5,8,5),c,u))
        for sign in (-1,1):
            # Whole sensor envelope including rear pin grooves.
            pp=poly_rect(-2.1,6.4,2.1,14.6);pp[:,1]*=sign
            pockets.append((i,sign,transform(pp,pts[j]+sensor_s*u,u)))
            for x in (-1.27,1.27):
                wp=poly_rect(x-.65,13.0,x+.65,14.3);wp[:,1]*=sign
                wires.append((i,sign,transform(wp,pts[j]+sensor_s*u,u)))
    errors=[]
    for i,sign,p in pockets:
        for k,(j,l) in enumerate(EDGES):
            clear=distance(p,np.array([pts[j],pts[l]]))-5.2
            if clear<.8:errors.append(f'pocket {i+1}/{sign} close to lane {k+1}: {clear:.2f}')
        if min(p[:,0]) < -80 or max(p[:,0]) > 80 or min(p[:,1]) < -140 or max(p[:,1]) > 34:
            errors.append(f'pocket {i+1}/{sign} outside base outline')
    for (i,si,p),(j,sj,q) in itertools.combinations(pockets,2):
        if distance(p,q)<.8:errors.append(f'pockets {i+1}/{si}, {j+1}/{sj}: {distance(p,q):.2f}')
    for i,j in itertools.combinations(range(12),2):
        if distance(guides[i],guides[j])<.8:errors.append(f'guides {i+1},{j+1}: {distance(guides[i],guides[j]):.2f}')
    for i,g in enumerate(guides):
        for j,sign,w in wires:
            if distance(g,w)<.8: errors.append(f'guide {i+1} close to pin holes {j+1}/{sign}: {distance(g,w):.2f}')
    aa=L/math.sqrt(2)
    cover_points=[(x,y) for x in [-72,72] for y in [24,-23,-70,-116]]+[
        (-26,24),(26,24),(-26,-132),(26,-132),(0,-aa),(-aa,-2*aa),(aa,-2*aa),(0,-3*aa)]
    for m,(x,y) in enumerate(cover_points):
        hole=poly_rect(x-1.65,y-1.65,x+1.65,y+1.65)
        for i,sign,p in pockets:
            if distance(hole,p)<.8:errors.append(f'cover hole {m} close to pocket {i+1}/{sign}')
        for i,g in enumerate(guides):
            if distance(hole,g)<.8:errors.append(f'cover hole {m} close to guide {i+1}')
    # New camera pads / tilt slot bearing areas, larger than the cutouts.
    mounts=[poly_rect(x-6,y-8,x+6,y+8) for x in [-73,73] for y in [-35,-88]]
    mounts += [poly_rect(x-6,-2,x+6,26) for x in [-48,48]]
    # Continuous underside flange (16 mm inboard of the edge) must clear wiring.
    flanges=[poly_rect(64,-96.5,80,-26.5),poly_rect(-80,-96.5,-64,-26.5)]
    for m,p in enumerate(mounts+flanges):
        for i,sign,q in pockets:
            if distance(p,q)<1:errors.append(f'mount {m} overlaps/approaches LED {i+1}/{sign}')
        for i,g in enumerate(guides):
            if distance(p,g)<1:errors.append(f'mount {m} overlaps/approaches guide {i+1}')
        for i,(j,k) in enumerate(EDGES):
            if distance(p,np.array([pts[j],pts[k]]))-5.2<1:errors.append(f'mount {m} approaches lane {i+1}')
    for x in [-73,73]:
        for y in [-35,-88]:
            slot=poly_rect(x-2.2,y-5,x+2.2,y+5)
            for a,b in cover_points:
                if distance(slot,poly_rect(a-1.65,b-1.65,a+1.65,b+1.65))<1:
                    errors.append('tilt slot approaches existing lid fastener')
    result={'L':L,'sensor_s':sensor_s,'patch_s':patch_s,'errors':errors,
            'min_core_spacing':min(float(np.linalg.norm(a-b)) for a,b in itertools.combinations(core,2))}
    if verbose: print(json.dumps(result,indent=2))
    return result

def stl_check(path):
    data=path.read_bytes(); faces=[]
    if len(data)>=84 and len(data)==84+50*struct.unpack('<I',data[80:84])[0]:
        for x in struct.iter_unpack('<12fH',data[84:]):faces.append(np.array(x[3:12]).reshape(3,3))
    else:
        vs=[list(map(float,l.split()[1:])) for l in data.decode().splitlines() if l.strip().startswith('vertex ')]
        faces=np.array(vs).reshape(-1,3,3)
    f=np.array(faces); lo=f.min(axis=(0,1)); hi=f.max(axis=(0,1)); edges={}; degenerate=0
    edge_first={}; parent=list(range(len(f)))
    def root(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    for face_id,tri in enumerate(f):
        if np.linalg.norm(np.cross(tri[1]-tri[0],tri[2]-tri[0]))<1e-10:degenerate+=1
        v=[tuple(np.round(p,5)) for p in tri]
        for a,b in zip(v,v[1:]+v[:1]):
            key=tuple(sorted((a,b)));edges[key]=edges.get(key,0)+1
            if key in edge_first:parent[root(face_id)]=root(edge_first[key])
            else:edge_first[key]=face_id
    volume=float(np.einsum('ij,ij->i',f[:,0],np.cross(f[:,1],f[:,2])).sum()/6)
    return {'file':path.name,'triangles':len(f),'dimensions_mm':(hi-lo).round(3).tolist(),
            'nonmanifold_edges':sum(v!=2 for v in edges.values()),'degenerate_triangles':degenerate,
            'connected_shells':len({root(i) for i in range(len(f))}),
            'volume_mm3':round(volume,2),'fits_A1_mini':bool(np.all(hi-lo<=180.001))}

if __name__=='__main__':
    import sys
    if '--mesh' in sys.argv:
        out=[stl_check(p) for p in sorted((Path(__file__).parent/'stl').glob('*.stl'))]
        print(json.dumps(out,indent=2)); (Path(__file__).parent/'mesh_report.json').write_text(json.dumps(out,indent=2))
        assert all(r['nonmanifold_edges']==0 and r['degenerate_triangles']==0 and r['volume_mm3']>0 and r['fits_A1_mini'] for r in out)
        expected={'alignment_pins.stl':2,'core_guides.stl':12,'dummy_plugs.stl':12}
        assert all(r['connected_shells']==expected.get(r['file'],1) for r in out)
    elif '--search' in sys.argv:
        for L in [25,35,40,42,45]:
            for s in range(10,int(L)-12):
                for p in range(int(L)-16,int(L)-9):
                    r=check(L,s,p,False)
                    if not r['errors']:print(json.dumps(r));break
    else:
        r=check(); (Path(__file__).parent/'clearance_report.json').write_text(json.dumps(r,indent=2))
        assert not r['errors']
