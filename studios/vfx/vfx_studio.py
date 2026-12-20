#!/usr/bin/env python3
"""Effect-specific, deterministic procedural flipbook generator for Sculta."""
from __future__ import annotations
import argparse, json, math, random, struct, zlib
from pathlib import Path
from typing import Iterable

PALETTES = {
 "fire":[(67,6,1),(177,26,3),(255,91,8),(255,180,42),(255,247,196)],
 "explosion":[(35,12,7),(133,31,6),(236,76,10),(255,164,45),(255,245,197)],
 "impact":[(56,22,7),(178,75,12),(255,175,46),(255,242,180)],
 "smoke":[(23,27,35),(59,67,77),(111,119,130),(173,177,183),(215,216,218)],
 "energy":[(4,18,77),(10,71,176),(25,172,251),(119,238,255),(241,255,255)],
 "magic":[(32,8,78),(97,23,163),(177,58,236),(239,145,255),(255,238,255)],
 "portal":[(1,27,49),(0,104,137),(0,204,195),(94,255,230),(229,255,253)],
 "lightning":[(11,26,88),(38,91,221),(121,189,255),(219,242,255),(255,255,255)],
 "spark":[(78,18,4),(198,57,8),(255,143,25),(255,221,108),(255,255,229)],
 "shockwave":[(55,45,28),(180,151,92),(247,220,158),(255,255,231)],
 "dust":[(46,38,29),(103,84,62),(167,145,114),(219,202,172)],
 "muzzle_flash":[(86,19,3),(221,67,5),(255,167,31),(255,247,205)],
 "water_splash":[(4,39,80),(10,101,166),(64,180,228),(178,239,255),(247,255,255)],
 "shield":[(7,37,88),(24,107,194),(76,207,255),(203,250,255)],
 "heal":[(7,65,43),(17,145,91),(103,238,153),(230,255,210)],
 "projectile_trail":[(7,24,92),(20,96,207),(67,189,255),(211,249,255)],
 "ice_burst":[(24,64,111),(80,157,217),(172,226,255),(246,255,255)],
 "poison":[(15,48,21),(43,125,35),(117,202,49),(218,255,139)],
}
DESC = {
 "fire":"Layered flame tongues, hot core and rising embers.",
 "explosion":"Hot flash, expanding pressure ring, rolling smoke and ballistic debris.",
 "impact":"Sharp contact flash, compressed shock ring and directional sparks.",
 "smoke":"Soft overlapping smoke volumes with billowing turbulence.",
 "energy":"Pulsing concentric energy bands, filaments and orbiting motes.",
 "magic":"Twisting arcane ribbons, orbiting motes and a luminous core.",
 "portal":"Layered portal rings with counter-rotating filaments.",
 "lightning":"Branching jagged electrical bolt, secondary forks and bright core.",
 "spark":"Directional ballistic streaks with hot heads and fading trails.",
 "shockwave":"Thin expanding pressure ring and soft atmospheric rim.",
 "dust":"Low outward-rolling ground dust and suspended grit.",
 "muzzle_flash":"Directional hot flash, flame petals and short sparks.",
 "water_splash":"Crown-shaped liquid burst, droplets and falling arcs.",
 "shield":"Protective dome ring with traveling energy ripples.",
 "heal":"Rising motes and spiral healing ribbons.",
 "projectile_trail":"Narrow luminous tapered trail with a bright leading core.",
 "ice_burst":"Radial crystalline shards and a cold expanding frost ring.",
 "poison":"Slow toxic vapor curls with drifting luminous bubbles.",
}
EMITTER = {
 "fire":([.45,1.2],[.7,2.8],[.4,1.1],26,0),"explosion":([.35,1.4],[7,22],[.25,1.8],0,42),
 "impact":([.12,.48],[9,25],[.15,.75],0,28),"smoke":([1.4,3.4],[.4,2.2],[1,2.8],8,5),
 "energy":([.4,1],[1,4],[.25,.9],0,18),"magic":([.5,1.4],[.5,2.5],[.2,.8],0,24),
 "portal":([1,2],[.2,1.2],[.5,1.4],14,0),"lightning":([.08,.24],[0,1],[.5,1.4],0,1),
 "spark":([.12,.6],[8,30],[.08,.35],0,36),"shockwave":([.22,.7],[6,18],[.6,2.4],0,1),
 "dust":([.8,2],[1,5],[.8,2.4],0,18),"muzzle_flash":([.04,.12],[1,5],[.4,1],0,1),
 "water_splash":([.35,1],[4,15],[.12,.65],0,32),"shield":([.35,.9],[.5,2.5],[.4,1.2],0,12),
 "heal":([.7,1.8],[.4,2.1],[.18,.6],0,26),"projectile_trail":([.16,.48],[3,9],[.12,.5],22,0),
 "ice_burst":([.28,.8],[4,14],[.1,.5],0,24),"poison":([1.2,2.8],[.2,1.5],[.3,1.1],12,8),
}
LOOPS={"energy","magic","portal","shield"}
PRESETS={k:{"colors":v,"blend":"alpha" if k in {"smoke","dust","poison"} else "additive",
 "description":DESC[k],"loop":k in LOOPS,
 "emitter":{"lifetimeSeconds":EMITTER[k][0],"speed":EMITTER[k][1],"size":EMITTER[k][2],"rate":EMITTER[k][3],"burstCount":EMITTER[k][4]}} for k,v in PALETTES.items()}
ENGINES=("generic","roblox","unity","unreal","godot","web")

def clamp(x,lo=0.0,hi=1.0): return max(lo,min(hi,x))
def ease(x): return 1-(1-clamp(x))**2.6
def _tint_color(c,t): return tuple(round(c[i]*t[i]/255) for i in range(3))
def blend(px,w,x,y,c,a,add=True):
 if x<0 or y<0 or x>=w or y>=w or a<=.001:return
 a=clamp(a);o=(y*w+x)*4
 if add:
  for k in range(3): px[o+k]=min(255,px[o+k]+round(c[k]*a))
  px[o+3]=max(px[o+3],round(a*255));return
 da=px[o+3]/255;oa=a+da*(1-a)
 if oa<=0:return
 for k in range(3):px[o+k]=round((c[k]*a+px[o+k]*da*(1-a))/oa)
 px[o+3]=round(oa*255)

def disc(px,w,cx,cy,rx,ry,col,strength,add=True,soft=2.8):
 if rx<=0 or ry<=0:return
 x0=max(0,int((cx-rx*1.8)*w));x1=min(w-1,int((cx+rx*1.8)*w)+1)
 y0=max(0,int((cy-ry*1.8)*w));y1=min(w-1,int((cy+ry*1.8)*w)+1)
 for y in range(y0,y1+1):
  ny=((y+.5)/w-cy)/ry
  for x in range(x0,x1+1):
   nx=((x+.5)/w-cx)/rx
   blend(px,w,x,y,col,strength*math.exp(-soft*(nx*nx+ny*ny)),add)

def ring(px,w,cx,cy,rx,ry,thick,col,strength,add=True,wobble=0,phase=0):
 pad=thick*2.7;x0=max(0,int((cx-rx-pad)*w));x1=min(w-1,int((cx+rx+pad)*w)+1)
 y0=max(0,int((cy-ry-pad)*w));y1=min(w-1,int((cy+ry+pad)*w)+1)
 for y in range(y0,y1+1):
  for x in range(x0,x1+1):
   dx=((x+.5)/w-cx)/rx;dy=((y+.5)/w-cy)/ry;ang=math.atan2(dy,dx)
   target=1+wobble*math.sin(ang*7+phase)
   d=abs(math.hypot(dx,dy)-target)*min(rx,ry)
   blend(px,w,x,y,col,strength*math.exp(-2.4*(d/thick)**2),add)

def line(px,w,a,b,width,col,strength,add=True):
 ax,ay=a[0]*w,a[1]*w;bx,by=b[0]*w,b[1]*w;r=max(.7,width*w)
 x0=max(0,int(min(ax,bx)-2.3*r));x1=min(w-1,int(max(ax,bx)+2.3*r)+1)
 y0=max(0,int(min(ay,by)-2.3*r));y1=min(w-1,int(max(ay,by)+2.3*r)+1)
 vx,vy=bx-ax,by-ay;l2=vx*vx+vy*vy
 for y in range(y0,y1+1):
  for x in range(x0,x1+1):
   q=clamp(((x+.5-ax)*vx+(y+.5-ay)*vy)/l2) if l2>1e-9 else 0
   d=math.hypot(x+.5-(ax+q*vx),y+.5-(ay+q*vy))
   blend(px,w,x,y,col,strength*math.exp(-2*(d/r)**2),add)

def polyline(px,w,pts,width,col,strength,add=True):
 for a,b in zip(pts,pts[1:]):line(px,w,a,b,width,col,strength,add)
def png_chunk(kind,data):return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
def encode_rgba_png(w,h,pixels):
 if w<=0 or h<=0 or len(pixels)!=w*h*4:raise ValueError("invalid RGBA dimensions")
 raw=b"".join(b"\0"+bytes(pixels[y*w*4:(y+1)*w*4]) for y in range(h))
 return b"\x89PNG\r\n\x1a\n"+png_chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+png_chunk(b"IDAT",zlib.compress(raw,6))+png_chunk(b"IEND",b"")

def particles(seed,n=48):
 r=random.Random(seed)
 return [(r.uniform(0,math.tau),r.uniform(.12,.9),r.uniform(.008,.028),r.uniform(-.2,.2),r.random(),r.uniform(.4,1)) for _ in range(n)]

def _hash_noise(ix,iy,iz,seed):
 n=(ix*0x8DA6B343 ^ iy*0xD8163841 ^ iz*0xCB1AB31F ^ seed*0x9E3779B1)&0xFFFFFFFF
 n=(n^(n>>16))*0x7FEB352D&0xFFFFFFFF
 n=(n^(n>>15))*0x846CA68B&0xFFFFFFFF
 n^=n>>16
 return (n&0xFFFFFF)/16777215.0

def _fade(v):return v*v*(3.0-2.0*v)
def _lerp(a,b,t):return a+(b-a)*t

def _noise3(x,y,z,seed):
 ix,iy,iz=math.floor(x),math.floor(y),math.floor(z)
 fx,fy,fz=_fade(x-ix),_fade(y-iy),_fade(z-iz)
 c=[]
 for dz in (0,1):
  for dy in (0,1):
   for dx in (0,1):c.append(_hash_noise(ix+dx,iy+dy,iz+dz,seed))
 x00=_lerp(c[0],c[1],fx);x10=_lerp(c[2],c[3],fx)
 x01=_lerp(c[4],c[5],fx);x11=_lerp(c[6],c[7],fx)
 return _lerp(_lerp(x00,x10,fy),_lerp(x01,x11,fy),fz)

def _fbm3(x,y,z,seed,octaves=4):
 total=weight=0.0;amp=.5;freq=1.0
 for octave in range(octaves):
  total+=_noise3(x*freq,y*freq,z*freq,seed+octave*1013)*amp
  weight+=amp;amp*=.5;freq*=2.0
 return total/max(weight,1e-9)

def _mix_color(a,b,t):
 t=clamp(t)
 return tuple(round(_lerp(a[i],b[i],t)) for i in range(3))

def _noise_grid(size,t,seed,mode):
 field=[]
 for gy in range(size):
  v=gy/max(size-1,1)
  row=[]
  for gx in range(size):
   u=gx/max(size-1,1)
   if mode=="flame":
    h=clamp((.94-v)/.82)
    a=_fbm3(u*5.3+.3,h*4.8,t*2.6+h*1.7,seed,4)
    b=_fbm3(u*10.5-2,h*8.0,t*4.1+h*2.2,seed+37,3)
   else:
    a=_fbm3(u*4.4+1.3,v*4.8,t*2.4,seed,4)
    b=_fbm3(u*9.2-2.0,v*8.1+1.0,t*4.8,seed+71,3)
   row.append((a,b))
  field.append(row)
 return field

def _sample_noise_grid(field,u,v):
 size=len(field);x=clamp(u)*(size-1);y=clamp(v)*(size-1)
 x0=int(x);y0=int(y);x1=min(size-1,x0+1);y1=min(size-1,y0+1);tx=x-x0;ty=y-y0
 return tuple(_lerp(_lerp(field[y0][x0][k],field[y0][x1][k],tx),_lerp(field[y1][x0][k],field[y1][x1][k],tx),ty) for k in (0,1))

def _render_flame_field(px,w,t,seed,colors):
 """Soft, advected flame density with multi-scale temporal turbulence."""
 c0,c1,c2,c3=colors[0],colors[len(colors)//3],colors[-2],colors[-1]
 noise_field=_noise_grid(min(w,128),t,seed,"flame")
 for y in range(int(w*.07),w):
  v=(y+.5)/w;h=clamp((.94-v)/.82)
  if h<=0:continue
  for x in range(w):
   u=(x+.5)/w
   n,n2=_sample_noise_grid(noise_field,u,v)
   center=.5+.026*math.sin(t*5.5+h*7.2+seed*.03)+.055*(n-.5)
   width=(.025+.17*math.sin(math.pi*(.12+.82*h)))*(0.78+.46*n2)
   d=abs(u-center)/(width+1e-6)
   irregular=0.10*(n2-.5)
   edge=clamp((1.0+irregular-d)/.34)
   alpha=edge*edge*(.30+.56*(1.0-h))*clamp((1.0-h*.12))
   if alpha<=.008:continue
   hot=clamp(1.0-d*.92+(.22*(n-.5)))
   col=_mix_color(c1,c2,clamp(h*.45+(1-hot)*.55))
   col=_mix_color(col,c3,hot*.82)
   if d<.24:col=_mix_color(col,(255,247,205),.65)
   blend(px,w,x,y,col,alpha,True)

def _render_cloud_field(px,w,name,t,seed,colors):
 """Deterministic turbulent density fields for smoke, ground dust and toxic vapor."""
 c0,c1,c2,c3=colors[0],colors[len(colors)//3],colors[2*len(colors)//3],colors[-1]
 noise_field=_noise_grid(min(w,128),t,seed,"cloud")
 for y in range(w):
  v=(y+.5)/w
  for x in range(w):
   u=(x+.5)/w
   n,detail=_sample_noise_grid(noise_field,u,v)
   if name=="smoke":
    h=clamp((.97-v)/.91)
    center=.5+.038*math.sin(t*3.4+h*5.7)+.036*(n-.5)
    spread=.035+.205*(h**.82)
    plume=math.exp(-((u-center)/(spread+1e-5))**2*1.6)*clamp((.99-v)/.12)
    billow=0.0
    for j,offset in enumerate((-.11,.04,.14,-.035)):
     cy=.25+j*.19+.025*math.sin(t*2.0+j*2.3+seed*.01)
     cx=center+offset*(.45+h*.5)+.045*math.sin(v*9+j*1.7+t*2)
     billow=max(billow,math.exp(-(((u-cx)/(.075+.065*h))**2+((v-cy)/(.13+.05*h))**2)*1.8))
    density=clamp(max(plume*.52,billow*.92)*(.48+n*.88+detail*.2)-.12)
    alpha=density*.47
    col=_mix_color(c0,c2,clamp(.18+h*.7+n*.16))
   elif name=="dust":
    spread=.10+.34*ease(t)
    center_y=.84-.095*ease(t)
    center_x=.5+.035*math.sin(t*3.0+v*5.0)
    shape=math.exp(-((u-center_x)/(spread+1e-5))**2*1.65-((v-center_y)/(.11+.08*ease(t)))**2*1.9)
    ridges=.64+.44*n+.30*detail
    density=clamp(shape*ridges)
    alpha=density*.42*(1.0-.22*t)
    col=_mix_color(c0,c2,clamp(.28+n*.52))
   else:
    # Three separated curling columns with a slower, organic drift.
    density=0.0
    for j,offset in enumerate((-.19,0.0,.19)):
     center=.5+offset+.045*math.sin(v*12.0+t*2.5+j*2.2)+.03*(n-.5)
     width=.035+.033*(.5+.5*math.sin(v*8.0+t*2.0+j))
     strand=math.exp(-((u-center)/(width+1e-5))**2*1.8)*clamp((.94-v)/.12)*clamp((v-.04)/.09)
     density=max(density,strand)
    bubbles=max(0.0,math.sin(u*83+v*59+t*7+seed)*.5+.5-.91)
    density=clamp(density*(.40+n*.8+detail*.35)+bubbles*.18)
    alpha=density*.46
    col=_mix_color(c1,c2,clamp(.2+n*.65))
   if alpha>.004:
    blend(px,w,x,y,col,alpha,False)
    if name=="poison" and detail>.63:
     blend(px,w,x,y,c3,(detail-.63)*.16,True)

def render_frame(name,w,t,seed,tc,spec):
 px=bytearray(w*w*4);colors=[_tint_color(c,tc) for c in PALETTES[name]]
 c0,c1,c2,c3=colors[0],colors[len(colors)//3],colors[2*len(colors)//3],colors[-1]
 add=PRESETS[name]["blend"]=="additive";e=ease(t)
 if name=="fire":
  _render_flame_field(px,w,t,seed,colors)
  disc(px,w,.5,.77,.19,.16,c1,.55,True)
  for i in range(7):
   ph=i*1.71+seed*.013;base=.34+i*.053
   h=.35+.16*(.5+.5*math.sin(ph));top=.79-h*(.65+.35*math.sin(t*5+ph));cx=base+.028*math.sin(t*6+ph)
   disc(px,w,cx,(top+.81)/2,.045,max(.07,(.81-top)*.6),c1,.44,True)
   disc(px,w,cx,(top+.75)/2,.025,max(.05,(.75-top)*.55),c2,.72,True)
   disc(px,w,cx,(top+.71)/2,.012,max(.04,(.71-top)*.5),c3,.82,True)
  for a,s,z,d,ph,life in spec[:18]:
   age=clamp((t+ph*.8)/life)
   if age<1:disc(px,w,.5+math.sin(a)*(.08+age*.18)+d*age*.4,.73-age*(.28+s*.22),z*(1-age*.5),z*1.7,c3,(1-age)*.9,True)
 elif name in {"explosion","impact","shockwave","muzzle_flash"}:
  strength=1-t
  if name in {"explosion","impact","shockwave"}:
   rad=.035+(.62 if name=="explosion" else .55)*e;thick=max(.009,.047*(1-t)+.008)
   ring(px,w,.5,.51,rad,rad*.78,thick,c2 if t<.38 else c1,strength*.98,True,.025,t*5)
   ring(px,w,.5,.51,rad*.96,rad*.75,thick*.34,c3,strength*.88,True)
  if name in {"explosion","impact","muzzle_flash"}:
   flash=1-ease(t/.28 if name!="muzzle_flash" else t/.24)
   disc(px,w,.5,.48,.17*(1+.5*t),.15*(1+.3*t),c1,flash*.52,True,2)
   disc(px,w,.5,.48,.075*(1+.3*t),.09*(1+.2*t),c3,flash*.95,True,2.4)
  if name=="explosion":
   for i in range(9):
    a=i*math.tau/9+.13*math.sin(seed+i)