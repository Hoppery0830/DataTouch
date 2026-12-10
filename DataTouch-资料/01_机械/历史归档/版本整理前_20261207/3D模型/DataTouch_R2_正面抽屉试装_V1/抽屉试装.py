"""CadQuery 2.8. All coordinates are in mm, in the R2 STEP assembly frame."""
from pathlib import Path
import math
import cadquery as cq
from cadquery import Vector as V
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

OUT = Path(__file__).resolve().parent
SRC = next(OUT.parent.glob("*委托资料_R2/02*"))
TRAVEL = 250
CENTER_Z = .050000001
def box(x,y,z,dx,dy,dz):
    return cq.Solid.makeBox(dx,dy,dz,V(x,y,z+CENTER_Z))
def bore(shape,r,p,axis,length):
    return shape.cut(cq.Solid.makeCylinder(r,length,V(*p),V(*axis)))
def union(*pieces):
    return pieces[0].fuse(*pieces[1:]).clean()
def bounds(s):
    b=s.BoundingBox()
    return np.array((b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax))
def load(file):
    return cq.importers.importStep(str(SRC/file)).val().Solids()
swap=load("换布.step")
measure=load("测量.step")
# Identify each source body by its measured envelope (STEP readers can reorder bodies).
reference = OUT / "R2换布实体坐标.txt"
import ast
entries=[ast.literal_eval(line.split(" ",1)[1]) for line in reference.read_text().splitlines()]
def match(shapes, targets):
    result=[]
    available=list(zip(shapes,map(bounds,shapes)))
    for target in targets:
        errors=[np.max(abs(b-target)) for s,b in available]
        k=int(np.argmin(errors))
        if errors[k]>3: raise ValueError((len(result)+1,errors[k],target))
        result.append(available.pop(k)[0])
    return [p for p,b in available]+result
s=dict(enumerate(match(swap,entries[59:]),1))
# Closed upper frame and gasket share the same base placement shift as the lower pan.
def closed_piece(i):
    candidates=[p for p in measure if abs(p.Volume()-s[i].Volume())<.05 and p.BoundingBox().xlen>85]
    if len(candidates)!=1: raise ValueError([(bounds(p)) for p in candidates])
    return candidates[0].translate((-150,8,0))

base_color=(.68,.72,.75); teal=(.08,.52,.54); orange=(.94,.53,.13)
frame_ids={61,62,63,64,65,67,69,71}
fork_drop={72,73,74,75,76,77,92}
# Drawer component coordinates are defined in the retracted pose.
parts=[]
def add(name,shape,group,color):
    parts.append((name,shape,group,color))
for sign,side in [(-1,"L"),(1,"R")]:
    def sidebox(x,y,a,dx,dy,w):
        return box(x,y,a if sign>0 else -a-w,dx,dy,w)
    # C profiles nest with clearance. Open side of both channels faces the centre.
    outer=union(sidebox(-382,134,78,244,22,2),sidebox(-382,134,68,244,2,10),sidebox(-382,154,68,244,2,10))
    mid=union(sidebox(-382,136.6,75,244,16.8,2),sidebox(-382,136.6,67,244,1.8,8),sidebox(-382,151.6,67,244,1.8,8))
    inner=sidebox(-382,139.2,66,244,11.6,8)
    add(side+"_outer_channel",outer,0,base_color)
    add(side+"_middle_channel",mid,.5,(.41,.50,.61))
    add(side+"_inner_slide",inner,1,teal)
    carrier=sidebox(-382,144,61,239,6.8,5)
    for x in [-250,-172]:
        carrier=union(carrier,sidebox(x,148.5,54.5,16,3,11.5),sidebox(x,151.5,58.6,16,2,4))
    for x in [-263.5,-144.4]:
        carrier=union(carrier,sidebox(x,148.5,54.8,2,3,11.2),sidebox(x,151.5,54.8,2,1.2,6.5))
    add(side+"_edge_support",carrier,1,teal)
    for i,x in enumerate([-330,-153]):
        foot=union(sidebox(x,86.5,72,12,4,14),sidebox(x,90.5,80,12,65.5,6))
        foot=bore(foot,1.65,(x+6,85,sign*75+CENTER_Z),(0,1,0),7)
        add(side+"_rail_mount_"+str(i+1),foot,0,base_color)
panel=box(-386,122,-92,4,47,184)
for z in [-38,38]:
    panel=bore(panel,2.2,(-387,144,z+CENTER_Z),(1,0,0),6)
add("Drawer_front",panel,1,teal)
handle=union(box(-409,139,-43,5,10,86),box(-404,139,-43,18,10,10),box(-404,139,33,18,10,10))
for z in [-38,38]:
    handle=bore(handle,1.65,(-393,144,z+CENTER_Z),(1,0,0),8)
add("Pull_handle",handle,1,(.18,.22,.25))
# Reference bezel only. Its clear aperture spans both slide extensions.

# outer rails pass through this section too; cut lateral clearance including support strips
bezel=box(-382,117,-102,3,64,204).cut(box(-383,126,-87,5,39,174))
add("Front_wall_reference",bezel,0,(.48,.57,.64))
def state(opened):
    d=TRAVEL if opened else 0
    records=[]
    host=cq.Compound.makeCompound([s[i] for i in range(1,60)])
    records.append(("R2_main_device",host,base_color))
    for i in range(60,93):
        shape=s[i]
        if not opened and i in (62,63):
            shape=closed_piece(i)
        if i in frame_ids: shape=shape.translate((-d,0,0))
        if i in fork_drop: shape=shape.translate((0,-8,0))
        color=(.83,.75,.54) if i==64 else (orange if i in frame_ids else (.42,.48,.54))
        records.append((f"R2_{i:02d}",shape,color))
    for n,p,k,c in parts: records.append((n,p.translate((-k*d,0,0)),c))
    return records
def save(records,path):
    a=cq.Assembly(name="DataTouch_Drawer")
    for n,p,c in records: a.add(p,name=n,color=cq.Color(*c))
    a.export(str(path))
def preview(ax,records):
    # Orthographic view from above and the open end. Transform assembly Y to image height.
    screenx=np.array([.84,0,.543]); screenx/=np.linalg.norm(screenx)
    eye=np.array([-.543,.75,.84]); eye/=np.linalg.norm(eye)
    up=np.cross(eye,screenx); up*=np.sign(up[1]); up/=np.linalg.norm(up)
    pts=[]; depths=[]; colors=[]
    for n,p,c in records:
        vs,fs=p.tessellate(.7,.4)
        v=np.array([a.toTuple() for a in vs]); f=np.array(fs)
        if not len(f): continue
        tri=v[f]; normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-12)
        keep=normals@eye>0
        xy=np.column_stack((v@screenx,v@up)); pts.extend(xy[f[keep]])
        depths.extend((tri[keep].mean(axis=1)@eye).tolist())
        lighting=.63+.37*np.maximum(0,normals[keep]@np.array([-.38,.86,.34]))
        colors.extend(lighting[:,None]*np.array(c))
    order=np.argsort(depths); ax.add_collection(PolyCollection(np.array(pts)[order],facecolors=np.array(colors)[order],edgecolors="face",linewidths=.13))
    ax.autoscale();ax.set_aspect("equal");ax.axis("off")

def verify(records, label):
    from itertools import combinations
    new_names={n for n,_,_,_ in parts}
    hits=[]
    sample_names={f"R2_{i:02d}" for i in frame_ids}
    candidates=[(n,p,bounds(p)) for n,p,_ in records]
    for (n,p,b),(m,q,c) in combinations(candidates,2):
        if n not in new_names and m not in new_names and ((n in sample_names)==(m in sample_names)): continue
        if np.min(np.minimum(b[3:],c[3:])-np.maximum(b[:3],c[:3]))<.001: continue
        overlap=p.intersect(q).Volume()
        if overlap>.01: hits.append((n,m,round(overlap,3)))
    print(label,"new component intersections >0.01 mm3:",hits,flush=True)
    return hits
if __name__=="__main__":
    save([(n,p,c) for n,p,k,c in parts], OUT/"抽屉模块.step")
    fig,axes=plt.subplots(2,1,figsize=(11,8))
    for opened,ax in zip((False,True),axes):
        records=state(opened)
        name="拉出换布" if opened else "推回交接"
        verify(records,name)
        if not opened:
            moving={n:k for n,p,k,c in parts}
            moving.update({f"R2_{i:02d}":1 for i in frame_ids})
            raised={**{f"R2_{i:02d}":2 for i in frame_ids},**{f"R2_{i:02d}":10 for i in fork_drop}}
            verify([(n,p.translate((0,raised.get(n,0),0)),c) for n,p,c in records],"fork handover raised 2 mm")
            for travel in (62.5,125,187.5,250):
                sample=[(n,p.translate((-moving.get(n,0)*travel,0,0)),c) for n,p,c in records]
                verify(sample,f"travel {travel:g} mm")
        save(records,OUT/(name+".step"))
        check=cq.importers.importStep(str(OUT/(name+".step"))).val().Solids()
        assert len(check)==sum(len(p.Solids()) for _,p,_ in records), "STEP solid count changed"
        print(name, len(check), "solids verified",flush=True)
        preview(ax,records)
        ax.set_title("Extended  |  250 mm" if opened else "Retracted  |  frame closed",loc="left",fontsize=13)
    fig.tight_layout();fig.savefig(OUT/"装配预览.png",dpi=160)







