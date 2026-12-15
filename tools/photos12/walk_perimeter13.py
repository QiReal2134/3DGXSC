"""Deterministic real-body test inputs. View controls are not survey points."""
from fit13 import *
from niche13 import MAIN
def wr(to):
 def W(p,h=.173):return 'W',p[0],h,p[1]
 def f(x,z,h=.17):return 'F',x,h,z
 def g(p,h=.177):return 'G',p[0],h,p[1]
 with Path(to).open('w',encoding='ascii',newline='\n') as out:
  print('# frame x feet_y z. Model control samples. One spawn per route; no teleports after spawn.',file=out)
  def case(label,l):
   for rev in (False,True):
    print('>',label+('-back' if rev else ''),file=out)
    for q in (l[::-1] if rev else l):
     print(q[0],*(f'{v:.6f}' for v in q[1:]),file=out)
  north=list(map(W,SPINE[:6])); lane=list(map(W,INNER));cross=list(map(g,CROSS))
  case('0472-north-kerb',north);case('0472-inner',lane);case('0472-cross',cross)
  case('0472-north-to-dining',list(map(W,MAIN[:-1]))+north[:-1]+lane[:-1]+cross)
  case('0481-north-west-south',list(map(W,SPINE)))
  case('0481-west-to-slot',list(map(W,SPINE[5:17])))
  case('0481-south-return',list(map(W,SPINE[16:])))
  for k in (-.88,.88):
   flight=[W(nw(j+.5,k),nw_y(j+1)) for j in range(33)]
   case('0472-blue-lane%+.2f'%k,[W(nw(j,k)) for j in (-5,-1.2)]+flight+[W(nw(j,k),5.456) for j in (34,35.1,37.3,40.1)])
  for z in (-5.32,-6.34):
   flight=[f(-20.968-(j+.5)*9.742/24,z,-3.911+(j+1)*4.061/24) for j in reversed(range(24))]
   case('0481-exit-stair%.2f'%z,[f(x,z) for x in (-41.47,-39.78,-39.26,-37.,-35.15,-32.74,-31.02)]+flight+[f(-20.56,z,-3.911),f(-19.83,z,-3.911)])
  p=(20.85*cos(pi/20)*.5,8.25+20.85*cos(pi/20)*sin(pi/3)-RETREAT)
  u=rad(-pi/6);v=rad(pi/3)
  for s in [0.,-.86,.86]:
   path=[g(add(p,add(mul(u,s),mul(v,d))),.18 if d>1.73 else .237) for d in (4.42,3.24,2.,1.57,1.16,.83,.47,.07,-.46,-.91,-1.49)]
   case('0472-dining-door%+.2f'%s,path)
  case('0472-canopy-turn',[f(-5.45,-65.25),f(-5.27,-63.81),f(-5.23,-61.13),f(-3.38,-61.13),f(-1.65,-61.13),f(-1.65,-56.07)])
  case('0472-plinth-ramp',[f(-6.56,-56.727),f(-7.765,-58.162),f(-7.765,-59.773,.269),f(-7.765,-62.453,.461),f(-7.765,-66.714,.732)])
if __name__=='__main__':wr(Path(__file__).with_name('perimeter-paths13.txt'))
