"""Local/offline player build. Requires WinLibs MinGW-w64 (GCC 16), Windows SDK DXC, Python 3.11+."""
from pathlib import Path
import os, sys, shutil, subprocess
here=Path(__file__).resolve().parent
os.chdir(here)
def call(name, *args):
    print("==>", name, subprocess.list2cmdline(args), flush=True)
    proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if proc.stdout:
        sys.stdout.buffer.write(proc.stdout)
        sys.stdout.buffer.flush()
    proc.check_returncode()

Path("build").mkdir(exist_ok=True)
cpp=['g++','-std=c++17','-O3','-static','-s','-finput-charset=UTF-8','-fexec-charset=UTF-8','-Wl,--no-insert-timestamp','-Wl,--stack,33554432']
if '--player' not in sys.argv:
    dxc=shutil.which('dxc.exe')
    if not dxc:
        versions=sorted((Path(os.environ.get('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Windows Kits/10/bin').glob('*/x64/dxc.exe'))
        if not versions:raise SystemExit('Windows SDK x64 dxc.exe not found')
        dxc=str(versions[-1])
    call('shaderCompiler',*cpp,'-o','build/shaderc.exe','native/shaderc.cpp','-ld3dcompiler_47')
    call('sceneSM5','build/shaderc.exe')
    if Path('shaders/hybrid.hlsl').exists():
        with open('build/hybrid.inc','w',encoding='ascii',newline='\n') as h:
            h.write('#pragma once\nnamespace ray9 {\n')
            for e in ['Trace','Filter']:
                target='build/'+e+'.dxil'
                call('DXR'+e,dxc,'-E',e,'-T','cs_6_5','-O3','-HV','2021','-Ges','-WX','-Qstrip_debug','-Qstrip_reflect','-Fo',target,'shaders/hybrid.hlsl')
                code=Path(target).read_bytes()
                h.write('alignas(16) const unsigned char '+e+'[]={\n')
                for i in range(0,len(code),64):
                    h.write(','.join(map(str,code[i:i+64]))+',\n')
                h.write('};\n')
            h.write('}\n')
if '--shaders' not in sys.argv:
    call('portico',sys.executable,'-X','utf8','tools/app_icon.py')
    call('versionResource','windres','--codepage=65001','-i','native/campus.rc','-O','coff','-o','build/campus.res')
    extra=['build/campus.res']
    call('buildPlayer',*cpp,'-municode','-mwindows','-o','build/Player.exe','native/main.cpp',*extra,
         '-ld3d11','-ld3d12','-ldxgi','-lgdi32','-luser32','-lgdiplus','-lwindowscodecs','-lole32','-lcabinet','-luuid','-ldxguid','-lshell32','-lwinmm')
