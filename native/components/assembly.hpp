#pragma once
// Each piece owns a separate triangle list. Positions already share the
// same pose space, so stitching never requires a second bone transform.
enum class Piece : unsigned { Eye_L, Eye_R, Brow_L, Brow_R, Lips, FaceSkin, NeckSkin, Jacket, Badge, Trousers, Shoe_L, Shoe_R, Palm_L, Palm_R, HairCrown, HairFringe, HairLong, HairSides, HairPin, Horn_L, Horn_R, Fin_L, Fin_R, DragonTail, Count };
constexpr size_t pieceCount=static_cast<size_t>(Piece::Count);
constexpr const char* partName[]={"Eye_L", "Eye_R", "Brow_L", "Brow_R", "Lips", "FaceSkin", "NeckSkin", "Jacket", "Badge", "Trousers", "Shoe_L", "Shoe_R", "Palm_L", "Palm_R", "HairCrown", "HairFringe", "HairLong", "HairSides", "HairPin", "Horn_L", "Horn_R", "Fin_L", "Fin_R", "DragonTail"};
struct Corner7 {V3 p,n; Colour rgb; unsigned joint; V2 tex;};
struct Assembly {
    std::array<std::vector<Corner7>,pieceCount> meshes;
    std::array<V3,25> joints;
    unsigned joint=0;
    void begin(){joint=0;for(auto& part:meshes) part.clear();}
    void bind(unsigned id,V3 p){joints.at(id)=p;joint=id;}
    size_t compose(Sink sink, std::uint32_t mask=~0u)const{
        size_t count=0;
        for(size_t slot=0;slot<pieceCount;slot++){
            if(!(mask&(1u<<slot)))continue;
            const auto& list=meshes[slot];
            if(list.empty()||list.size()%3)throw std::runtime_error(partName[slot]);
            for(const auto& v:list)sink(v.p,v.n,v.rgb,v.tex,unsigned(slot));
            count+=list.size();
        }
        return count;
    }
};
static_assert(pieceCount<=32);
inline std::uint32_t activePieces=~0u;
inline void readParts(const fs::path& path){
    // Only optional accessories can be hidden through this local file.
    activePieces=~0u;
    std::ifstream file(path);
    std::string name;
    for(;file>>name;){
        if(name[0]=='#'){std::getline(file,name);continue;}
        for(auto key:{Piece::Fin_L,Piece::Fin_R,Piece::Horn_L,Piece::Horn_R,Piece::DragonTail,Piece::HairPin,Piece::Badge}){
            unsigned i=unsigned(key);if(name==partName[i])activePieces&=~(1u<<i);
        }
    }
}
