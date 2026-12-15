"""0472 #16080–21000: open sky between two *different* eaves.
The west return is inferred between retained track and warm-up fixtures.
The annular track, main field and gate abutments are never cut. All edge
coordinates are in F; #17160 constrains the section, not these lengths.
"""
from fit13 import *
from sport import net,stem,strand
APRON=[(-7.231,-68.200),(-7.231,-54.273),(-6.288,-52.724),
       (-4.51,-52.074),(-1.56,-52.141),(1.52,-52.13),(3.59,-51.948),(5.316,-51.33)]
VOID=Polygon([(-7.231,-69.44),*APRON,(6.274,-51.33),(6.274,-69.44)])
def daylight(m):
 # Remove only the former eastern corner and the old parapet, including
 # its top rail. Slot 71's full-height ground return has already retreated.
 s=m.s
 for j in (71,72,76,77,78,80,81):
  # Top-rail triangles have thickness; trim to the gate, not to the
  # centre of the previous rail. Leave the W–E return at z=-68.2.
  part=VOID if j in (80,81) else rect(-7.231,-69.44,6.274,-51.10)
  if j==71:part=VOID.union(rect(-.1,-54.12,6.274,-51.11).intersection(Polygon([(-.1,-54.12),(6.274,-54.12),(6.274,-51.11),(5.26,-51.11),(3.5,-51.94),(-.1,-52.15)])))
  cutpoly(s[j],part,frame=F)
 m.group('13S · 退台采光口与热身区围网',F)
 # Solid curb, cap and welded mesh on the *new* open edge. Continue
 # from the surviving north face to the pre-existing gate pier.
 for a,b in zip(APRON,APRON[1:]):
  m.bar(a,b,4.798,5.473,.192,'lining13',.027)
  m.bar(a,b,5.47,6.174,.187,'concrete13',.025)
  m.bar(a,b,5.732,5.755,.202,'joint13',.012)
  m.bar(a,b,6.174,6.248,.212,'ivory13',.018)
  n=max(1,round(dist(a,b)/2.38))
  for j in range(n):
   p,q=mix(a,b,j/n),mix(a,b,(j+1)/n)
   stem(m,p,6.214,9.943,.047)
   net(m,p,q,6.23,9.934)
   for h in (6.284,8.067,9.941):strand(m,p,q,h,.036)
 stem(m,APRON[-1],6.223,9.941,.046)
 m.stats['daylight_opening']={'frame':'F','source':'0472#16080,17160,17880,19440,19560,21000',
   'recessed_edge':APRON,'fixed':'ring / running lanes / field / gate D',
   'observed':'glazed turn, daylight over planting between eaves, then dark diagonal-brace bay',
   'fitted':'setback, parapet line, post spacing, grass projection and aperture size'}
def open_soffit(p):
 # Do not accidentally close the new opening again when lining the
 # underside. Keep the curved lip just INSIDE the ring at all supports.
 w=to_frame(wpoly(VOID,F),G).difference(Point(0.,8.25).buffer(22.775,quad_segs=64))
 return p.difference(w)
def segments(k):
 if k.geom_type=='LineString' and k.length>.186:
  yield list(k.coords)[0],list(k.coords)[-1]
 else:
  for p in getattr(k,'geoms',[]):yield from segments(p)
