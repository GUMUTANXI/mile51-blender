"""Inspect the assembled wheels, hinge and telescoping grip. Read-only Blender 4.3.2."""
import bpy,math,sys,json,csv
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;ob=s.objects
dst=Path(sys.argv[-1])if '--' in sys.argv else Path('WheelCheck')
dst.mkdir(exist_ok=True,parents=True)
s.frame_set(1)
mm=s.unit_settings.scale_length*1000
root=ob['PRODUCT • Departures'];lid=ob['Assembly • Hinge']
slide=ob['Assembly • Slide'];grip=ob['Assembly • Grip']
post=ob['CTRL • Hinge']
wheels=sorted([i for i in ob if i.name.startswith('CTRL • Tire ')],key=lambda i:i.name)
assert len(wheels)==4 and abs(mm-100)<1e-5
def hub(i):return i.matrix_world.translation
def pivot():return hub(post).xy
def section(i):
 bands=[part for part in i.children if part.name.startswith('Tire band')]
 assert len(bands)==2
 mx=i.matrix_world.inverted()
 scene=bpy.context.evaluated_depsgraph_get()
 r=[]
 for b in bands:
  a=b.evaluated_get(scene);g=a.to_mesh()
  try:
   mat=mx @ a.matrix_world
   r.append(max(math.hypot(p.y,p.z)for p in (mat @ v.co for v in g.vertices)))
  finally:a.to_mesh_clear()
 assert abs(r[1]-r[0])<1e-6
 return sum(r)/2
def zturn(obj):
 A=root.matrix_world.inverted() @ obj.matrix_world
 return math.atan2(A[1][0],A[0][0])
def spin(i):
 W=i.parent.matrix_world.inverted() @ i.matrix_world
 return math.atan2(W[2][1],W[1][1])
def unwrap(a):return math.atan2(math.sin(a),math.cos(a))
initial=hub(root).copy()
radii=[section(i)for i in wheels]
arm=[(hub(i).xy-pivot()).length for i in wheels]
names=[i.name.split('Tire ')[-1] for i in wheels]
assert names==['Cover L','Cover R','Tub L','Tub R']
names=[n.replace(' ','_').lower()for n in names]
nctrl=len(wheels);last=[spin(i)for i in wheels];total=[0]*nctrl
worst=gap=alignment=0.;angles=[];travel=[];lifts=[];swings=[];readings=[]
for f in range(1,241):
 s.frame_set(f)
 A=root.matrix_world.inverted()
 grip_mm=(A @ grip.matrix_world).translation.z*mm
 sleeve_mm=(A @ slide.matrix_world).translation.z*mm
 theta=zturn(lid)
 x0=hub(root)-initial
 straight=x0.x*mm
 assert math.hypot(x0.y,x0.z)<.00001
 line=[f,straight,sleeve_mm,grip_mm,-math.degrees(theta)]
 travel.append(straight);lifts.append(grip_mm);angles.append(-math.degrees(theta));sw=[]
 for j,w in enumerate(wheels):
  u=spin(w);delta=unwrap(u-last[j])
  assert abs(delta)<math.pi/2
  total[j]+=delta;last[j]=u
  center=hub(w)
  swing=0.
  axle=(w.parent.matrix_world.to_3x3() @ Vector((1,0,0))).xy.normalized()
  if j<2:
   direction=center.xy-pivot()
   assert abs(direction.length-arm[j])<3.e-6
   if 112<=f<=222:alignment=max(alignment,(direction.normalized()-axle).length)
   swing=theta*arm[j]*mm
  if 32<=f<=98:alignment=max(alignment,(Vector((0,-1))-axle).length)
  sw.append(swing)
  signed=straight+swing;rolled=-radii[j]*mm*total[j]
  error=abs(rolled-signed)
  worst=max(worst,error);gap=max(gap,abs(center.z-radii[j])*mm)
  line.extend((center.x*mm,center.y*mm,-math.degrees(total[j]),signed,rolled,error))
 swings.append(sw)
 readings.append(line)
result=dict(frames=len(readings),wheel_groups=len(names),measurements=4*len(readings),
 unit_mm_per_blender_unit=mm,max_grip_lift_mm=max(lifts),straight_mm=max(travel),
 open_deg=max(angles),tire_radii_mm=[x*mm for x in radii],
 cover_orbit_radii_mm=[x*mm for x in arm[:2]],cover_arcs_mm=[abs(x)for x in swings[164][:2]],
 max_axle_alignment_vector_error=alignment,max_abs_gap_mm=gap,
 max_abs_rolling_error_mm=worst)
print(json.dumps(result,indent=2))
assert abs(max(lifts)-234.8)<.0001 and abs(max(angles)-137)<.0001
assert abs(travel[-1]-394)<.0001 and abs(angles[-1])<.0001 and abs(lifts[-1])<.0001
assert worst<.002 and gap<.0001 and alignment<1.e-5
with (dst/'Wheels.csv').open('w',encoding='utf-8',newline='')as fp:
 writer=csv.writer(fp)
 writer.writerow(['frame','straight_mm','sleeve_mm','grip_mm','open_deg']+
  [n+'_'+d for n in names for d in ['x_mm','y_mm','turn_deg','path_mm','tread_mm','abs_error_mm']])
 for row in readings:writer.writerow([row[0]]+[f'{v:.9f}'for v in row[1:]])
(dst/'Wheels.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
