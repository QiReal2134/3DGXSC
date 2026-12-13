        piece(s<0?Piece::Brow_L:Piece::Brow_R);
        for(int i=0;i<20;i++){
            float a=i/20.f,b=(i+1)/20.f;
            auto brow=[&](float t){return face(s*(.015f+.037f*t),.013f+.0045f*sinf(t*pi)+.002f*t,.0014f);};
            V3 A=brow(a),B=brow(b);
            flat(A,B,B+y*(.003f-.0027f*b),A+y*(.003f-.0027f*a),z*(-1),0x867398);
        }
