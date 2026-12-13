"""Build the original three-bay portico mark at each Win32 icon size.
No dependencies or image files are read. DPI variants share the UI geometry."""
from pathlib import Path
from math import hypot
from struct import pack
def make(n):
    pixels=bytearray()
    mask=bytearray((n+31)//32*4*n)
    aa=4 if n<=64 else 3
    for y in range(n-1,-1,-1):
        for x in range(n):
            cnt=ink=0
            for b in range(aa):
                for a in range(aa):
                    u=(x+(a+.5)/aa)*100/n-50
                    v=(y+(b+.5)/aa)*100/n-50
                    if hypot(max(0,abs(u)-28),max(0,abs(v)-28))>20:continue
                    cnt+=1
                    w=2.12 if n>24 else 2.6
                    mark=abs(v-24)<w and abs(u)<36
                    if n<20:
                        radii=[10,27]
                    else:radii=[9.4,18.5,27.6]
                    for r in radii:
                        if v<1:mark |= abs(hypot(u,v-1)-r)<w
                        elif v<24:mark |= abs(abs(u)-r)<w
                    if mark:ink+=1
            t=(x*.26+y*.74)/n
            fg=(249,211,135);bg=(int(22-12*t),int(61-31*t),int(64-28*t))
            rgb=[(m*ink+k*(cnt-ink))//max(1,cnt) for m,k in zip(fg,bg)]
            pixels.extend([*reversed(rgb),round(cnt*255/(aa*aa))])
            if not cnt:mask[(n-1-y)*((n+31)//32*4)+x//8]|=1<<(7-x%8)
    return pack('<IiiHHIIiiII',40,n,n*2,1,32,0,len(pixels),0,0,0,0)+pixels+mask
sizes=(16,20,24,32,40,48,64,128,256)
header=pack('<HHH',0,1,len(sizes))
bodies=bytearray()
for n in sizes:
    data=make(n)
    header+=pack('<BBBBHHII',n%256,n%256,0,0,1,32,len(data),6+16*len(sizes)+len(bodies))
    bodies+=data
path=Path("build/campus.ico")
path.write_bytes(header+bodies)
print("Portico icon",sizes,"bytes",path.stat().st_size)
