"""15 Dec perimeter reconciliation. Run after all v12 fixes and Academy."""
from fit13 import *
from importlib import import_module
def edit(m):
 palette13(m)
 for step in ('west13','cross13','north13','street13','niche13'):
  print('  +',step,flush=True)
  import_module(step).edit(m)
