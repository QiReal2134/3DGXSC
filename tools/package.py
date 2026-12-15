"""Make an offline Windows x64 folder and root-level ZIP, without overwriting a release."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import struct
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def digest(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def inventory(exe, scene, report):
    with exe.open("rb") as f:
        require(f.read(2)==b"MZ", "missing player")
        f.seek(60)
        f.seek(struct.unpack("<I",f.read(4))[0])
        require(f.read(6)==b"PE\0\0\x64\x86", "not an x64 PE player")
    with scene.open("rb") as f:
        require(f.read(4)==b"GXP9", "missing GXP9")
    from check_survey12 import inspect
    audit = inspect(scene, report)
    print("Verified v13 scene:", audit["sha256"], audit["geometry"], audit["navigation"], flush=True)
    files = {"3DGXSC.exe":exe,"Campus.gxp":scene}
    for name in ("hide-parts.txt","开始漫游.txt","surfaces/manifest.json","surfaces/SOURCES.md"):
        files[name]=ROOT/name
    for cloth in ("Jacket","Trousers"):
        for layer in ("color","rough","normal"):
            key=f"fabric/{cloth}.{layer}.png"
            files[key]=ROOT/key
    manifest = json.loads(files["surfaces/manifest.json"].read_text("utf8"))
    seen=set()
    for row in manifest["files"]:
        key=row["path"]
        src=(ROOT/key).resolve()
        require(src.is_relative_to(ROOT) and src.relative_to(ROOT).as_posix()==key and
                key not in seen and key not in files, f"invalid manifest entry: {key}")
        require(src.stat().st_size==row["bytes"] and digest(src)==row["sha256"], f"bad material: {key}")
        require(row["scope"] in {"player","source"}, f"unknown scope: {key}")
        if row["scope"]=="player":
            require(key.startswith("surfaces/"),"runtime surface outside library")
            files[key]=src
        seen.add(key)
    require(sum(k.startswith("surfaces/") for k in files)==79 and
            {"surfaces/changan_chalk.jpg","surfaces/campus_notices.jpg"}.issubset(files),
            "incomplete surface library")
    for k,src in files.items():
        require(src.is_file() and src.stat().st_size>0, f"missing {k}")
    return files


def build(exe, scene, report, directory, archive):
    directory=directory.resolve()
    archive=archive.resolve()
    require(not directory.exists() and not archive.exists(), "use unused output paths")
    require(not archive.is_relative_to(directory) and not directory.is_relative_to(archive),
            "ZIP and directory must be distinct")
    files=inventory(exe,scene,report)
    expected={k:digest(p) for k,p in files.items()}
    directory.parent.mkdir(parents=True,exist_ok=True)
    archive.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory.parent) as temp, \
         tempfile.TemporaryDirectory(dir=archive.parent) as packing:
        stage=Path(temp)/"v13"
        stage.mkdir()
        for name,src in sorted(files.items()):
            dst=stage/name
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,dst)
            require(digest(dst)==expected[name],f"copy changed {name}")
        sums=stage/"SHA256SUMS.txt"
        sums.write_text("".join(f"{expected[k]}  {k}\n" for k in sorted(files)),encoding="utf8",newline="\n")
        expected[sums.name]=digest(sums)
        tmp=Path(packing)/"release.zip"
        with zipfile.ZipFile(tmp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for name in sorted(expected):
                z.write(stage/name,name)
        with zipfile.ZipFile(tmp) as z:
            require(z.namelist()==sorted(expected), "package inventory changed")
            for name,sha in expected.items():
                with z.open(name) as f:
                    require(hashlib.file_digest(f,"sha256").hexdigest()==sha, f"ZIP mismatch: {name}")
        require(not directory.exists() and not archive.exists(), "release path in use")
        os.rename(stage,directory)
        os.rename(tmp,archive)
    for name in ("3DGXSC.exe","Campus.gxp","SHA256SUMS.txt"):
        print(expected[name], name)
    print(digest(archive), archive)
    print("PASS",directory,len(expected),"files",archive.stat().st_size,"bytes")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe",type=Path,default=ROOT/"build/Player.exe")
    parser.add_argument("--scene",type=Path,default=ROOT/"build/Campus.gxp")
    parser.add_argument("--report",type=Path,default=ROOT/"build/survey12.json")
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--zip",type=Path,required=True)
    args=parser.parse_args()
    build(args.exe,args.scene,args.report,args.out,args.zip)
