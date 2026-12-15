// Run from the source directory. An optional path receives idle-pose vertices
// for export_avatars.py. The player itself never reads these temporary files.
#include "../native/world.hpp"
#include "../native/locomotion.hpp"
#include "../native/avatar.hpp"
using Body = walk7::Body;
struct Vertex { V3 p,n; V2 uv; unsigned rgb,id; };
static_assert(sizeof(Vertex)==40);
static std::vector<Vertex> mesh;
static void collect(V3 p,V3 n,unsigned c,V2 uv,unsigned id){mesh.push_back({p,n,uv,c,id});}
static void require(bool ok,const char* msg){if(!ok)throw std::runtime_error(msg);}
static bool finite3(V3 v){return std::isfinite(v.x)&&std::isfinite(v.y)&&std::isfinite(v.z);}
int main(int argc,char** argv)try{
    V3 a(-5,0,-5),b(5,0,-5),c(5,0,5),d(-5,0,5);
    physics7[0].push(a,b,c);physics7[0].push(a,c,d);physics7[0].build();
    const char* names[]={"uniform","aoi","gpt"};
    if(argc>1)fs::create_directories(argv[1]);
    mesh.reserve(163842);
    for(int id=0;id<3;id++){
        unsigned worst=0,minor=0;double ms=0;
        float y0=10,y1=-10,normalErr=0;
        Body p;p.avatar=id;p.first=false;p.feet={};p.viewH=0;p.heading=0;
        for(int k=0;k<64;k++){
            p.stride=2*PI7*k/16;p.heading=k?float(.3*k):0.f;
            p.speed=k==0?0:k<17?Body::walkSpeed:k<33?Body::sprintSpeed:1.f;
            p.pace=std::min(1.f,p.speed/3.4f);
            p.kickDelay=k>=33&&k<49?(49-k)*.51f/16.f:0.f;
            p.airBlend=k>=49?sinf((k-49)*PI7/14):0.f;
            p.grounded=k<49;p.vy=k<49?0:5.f*cosf((k-49)*PI7/14);
            p.landDip=k==63?-.041f:0;
            for(int n=0;n<5;n++)p.cloth.tick(1/120.f,p.speed,p.stride,p.vy);
            mesh.clear();
            auto t=std::chrono::steady_clock::now();
            makePerson10(p,nullptr,collect);
            if(k)ms+=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t).count();
            require(!mesh.empty()&&mesh.size()%3==0&&mesh.size()+3*2200<163842,"vertex budget");
            unsigned mask=0;
            for(const auto& v:mesh){
                require(v.id<24&&v.rgb<=0xffffff,"slot or colour");
                mask|=1u<<v.id;
                require(finite3(v.p)&&finite3(v.n)&&std::isfinite(v.uv.x)&&std::isfinite(v.uv.y),"non-finite");
                require(dot(v.p,v.p)<5.f,"bounds");
                float err=fabsf(dot(v.n,v.n)-1);
                normalErr=std::max(normalErr,err);
                require(err<.006f,"normal length");
                if(!k){y0=std::min(y0,v.p.y);y1=std::max(y1,v.p.y);}
            }
            for(size_t i=0;i<mesh.size();i+=3){
                const auto& a=mesh[i];const auto& b=mesh[i+1];const auto& c=mesh[i+2];
                require(a.id==b.id&&a.id==c.id,"mixed material triangle");
                V3 f=cross(b.p-a.p,c.p-a.p);
                if(dot(f,f)<1e-18f)++minor;
            }
            require((mask&0xffffu)==0xffffu,"body material coverage");
            if(id==2)require(mask==0xffffffu,"GPT pieces");
            worst=std::max(worst,unsigned(mesh.size()/3));
            if(!k){
                require(y0>-.04f&&y0<.07f&&y1>1.6f&&y1<1.9f,"idle stance");
                std::cout<<names[id]<<" idle="<<mesh.size()/3<<" y=["<<y0<<","<<y1<<"] slots=0x"<<std::hex<<mask<<std::dec<<std::endl;
                if(argc>1){
                    std::ofstream f(fs::path(argv[1])/(std::string(names[id])+".bin"),std::ios::binary);
                    f.write(reinterpret_cast<const char*>(mesh.data()),mesh.size()*sizeof(Vertex));require(bool(f),"write vertices");
                }
            }
        }
        std::cout<<" peak_triangles="<<worst<<" normal_max_sq_error="<<normalErr<<" precision_slivers="<<minor
                 <<" mean_mesh_ms="<<std::fixed<<std::setprecision(3)<<ms/63<<std::defaultfloat<<std::endl;
    }
    std::cout<<"PASS 3 x 64 poses (idle/walk/sprint/kick/air/landing); finite geometry, UVs, normals, slots, budget and stance.\n";
    return 0;
}catch(const std::exception& e){std::cerr<<"FAIL: "<<e.what()<<'\n';return 1;}
