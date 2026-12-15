"""Reconcile an unmodified Roam11.1 Campus.gxp with 14–15 Dec film observations."""
from layout import *
import argparse,subprocess,tempfile,importlib
from fittings import catalog
from slots import remap
ORIGINAL='a2c255e0a2227e4c2cac031adb9d909a0b858e37c262941331014be06815213d'
MESH='ddd5f9d7c20858c9c7e29e96d65e87347219af21ea9c228e22b627f516b3d7e5'
def repack(source,dst,updates,manifest):
 assert dst.resolve()!=source.resolve()
 tmp=dst.with_suffix('.wip')
 assert tmp.resolve()!=source.resolve()
 identity={};rawsig={}
 with tmp.open('wb') as f:
  f.write(struct.pack('<4sI',b'GXP9',0))
  for key,blob,raw in blocks(source):
   if key in updates:
    rawdata=updates[key].read_bytes()
    rawsig[key]=sha(rawdata);blob=xpress(rawdata);raw=len(rawdata);del rawdata
   identity[key]=[sha(blob),raw]
   f.write(struct.pack('<48sII',key.encode('ascii'),len(blob),raw));f.write(blob)
  f.seek(4);f.write(struct.pack('<I',len(identity)))
 seen={}
 for key,buf,raw in blocks(tmp):
  seen[key]=[sha(buf),raw]
  if key in rawsig:require(sha(xpress(buf,raw))==rawsig[key],'bad decompression')
 require(seen==identity and set(updates)==set(rawsig),'package contents differ')
 manifest.update(blocks=len(identity),unchanged=len(identity)-len(rawsig),updated=rawsig,sha256=file_sha(tmp))
 os.replace(tmp,dst)
def generate(src,dst,steps,check):
 raw=next(xpress(a,b) for k,a,b in blocks(src) if k=='campus.mesh')
 require(sha(raw)==MESH,'Wrong v11.1 base mesh')
 original=parse(raw);scene=remap(original);del original,raw
 m=Model(scene);catalog(m)
 m.stats.update(base_mesh=MESH,base_package=ORIGINAL,base_groups=sum(bool(len(b.t)) for b in scene),base_triangles=sum(len(b.t) for b in scene))
 for step in steps:
  print('Apply:',step,flush=True);importlib.import_module(step).edit(m)
 s=m.emit()
 if check:
  d=duplicates(s,True);m.stats['duplicate_clean']=d;print('Joined-face check',d,flush=True)
 s=[b for b in s if len(b.t)]
 m.stats['seam_charts']=restore_cut_charts(s)
 print('Local UV seams:',sum(m.stats['seam_charts'].values()),flush=True)
 blob=encode(s)
 m.stats.update(mesh_sha256=sha(blob),groups=len(s),triangles=sum(len(b.t) for b in s),stages=steps)
 dst.write_bytes(blob)
 print('Groups',len(s),'triangles',m.stats['triangles'],'sha',m.stats['mesh_sha256'],flush=True)
 if check:
  reopened=parse(dst.read_bytes())
  require(duplicates(reopened,False)['coincident']==0,'duplicates after round trip')
  require(encode(reopened)==blob,'mesh round trip')
 return m.stats
def run():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('source',type=Path);ap.add_argument('output',type=Path)
 ap.add_argument('--stages',default='bohui,atrium,basement,sport,entry,academy,perimeter')
 ap.add_argument('--quick',action='store_true',help='developer cameras: mesh only; not for release')
 ap.add_argument('--only-nav',action='store_true',help='use previously verified scene')
 ap.add_argument('--nav-builder',type=Path,default=Path('build/build_paths12.exe'))
 a=ap.parse_args();src=a.source.resolve();dst=a.output.resolve();folder=dst.parent
 require(src!=dst and file_sha(src)==ORIGINAL,'Expected a separate original Roam11.1 asset')
 folder.mkdir(parents=True,exist_ok=True)
 mesh=folder/'survey12.mesh';report=folder/'survey12.json'
 if a.only_nav:
  stats=json.loads(report.read_text('utf8'))
  require(file_sha(mesh)==stats['mesh_sha256'],'stale mesh')
 else:
  stats=generate(src,mesh,a.stages.split(','),not a.quick)
  report.write_text(json.dumps(stats,ensure_ascii=False,indent=2),'utf8')
 repl={'campus.mesh':mesh};draft=folder/'preview12.gxp' if not a.quick else dst
 repack(src,draft,repl,stats)
 if not a.quick:
  graph=folder/'footways12.bin'
  cmd=[str(a.nav_builder.resolve()),str(draft),str(graph)]
  print(subprocess.list2cmdline(cmd),flush=True);pr=subprocess.run(cmd)
  require(pr.returncode==0,'walk grid did not meet release checks')
  repl['footways.bin']=graph
  repack(src,dst,repl,stats)
  stats['nodes']=struct.unpack('<4sI',graph.read_bytes()[:8])[1]
  draft.unlink()
 stats.update(verified_navigation=not a.quick)
 report.write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n','utf8')
 print('PASS',dst,stats['sha256'],'unchanged',stats['unchanged'],'blocks; replaced:',stats['updated'],flush=True)
if __name__=='__main__':run()
