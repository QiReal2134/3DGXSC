        piece(Piece::Lips);
        for(int j=0;j<10;j++){
            auto lip=[&](float t,float v){
                float h=-.062f+.00245f*t*t+v*(1-t*t)*(.0019f+.00052f*sinf(2*pi*t));
                return face(s*.0137f*t,h,.0007f+.0014f*(1-t*t)*(1-v*v));
            };
            float a=j*.1f,b=a+.1f;
            flat(lip(a,0),lip(b,0),lip(b,1),lip(a,1),z*(-1),0xDC8E97);
            flat(lip(a,0),lip(b,0),lip(b,-1),lip(a,-1),z*(-1),0xF2ABAC);
            cord(lip(a,0),lip(b,0),.00051f,0x975C6C,4);
        }
