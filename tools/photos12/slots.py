"""Authoring addresses shared by 11 and 11.1. Nothing from the older file
is loaded. 10 superseded panels are empty slots, never serialized. Keep the
replacement detailing and 24 context/street batches as independent objects."""
from layout import Batch,require
def remap(incoming):
 require(len(incoming)==2727,'Unexpected base draw groups')
 s=[None]*2703
 s[:697]=incoming[:697]
 s[705:995]=incoming[697:987]
 s[996]=incoming[987]
 s[998:2599]=incoming[988:2589]
 s[2599:]=incoming[2599:2703]
 s+=incoming[2589:2599]+incoming[2703:]
 require(len({id(b) for b in s if b is not None})==len(incoming),'incorrect slot map')
 for i,b in enumerate(s):
  if b is not None:continue
  h=incoming[0].header.copy()
  h[0]=0;h[3]=h[4]=0
  h[5]=h[6]=('retired%04d'%i).encode()
  s[i]=Batch(h,incoming[0].v[:0],incoming[0].t[:0])
 return s
