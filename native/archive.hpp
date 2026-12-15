#pragma once
// GXP8 / GXP9: little-endian {magic, count}, then {char name[48], size, unpacked, payload}.
// Host supplies world.hpp, windows.h, d3d11.h, wincodec.h and WRL::ComPtr.
// Link: -lcabinet -lwindowscodecs -lole32. No shell or temporary asset extraction.
#include <compressapi.h>
#ifndef COMPRESS_ALGORITHM_XPRESS_HUFF
// Older MinGW target macros hide the Windows 8+ compression declarations.
using DECOMPRESSOR_HANDLE=void*;
extern "C" BOOL WINAPI CreateDecompressor(DWORD,void*,DECOMPRESSOR_HANDLE*);
extern "C" BOOL WINAPI Decompress(DECOMPRESSOR_HANDLE,void*,SIZE_T,void*,SIZE_T,SIZE_T*);
extern "C" BOOL WINAPI CloseDecompressor(DECOMPRESSOR_HANDLE);
#define COMPRESS_ALGORITHM_XPRESS_HUFF 4
#endif

struct Archive7 {
private:
    struct Block { std::streamoff offset; u32 packed,raw; };
    std::unordered_map<string,Block> index;
    std::ifstream file;
    ComPtr<IWICImagingFactory> factory;
    static void check(HRESULT hr,const char* what){
        if(FAILED(hr)){
            std::ostringstream msg;msg<<what<<" (HRESULT 0x"<<std::hex<<static_cast<u32>(hr)<<")";
            throw std::runtime_error(msg.str());
        }
    }
    IWICImagingFactory* wic(){
        if(!factory)check(CoCreateInstance(CLSID_WICImagingFactory,nullptr,CLSCTX_INPROC_SERVER,
                    IID_PPV_ARGS(factory.GetAddressOf())),"Create WIC factory");
        return factory.Get();
    }
    static bool lightFile(const string& key){return key.size()>=6&&key.compare(key.size()-6,6,".light")==0;}
public:
    void open(const fs::path& p){
        std::ifstream input(p,std::ios::binary|std::ios::ate);
        if(!input)throw std::runtime_error("Cannot open Campus.gxp");
        const std::streamoff total=input.tellg();input.seekg(0);
        char magic[4]{};u32 n=0;
        read7(input,magic,4);read7(input,&n,4);
        if((std::memcmp(magic,"GXP8",4)&&std::memcmp(magic,"GXP9",4))||n==0||n>65536)throw std::runtime_error("Invalid GXP8 header");
        std::unordered_map<string,Block> blocks;blocks.reserve(n);
        for(u32 i=0;i<n;++i){
            char name[48]{};u32 size=0,unpacked=0;
            read7(input,name,sizeof(name));read7(input,&size,4);read7(input,&unpacked,4);
            const std::streamoff pos=input.tellg();
            if(!name[0]||!std::memchr(name,0,sizeof(name))||pos<0||pos>total||!size||
               size>0x40000000u||unpacked>0x40000000u||std::streamoff(size)>total-pos)
                throw std::runtime_error("Invalid GXP8 resource record");
            if(!blocks.emplace(name,Block{pos,size,unpacked}).second)throw std::runtime_error("Duplicate GXP8 name");
            input.seekg(pos+std::streamoff(size));
        }
        if(!input||input.tellg()!=total)throw std::runtime_error("GXP8 length mismatch");
        file=std::move(input);index=std::move(blocks);
    }
    vector<u8> read(const string& name){
        const auto it=index.find(name);
        if(it==index.end())throw std::runtime_error("Missing resource: "+name);
        const Block b=it->second;vector<u8> bytes(b.packed);file.clear();file.seekg(b.offset);
        read7(file,bytes.data(),bytes.size());
        if(!b.raw)return bytes;
        vector<u8> dst(b.raw);DECOMPRESSOR_HANDLE dec=nullptr;
        if(!CreateDecompressor(COMPRESS_ALGORITHM_XPRESS_HUFF,nullptr,&dec))
            throw std::runtime_error("Cannot create Cabinet XPRESS_HUFF decoder");
        SIZE_T count=0;
        const BOOL ok=Decompress(dec,bytes.data(),bytes.size(),dst.data(),dst.size(),&count);
        CloseDecompressor(dec);
        if(!ok||count!=dst.size())throw std::runtime_error("Decompression failed: "+name);
        return dst;
    }
    struct Pixels {UINT w=0,h=0;vector<u8> rgba;};
    ComPtr<ID3D11ShaderResourceView> texture(ID3D11Device* d,ID3D11DeviceContext* c,const string& name,bool srgb,bool mips){
        return decode(d,c,name,srgb,mips,read(name));
    }
    ComPtr<ID3D11ShaderResourceView> decode(ID3D11Device* d,ID3D11DeviceContext* c,const string& name,bool srgb,bool mips,vector<u8> bytes){
        if(!d||!c)throw std::runtime_error("Missing D3D11 device or context");
        mips=mips&&!lightFile(name);
        if(lightFile(name)&&bytes.size()>=8&&!std::memcmp(bytes.data(),"GXBC",4)){
            u32 size=0;std::memcpy(&size,bytes.data()+4,4);
            if(size<4||size>16384||(size%4)||bytes.size()!=8+size_t(size)*size)
                throw std::runtime_error("Invalid BC7 illumination atlas");
            D3D11_TEXTURE2D_DESC image{};image.Width=image.Height=size;
            image.ArraySize=image.MipLevels=image.SampleDesc.Count=1;
            image.Format=DXGI_FORMAT_BC7_UNORM;image.Usage=D3D11_USAGE_IMMUTABLE;
            image.BindFlags=D3D11_BIND_SHADER_RESOURCE;
            D3D11_SUBRESOURCE_DATA source{bytes.data()+8,size*4,0};
            ComPtr<ID3D11Texture2D> atlas;
            check(d->CreateTexture2D(&image,&source,atlas.GetAddressOf()),"BC7 atlas allocation");
            ComPtr<ID3D11ShaderResourceView> view;
            check(d->CreateShaderResourceView(atlas.Get(),nullptr,view.GetAddressOf()),"BC7 atlas view");
            std::cout<<"Linear light atlas "<<size<<"x"<<size<<" BC7 "<<(size_t(size)*size>>20)<<" MiB\n";
            return view;
        }
        return uploadPixels(d,c,pixels(name,bytes),srgb,mips);
    }
    Pixels pixels(const string& name,const vector<u8>& bytes){
        if(bytes.empty()||bytes.size()>0x40000000u)throw std::runtime_error("Bad bitmap: "+name);
        IWICImagingFactory* f=wic();
        ComPtr<IWICStream> stream;check(f->CreateStream(stream.GetAddressOf()),"Create WIC input");
        check(stream->InitializeFromMemory(const_cast<BYTE*>(bytes.data()),static_cast<DWORD>(bytes.size())),"WIC input buffer");
        ComPtr<IWICBitmapDecoder> decoder;
        check(f->CreateDecoderFromStream(stream.Get(),nullptr,WICDecodeMetadataCacheOnDemand,decoder.GetAddressOf()),"Decode image");
        ComPtr<IWICBitmapFrameDecode> frame;check(decoder->GetFrame(0,frame.GetAddressOf()),"Read image frame");
        UINT w=0,h=0;check(frame->GetSize(&w,&h),"Get image size");
        if(!w||!h||w>D3D11_REQ_TEXTURE2D_U_OR_V_DIMENSION||h>D3D11_REQ_TEXTURE2D_U_OR_V_DIMENSION)
            throw std::runtime_error("Invalid texture size: "+name);
        ComPtr<IWICFormatConverter> rgba;check(f->CreateFormatConverter(rgba.GetAddressOf()),"Create pixel converter");
        check(rgba->Initialize(frame.Get(),GUID_WICPixelFormat32bppRGBA,WICBitmapDitherTypeNone,nullptr,0.,
                               WICBitmapPaletteTypeCustom),"Convert to RGBA");
        const UINT row=w*4u;
        vector<u8> pixels(size_t(row)*h);
        check(rgba->CopyPixels(nullptr,row,static_cast<UINT>(pixels.size()),pixels.data()),"Read RGBA pixels");
        return {w,h,std::move(pixels)};
    }
    ComPtr<ID3D11ShaderResourceView> uploadPixels(ID3D11Device* d,ID3D11DeviceContext* c,const Pixels& p,bool srgb,bool mips=true){
        const auto& pixels=p.rgba;UINT w=p.w,h=p.h,row=w*4u;
        D3D11_TEXTURE2D_DESC info{};
        info.Width=w;info.Height=h;info.ArraySize=1;info.MipLevels=mips?0u:1u;
        info.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;
        info.SampleDesc.Count=1;info.Usage=D3D11_USAGE_DEFAULT;info.BindFlags=D3D11_BIND_SHADER_RESOURCE;
        if(mips){info.BindFlags|=D3D11_BIND_RENDER_TARGET;info.MiscFlags|=D3D11_RESOURCE_MISC_GENERATE_MIPS;}
        D3D11_SUBRESOURCE_DATA src{};src.pSysMem=pixels.data();src.SysMemPitch=row;
        ComPtr<ID3D11Texture2D> tex;
        check(d->CreateTexture2D(&info,mips?nullptr:&src,tex.GetAddressOf()),"Allocate D3D texture");
        if(mips)c->UpdateSubresource(tex.Get(),0,nullptr,pixels.data(),row,0);
        ComPtr<ID3D11ShaderResourceView> srv;
        check(d->CreateShaderResourceView(tex.Get(),nullptr,srv.GetAddressOf()),"Create texture view");
        if(mips)c->GenerateMips(srv.Get());
        return srv;
    }
    void save(const fs::path& p,const void* rgba,u32 w,u32 h,u32 pitch){
        if(!rgba||!w||!h||w>0x3fffffffu||pitch<w*4u||static_cast<uint64_t>(h)*pitch>0xffffffffull)
            throw std::runtime_error("Invalid PNG dimensions or stride");
        IWICImagingFactory* f=wic();
        ComPtr<IWICStream> stream;check(f->CreateStream(stream.GetAddressOf()),"Create WIC output");
        check(stream->InitializeFromFilename(p.c_str(),GENERIC_WRITE),"Open output PNG");
        ComPtr<IWICBitmapEncoder> png;
        check(f->CreateEncoder(GUID_ContainerFormatPng,nullptr,png.GetAddressOf()),"Create PNG encoder");
        check(png->Initialize(stream.Get(),WICBitmapEncoderNoCache),"Start PNG");
        ComPtr<IWICBitmapFrameEncode> frame;
        check(png->CreateNewFrame(frame.GetAddressOf(),nullptr),"Create PNG frame");
        check(frame->Initialize(nullptr),"Start PNG frame");check(frame->SetSize(w,h),"Set PNG dimensions");
        WICPixelFormatGUID format=GUID_WICPixelFormat32bppRGBA;
        check(frame->SetPixelFormat(&format),"Choose PNG pixel format");
        BYTE* raw=const_cast<BYTE*>(static_cast<const BYTE*>(rgba));
        if(IsEqualGUID(format,GUID_WICPixelFormat32bppRGBA)){
            check(frame->WritePixels(h,pitch,h*pitch,raw),"Write PNG pixels");
        }else{
            ComPtr<IWICBitmap> src;
            check(f->CreateBitmapFromMemory(w,h,GUID_WICPixelFormat32bppRGBA,pitch,h*pitch,raw,src.GetAddressOf()),"Get screenshot bitmap");
            ComPtr<IWICBitmapSource> converted;
            check(WICConvertBitmapSource(format,src.Get(),converted.GetAddressOf()),"Convert PNG pixel format");
            check(frame->WriteSource(converted.Get(),nullptr),"Write converted PNG pixels");
        }
        check(frame->Commit(),"Finish PNG frame");check(png->Commit(),"Finish PNG");
    }
};
