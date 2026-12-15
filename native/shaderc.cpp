#define NOMINMAX
#include <windows.h>
#include <d3dcompiler.h>
#include <fstream>
#include <iostream>
#include <string>
#include <iterator>
int main(){
 std::cout.setf(std::ios::unitbuf);
 std::ifstream f("shaders/scene.hlsl",std::ios::binary);std::string src((std::istreambuf_iterator<char>(f)),{});
 if(src.empty())return 2;
 std::ofstream output("build/shader7.inc");output<<"#pragma once\nnamespace shaders7 {\n";
 for(const std::string name:{"bladesVS","bladesPS","flatVS","coverVS","weatherVS","weatherPS","worldVS","shadowVS","movingVS","contactPS","shadowPS","skyPS","bouncePS","worldPS","temporalPS","meterPS","scatterPS","finishPS"}){
  std::cout<<"Compiling "<<name<<"\n";
  ID3DBlob *result=nullptr,*problem=nullptr;
  auto hr=D3DCompile(src.c_str(),src.size(),"shaders/scene.hlsl",nullptr,D3D_COMPILE_STANDARD_FILE_INCLUDE,name.c_str(),name.find("VS")!=std::string::npos?"vs_5_0":"ps_5_0",D3DCOMPILE_OPTIMIZATION_LEVEL3|D3DCOMPILE_ENABLE_STRICTNESS,0,&result,&problem);
  if(problem){std::cerr<<(const char*)problem->GetBufferPointer()<<"\n";problem->Release();}
  if(FAILED(hr))return 3;
  std::cout<<name<<" "<<result->GetBufferSize()<<"\n";
  auto b=(const unsigned char*)result->GetBufferPointer();
  output<<"alignas(16) const unsigned char "<<name<<"[]={";
  for(size_t n=0;n<result->GetBufferSize();n++){if(n%80==0)output<<"\n";output<<(int)b[n]<<',';}
  output<<"\n};\n";result->Release();
 }
 output<<"}\n";return 0;
}
