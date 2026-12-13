        piece(s<0?Piece::Eye_L:Piece::Eye_R);
        // The sclera, limbal ring and iris all follow the same curved socket.
        auto eye=[&](float u,float v,float d){
            float bulge=.0041f*(1-u*u*.83f-v*v*.49f);
            return face(s*(.0305f+.0174f*u),-.011f+.0093f*v+.0021f*u,bulge+d);
        };
        auto lid=[&](float t,float b){
            return eye(2*t-1,b*powf(std::max(0.f,sinf(pi*t)),.78f),0);
        };
        auto tone=[](Colour a,Colour b,float f){
            f=sat(f);Colour c=0;
            for(int k:{0,8,16})c|=Colour(((a>>k)&255)*(1-f)+((b>>k)&255)*f+.5f)<<k;
            return c;
        };
        const V3 gaze=safe(x*(s*.22f)-z,z*(-1));
        auto rim=[&](float t){
            float w=.00048f+.0023f*powf(sinf(t*3.01f),.78f)*t+.00096f*t;
            return lid(t,.995f)+y*w-z*.00021f;
        };
        for(int i=0;i<32;i++){
            float a=i/32.f,b=(i+1)/32.f;
            for(int j=0;j<8;j++){
                float c=-.84f+.23f*j;
                Colour col=tone(0xFFFBFF,0xC5B4D4,smooth((j-4)/3.f));
                quad({lid(a,c),gaze},{lid(b,c),gaze},{lid(b,c+.23f),gaze},{lid(a,c+.23f),gaze},col);
            }
            // The lower edge reuses the topmost sclera vertices, not an offset strip.
            flat(lid(a,1),lid(b,1),rim(b),rim(a),gaze,line);
            float wa=.00019f+.00053f*a*a,wb=.00019f+.00053f*b*b;
            flat(lid(a,-.84f),lid(b,-.84f),lid(b,-.84f)-y*wb,lid(a,-.84f)-y*wa,gaze,0x845F79);
        }
        struct Pigment{V3 pt;Colour c;};
        auto iris=[&](float r,float a){
            float cs=cosf(a),sn=sinf(a),u=-.045f+.505f*r*cs,v=.087f+.884f*r*sn;
            float f=std::pow(std::max(0.f,cosf(u*pi*.5f)),.78f);
            v=std::max(-.832f*f,std::min(v,.998f*f));
            Colour c=tone(0x3D3379,0x9480EB,smooth((.76f-v)*1.37f));
            c=tone(c,0x73DDEF,smooth((-v+.05f)*1.53f));
            float streak=(.5f+.5f*sinf(19*a+1.4f*sinf(7*a)))*smooth((.42f-v)*1.4f);
            c=tone(c,0xC4ECFF,.31f*streak*smooth((r-.45f)*4));
            c=tone(c,0x342B58,smooth((r-.79f)*5.6f));
            c=tone(c,0x211C44,1-smooth((r-.38f)*7));
            return Pigment{eye(u,v,.00036f+.00054f*(1-r*r)),c};
        };
        auto shaded=[&](Pigment a,Pigment b,Pigment c){
            V3 e=cross(b.pt-a.pt,c.pt-a.pt);
            if(dot(e,e)<1e-20f)return;
            if(dot(e,gaze)<0)std::swap(b,c);
            put({a.pt,gaze},a.c);put({b.pt,gaze},b.c);put({c.pt,gaze},c.c);
        };
        Pigment prev[49],next[49];
        for(float r:{0.f,.18f,.38f,.49f,.57f,.7f,.82f,.92f,1.f}){
            for(int j=0;j<=48;j++)next[j]=iris(r,(j%48)*pi/24);
            if(r>0)for(int j=0;j<48;j++){
                shaded(prev[j],next[j],next[j+1]);shaded(prev[j],next[j+1],prev[j+1]);
            }
            std::copy(next,next+49,prev);
        }
        auto light=[&](float u,float v,float w,float h,Colour col){
            auto pt=[&](float a){return eye(u+w*cosf(a),v+h*sinf(a),.00113f);};
            for(int k=0;k<24;k++)tri({eye(u,v,.00117f),gaze},{pt(k*pi/12),gaze},{pt((k+1)*pi/12),gaze},col);
        };
        light(-.045f+.183f*s,.414f,.122f,.203f,0xFFFFFF);
        light(-.045f+.023f*s,.627f,.039f,.062f,0xE8EEFF);
        light(-.045f-.21f*s,-.31f,.068f,.101f,0xDCFFFF);
        for(int j=0;j<3;j++){
            float t=.814f+.062f*j;
            V3 base=rim(t),tip=base+x*(s*(.0028f+.0008f*j))+y*(.0036f-.00042f*j);
            V3 prevA=rim(t-.021f),prevB=rim(t+.025f);
            for(int k=1;k<=5;k++){
                float u=k*.2f;
                V3 q=mix(base,tip,u)-y*(.00048f*sinf(pi*u));
                V3 w=(x*s-y*.69f)*(.00049f*(1-u));
                flat(prevA,prevB,q+w,q-w,gaze,line);prevA=q-w;prevB=q+w;
            }
        }
