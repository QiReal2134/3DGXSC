"""Secondary film tests. Controls on the model, NOT measured camera poses.
0472: compare the walk under the glazing and the curb route independently.
The side alley is a continuity test between two ends, not a filmed traverse.
"""
from fit13 import *
from niche13 import MAIN
def write(path):
 def W(p,h=.173):return 'W',*p,h
 def g(p,h=.177):return 'G',*p,h
 def f(p,h=.189):return 'F',*p,h
 with path.open('w',encoding='ascii',newline='\n') as out:
  print('# frame x feet_y z; one spawn per route; reverse tested separately.',file=out)
  def both(name,points):
   for rev in (False,True):
    print('>',name+('-back' if rev else ''),file=out)
    for mode,x,z,h in points[::-1] if rev else points:
     print(mode,*(f'{a:.6f}' for a in [x,h,z]),file=out)
  walk=[f(p) for p in FILM_TURN]
  street=[g(p) for p in [(-5.36,28.432),(-1.52,28.535),(2.63,28.72),(6.55,28.632),
           (10.24,28.42),(14.1,27.97),(17.17,26.25),(18.68,24.313),(20.64,21.063),(22.22,17.884),(23.624,15.067)]]
  # The camera turns RIGHT at the last brace. The spur beside the blue
  # wall remains an independent collision test, NOT the camera route.
  join=Path(__file__).with_name('east-link13.txt').read_text('ascii').split('\n> ')[1].splitlines()[1:]
  link=[(r,float(x),float(z),float(y)) for r,x,y,z in (p.split() for p in join if p.strip() and not p.startswith('#'))]
  assert link[0]==street[6] and len(link)==20
  both('0472-glass-arc',walk)
  both('0472-braces-spur-check',street)
  both('0472-north-canopy-arcade',list(map(W,MAIN[:-1]+SPINE[:5]+INNER[:8]))+walk+street[:6]+link)
  both('0472-0481-side-link',list(map(W,SIDE_WALK)))
  both('0472-0481-wing-loop',list(map(W,SPINE[5:10]+SIDE_WALK[::-1]+INNER[6:2:-1])))
if __name__=='__main__':write(Path(__file__).with_name('film-paths13.txt'))
