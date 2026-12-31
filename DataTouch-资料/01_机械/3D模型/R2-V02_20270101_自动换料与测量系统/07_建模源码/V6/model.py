from pathlib import Path
def source(v):return Path('../V'+str(v)+'/model.py').read_text(encoding='utf8')
v3=source(3);v4=source(4);v5=source(5)
exec(v3[:v3.index("add('base','Bed'")])
add('base','Bed','dfe8ef',box(-39,55,-8,330,310,8,18))
for x in [-190,112]:
 for y in [-86,196]:add('base',f'Foot{x}_{y}',dark,disk(x,y,0,4,1))
add('base','Load_foot',navy,disk(-R,0,0,48,7))
add('base','Load_column','63829a',disk(-R,0,7,29,127))
add('base','Load_top',navy,disk(-R,0,134,54,7))
for i,(x,y) in enumerate([(-17,47),(17,47),(-17,-47),(17,-47)]):add('base',f'Pad{i}',silver,disk(-R+x,y,141,3,6.5))
add('base','Arm_base',navy,box(0,0,0,65,65,6,6))
add('base','Arm_column','8196aa',box(0,0,6,45,45,81.3,4))
add('base','Yaw_base',dark,box(0,R,0,58,58,32.5,4))
add('base','Rail_pedestal','879aaf',box(85,R,0,28,30,139,2))
start=len(parts)
exec(v3[v3.index("add('base','Motor'"):v3.index("add('tray','Steel_armature'")].replace('70.3,76','68.3,76').replace("'Carrier'","'Arm_carrier'"))
for j in range(start,len(parts)):
 g,n,k,s=parts[j];parts[j]=(g,n,k,s.translate((0,0,87.3)))
armParts=parts
exec(v4[:v4.index('# aluminium')].replace('importBrep(str(i)','importBrep("../V4/"+str(i)').replace('0,0,24','0,0,30'))
for i in range(22,32):
 s=c.Shape.importBrep(str(i)+'.brep').rotate((0,0,0),(1,0,0),90).translate((52.95,.05,30 if i in (24,25) else 0))
 add('tip' if i in (24,25) else 'rail','Z_'+str(i),'677b90' if i!=25 else 'c18036',s)
station=parts
exec(v5[:v5.index('ass=c.Assembly')])
parts=armParts+[(g,'Table_'+n,k,s.translate((0,R,0))) for g,n,k,s in station]+[('tray',n,k,s.translate((0,R,0))) for g,n,k,s in parts]
if __name__ == "__main__": pass
