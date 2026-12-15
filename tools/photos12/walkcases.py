"""Independent physical paths through the observed connections (Y up)."""
from bohui import point,h
from layout import *
from sport import AA,R,BB
def W(x,z,y=5.485):return ('W',x,y,z)
def f(x,z,y=5.506):return ('F',x,y,z)
def g(a,r=19.49):return ('G',r*cos(a),5.452,8.25+r*sin(a))
def b(x,z,y=-3.95):return f(x,z,y)
def at1(x,z):return W(x,z,.25)
def low(x,z):return W(x,z,-4.25)
def writeline(file,name,p):
 print('>',name,file=file)
 for coord in p:
  print(coord[0],*(f'{v:.5f}' for v in coord[1:]),file=file)
def run(to):
 with Path(to).open('w',encoding='ascii') as out:
  def case(label,p,reverse=False):
   writeline(out,label,p)
   if reverse:writeline(out,label+'-return',p[::-1])
  # Stair lane samples at tread centres; the landing is level for 2.06 m.
  def fly(v):
   return [W(*point(j+.49,v),h(j+1)) for j in range(33)]
  outside=[W(8.50,-26.7,.227),W(6.51,-27.415,.227)]
  end=[W(-10.21,-31.409,5.457),W(-12.421,-32.83,5.457),g(.995)]
  track=[g(a) for a in np.linspace(1.10,2.08,12)]
  D1=[f(r*cos(AA),-25.5+r*sin(AA)) for r in (27.11,25.49,22.166,20)]
  case('0405-0406-garden-ring-D',outside+fly(0)+end+track+D1,True)
  for v in [-1.32,1.32]:case('0406-stair-lane'+str(v),fly(v),True)
  case('0406-ring-basket-hall',[g(2.085,r) for r in (19.58,17.46,16.472,15.09,13.067,11.554,10.642)],True)
  case('0406-east-hall',[g(.63,r) for r in (19.69,17.53,16.23,14.89,13.17,11.781,10.645)],True)
  case('0417-19-class-to-track',[W(17.87,-18.272),W(17.87,-12.27),W(14.75,-12.017),W(11.239,-12.017),W(7.14,-12.017),W(-13.41,-12.025),W(-15.55,-12.046),W(-18.36,-11.39)],True)
  # A front/rear loop in both middle-wing rooms at both elevations.
  for dy in [0,4]:
   y=5.485+dy
   for dx in [0,11.30]:
    label=str((2+dy//4)*100+3+int(dx>0))
    path=[W(x+dx,z,y) for x,z in [(17.87,-13.59),(17.87,-16.45),(17.87,-18.004),(17.87,-19.37),(25.75,-19.37),(25.75,-16.34),(25.75,-13.59)]]
    case('0456-two-doors-'+label,path,True)
    case('0456-rear-teacher-desk-'+label,[W(x+dx,z,y) for x,z in [(17.87,-13.63),(17.87,-16.691),(17.87,-18.221),(17.877,-19.371),(17.80,-21.477)]],True)
   for x in [14.96,24.136,33.112]:
    case('0418-gallery-'+str(x)+'-'+str(dy),[W(x,z,y) for z in [-13.996,-11.879,-10.39,-9.73]],True)
   case('0418-corridor-'+str(dy),[W(x,-13.175,y) for x in [11.585,17.717,25.818,29.411,38.551,42.061]],True)
  case('0417-exit6-front',[W(25.75,-18.06),W(25.75,-14.303),W(14.917,-13.431),W(12.334,-12.127),W(10.15,-12.01),W(7.017,-12.016)],True)
  # Exit B, south stairs, lower gallery and the L terraces.
  arch=[f(22.45,BB),f(25.47,BB),W(-3.46,18.90),W(-1.437,18.90),W(9.915,18.90),W(13.875,18.90),W(23.61,18.90),W(24.627,20.35),W(24.627,27.147)]
  flight=[W(22.05,27.147),W(19.55,27.147),W(15.175,27.147,4.17625),W(15.175,25.053,4.17625),W(19.993,25.053,2.8675),W(19.993,27.147,2.8675),W(15.175,27.147,1.55875),W(15.175,25.053,1.55875),at1(22.05,25.053),at1(24.686,25.053)]
  upper=[]
  for y in (5.485,9.485,13.485,17.485):
   upper.extend([W(22.253,25.053,y),W(15.165,25.053,y+2),W(15.165,27.147,y+2),W(22.253,27.147,y+4)])
  case('south-2F-to-6F',upper,True)
  terrace=[at1(24.69,16.3),at1(25.037,13.201),at1(24.21,11.992),low(24.21,3.05),low(22.71,2.64),low(6.28,2.64),low(3.761,2.60),b(36.93,-12.76,-4.25),b(34.69,-13.43),b(27,-13.45),b(13,-13.49),b(10,-13.46),b(7.88,-11.31,-3.911),b(7.77,-6.04,-3.911)]
  up=[b(8.664,-6.04,-3.911),b(18.508,-6.04,.175),b(24.322,-5.506,.176),b(26.811,-5.406,.154),b(30.825,-5.406,.165)]
  case('0421-B-stair-atrium-TT-yellow-street',arch+flight+terrace+up,True)
  case('0421-B-to-south',arch,True)
  case('0421-south-stair',flight,True)
  case('0421-porch-to-basket',terrace,True)
  case('0421-near-yellow-stair',[b(7.777,-6.04,-3.911)]+up,True)
  case('0422-west-yellow-stair',[b(-19.356,-6.352,-3.911),b(-20.69,-6.352,-3.911),b(-30.965,-6.352,.15),b(-34.18,-5.81,.15)],True)
  case('0422-raincourt-full-length',[b(13.485,-13.51),b(9.465,-13.52),b(7.536,-12.21,-3.911),b(3.581,-11.679,-3.911),b(-20.580,-11.679,-3.911),b(-22.44,-12.361,-3.911)],True)
  case('0423-road-below-B',[b(31.717,6.096,.165),b(31.682,1.61,.165),b(30.824,-5.25,.165),b(30.667,-12.747,.165),b(30.33,-22.02,.165),b(29.5,-31.23,.16)],True)
  case('0421-view-below-B',[W(6.85,23.782,.166),W(7.406,28.19,.166),W(7.096,34.41,.166),W(8.38,40.923,.166),W(8.624,45.861,.166)],True)
  def street(x,z):return b(x,z,.156)
  case('0423-garden',[street(30.885,-13.83),street(29.72,-12.463),street(29.031,-11.873)],True)
  pool=[b(22.53,3.08),b(22.53,4.033),street(22.53,14.756),street(22.641,16.119),street(25.198,16.146),street(27.455,15.962)]
  arcade=[street(27.516,8.101),street(27.433,4.095),street(27.264,.64),street(27.269,-5.423),street(27.269,-7.873),street(27.253,-8.859)]
  small=[b(27.253,-9.632,.267),b(27.253,-11.696,.61),b(27.253,-13.802,.267),street(27.257,-14.989)]
  # The tile strip rounds the grille on the *outside*, via the apron.
  turn=[street(28.368,-14.994),street(29.398,-15.061),street(29.573,-16.452),street(29.501,-18.94)]
  blue=[street(27.298,-18.947),b(26.604,-19,.214),b(25.218,-19,.24),b(22.32,-19,.236)]
  case('0423-pool-stair',pool,True)
  case('0423-0424-pool-arcade-whitebridge-blue',pool+arcade+small+turn+blue,True)
  case('0424-enter-blue',[street(31.341,-18.937)]+blue,True)
  case('0424-whitebridge-turn-door',small+turn+blue,True)
  case('0424-small-bridge',arcade[-2:]+small,True)
  case('0423-upper-rail',[street(27.557,16.35),street(25.266,16.066),street(25.129,14.033),street(25.098,9.011),street(25.12,5.715),street(27.06,4.846)],True)
  def E(x,z):return W(x,z,.588)
  def P(x,z):return W(x,z,.217)
  enter=[E(31.03,-52.048),E(31.03,-53.827),E(31.03,-55.235)]
  slope=[P(25.225,-44.86),P(25.225,-45.857),E(25.225,-51.434),E(27.268,-51.559),E(28.247,-51.588),E(28.237,-54.813),E(28.104,-56.382)]
  main=[P(35.477,-44.776),P(31.094,-48.694)]+enter
  stair=[E(27.945,-56.515),E(26.967,-57.112),E(24.389,-57.853),E(23.682,-59.378),E(23.706,-61.108),W(23.72,-66.693,3.0365),W(25.75,-66.693,3.0365),W(25.766,-60.987),W(25.766,-59.872),W(29.872,-59.736),W(39.29,-59.891)]
  case('0403-bozhi-ramp-piano',slope,True)
  case('0403-bozhi-main-piano-stair',main+stair,True)
  case('0403-main-steps',main,True)
  case('0403-stair-piano',stair,True)
  case('0403-west-side-passage',[E(31.03,-55.235),E(27.904,-56.711),E(24.478,-57.872),E(23.429,-60.051),E(21.498,-60.092),E(18.137,-59.962),E(16.581,-58.453)],True)
  case('0403-mezzanine',[W(19.035,-58.592),W(24.684,-59.686),W(27.328,-59.926),W(34.968,-59.957),W(38.291,-59.782),W(43.399,-58.226)],True)
  case('0403-side-doors',[E(28.23,-52.02),E(28.23,-55.51),E(33.83,-55.51),E(33.83,-52.02)],True)
if __name__=='__main__':run(sys.argv[1])
