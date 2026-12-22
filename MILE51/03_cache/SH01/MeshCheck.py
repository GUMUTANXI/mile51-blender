"""Review MILE 51 in Blender. The closed skins exclude rolling parts for the hinge test."""
import bpy,math,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
s=bpy.context.scene
s.frame_set(1)
graph=bpy.context.evaluated_depsgraph_get()
root=s.objects['PRODUCT • Departures']
fixed=s.objects['Assembly • Body'];lid=s.objects['Assembly • Hinge']
def pool(o,skip=()):
 pts=[];fs=[];owner=[];G=o.matrix_world.inverted()
 for m in o.children_recursive:
  if m.type not in ['MESH','CURVE','FONT']or any(m in y.children_recursive for y in skip):continue
  x=m.evaluated_get(graph);geo=x.to_mesh();B=G @ x.matrix_world;n=len(pts)
  geo.calc_loop_triangles()
  pts.extend([B @ v.co for v in geo.vertices]);fs.extend(tuple(v+n for v in t.vertices)for t in geo.loop_triangles)
  owner.extend([m.name]*len(geo.loop_triangles));x.to_mesh_clear()
 return pts,fs,owner
def tree(data,M=None):
 v,f,_=data
 return BVHTree.FromPolygons(v if M is None else [M @ v for v in v],f,all_triangles=True)
king=[o for o in s.objects if o.name.startswith('CTRL • Swivel')]
tires=[next(c for c in r.children if c.name.startswith('CTRL • Tire')) for r in king]
assert len(tires)==4
front=pool(lid,king);back=pool(fixed,king);rear=tree(back)
print('Hull triangles',len(front[1]),len(back[1]),flush=True)
def circum(o):
 v=pool(o)[0]
 return max(math.hypot(u.y,u.z)for u in v),max(abs(u.x)for u in v)
radius=[circum(o) for o in tires]
print('Tire cross section',radius[:1],flush=True)
assert all(abs(r-.221)<.00001 and w<.219 for r,w in radius)
hits=defaultdict(list);poses=set();gap=[];level=[];accurate=[]
pivot=Vector((-1.667,0,2.661))
for i in range(1,241):
 s.frame_set(i)
 A=fixed.matrix_world.inverted() @ lid.matrix_world
 for wheel,(r,w)in zip(tires,radius):
  point=wheel.matrix_world.translation
  level.append(abs(point.z-r))
 for (a,k),(b,m)in itertools.combinations(zip(tires,radius),2):
  gap.append((a.matrix_world.translation-b.matrix_world.translation).length-math.hypot(*k)-math.hypot(*m))
 accurate.append((A @ pivot-pivot).length)
 angle=round(math.degrees(A.to_euler().z),4)
 if angle in poses:continue
 poses.add(angle)
 branch=tree(front,A)
 for u,v in set((front[2][j],back[2][k])for j,k in branch.overlap(rear)):hits[(u,v)].append(i)
print('Checks',i,'frames',len(level),'rolling groups','tire bottom',max(level),'min wheel envelope gap',min(gap),'pivot drift',max(accurate),'sampled angles',len(poses),'crossing pairs',len(hits),flush=True)
for (u,v),f in sorted(hits.items())[:28]:print(u,'x',v,min(f),max(f),len(f))
assert max(accurate)<1.e-5 and max(level)<1.e-5 and min(gap)>.02 and not hits
