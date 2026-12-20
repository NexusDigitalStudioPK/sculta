#!/usr/bin/env python3
"""Effect-specific, deterministic procedural flipbook generator for Sculta."""
from __future__ import annotations
import argparse, json, math, random, struct, zlib
from pathlib import Path
from studios.media_policy import validate_final_media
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
    a=i*math.tau/9+.13*math.sin(seed+i);age=clamp(t*1.25+(i%3)*.08);r=.13+age*.33
    disc(px,w,.5+math.cos(a)*r,.5+math.sin(a)*r*.78,.11*(.4+age),.075*(.4+age),c0,(1-age)*.31,False)
  for a,s,z,d,ph,life in spec:
   age=clamp((t+ph*.3)/life)
   if age>=1:continue
   travel=(.08+s*.45)*age;x,y=.5+math.cos(a)*travel,.51+math.sin(a)*travel*.78
   col=c3 if ph<.42 else c2
   line(px,w,(x,y),(x-math.cos(a)*z*2.4,y-math.sin(a)*z*2.4),z*(1-age*.7),col,(1-age)*.95)
   disc(px,w,x,y,z*.9,z*.9,c3,(1-age)*.9,True)
  if name=="muzzle_flash":
   for i in range(7):
    a=-math.pi/2+(i-3)*.2+.08*math.sin(seed+i);ln=(.22+.1*(i%3))*(1-t)
    line(px,w,(.5,.66),(.5+math.cos(a)*ln,.66+math.sin(a)*ln),.045*(1-t)+.004,c2,.86*(1-t))
 elif name in {"smoke","dust","poison"}:
  _render_cloud_field(px,w,name,t,seed,colors)
  if name=="poison":
   for i,(a,sp,z,d,ph,life) in enumerate(spec[:14]):
    age=clamp((t+ph*.18)/life)
    if age<1:
     x=.5+math.cos(a+t*1.2)*(.07+age*.19);y=.76-age*.48+d*.05
     disc(px,w,x,y,z*.9,z*1.2,c3,(1-age)*.55,True)
 elif name in {"energy","shield"}:
  pulse=.5+.5*math.sin(t*math.tau)
  if name=="energy":
   for i,rad in enumerate((.22,.29,.38)):ring(px,w,.5,.5,rad,rad*.92,.012 if i else .024,c2 if i else c3,.65+.2*pulse,True,.045,t*math.tau*(i+1))
   for i in range(8):
    a=i*math.tau/8+t*2;line(px,w,(.5+math.cos(a)*.19,.5+math.sin(a)*.19),(.5+math.cos(a+.42)*.42,.5+math.sin(a+.42)*.42),.003,c3,.42)
   disc(px,w,.5,.5,.1,.1,c1,.45+.3*pulse,True)
  else:
   ring(px,w,.5,.5,.38,.38,.018,c2,.78,True,.02,t*math.tau);ring(px,w,.5,.5,.32,.32,.007,c3,.6,True,.01,-t*math.tau*1.4)
   for i in range(3):
    rad=.16+i*.085+.025*math.sin(t*math.tau+i);ring(px,w,.5,.5,rad,rad,.008,c3,.32,True)
   disc(px,w,.5,.5,.32,.32,c0,.08,False,1)
 elif name in {"magic","portal","heal"}:
  direction=-1 if name=="portal" else 1;base=.29 if name!="heal" else .22
  for strand in range(4 if name!="heal" else 3):
   pts=[]
   for j in range(42):
    u=j/41;a=direction*(t*math.tau+u*math.tau*1.45+strand*math.tau/4)
    r=base+.065*math.sin(u*math.tau*2+strand+t*math.tau)+(.035*u if name=="magic" else 0)
    pts.append((.5+math.cos(a)*r,.5+math.sin(a)*r*(.92 if name!="heal" else 1.25)))
   polyline(px,w,pts,.006 if strand else .011,c3 if strand==0 else c2,.78 if strand==0 else .42)
  ring(px,w,.5,.5,base,base,.012,c2,.55,True,.035,t*math.tau)
  for a,s,z,d,ph,life in spec[:22]:
   ang=a+direction*t*math.tau*(.45+s);r=base*(.72+.62*ph);x=.5+math.cos(ang)*r;y=.5+math.sin(ang)*r
   disc(px,w,x,y,z*.9,z*.9,c3,(.35+.65*(.5+.5*math.sin(t*math.tau*2+ph*19)))*.95,True)
  if name=="portal":disc(px,w,.5,.5,.19,.19,c0,.28,False,1);ring(px,w,.5,.5,.43,.43,.014,c1,.45,True,.02,-t*math.tau)
  if name=="heal":disc(px,w,.5,.5,.08,.12,c2,.35,True)
 elif name=="lightning":
  rng=random.Random(seed);start=(.48+.04*math.sin(t*4),.06);end=(.52+.08*math.sin(t*5.3),.93);pts=[start]
  for i in range(1,15):
   y=start[1]+(end[1]-start[1])*i/15;x=.5+.16*math.sin(i*2.6+t*2.4+seed*.1)*math.exp(-i/23)+rng.uniform(-.035,.035)+.012*math.sin(t*math.tau+i*1.4);pts.append((x,y))
  pts.append(end);polyline(px,w,pts,.024,c1,.48);polyline(px,w,pts,.007,c3,1)
  for branch in range(5):
   anchor=pts[2+branch*2];sgn=-1 if branch%2 else 1;p=[anchor]
   for j in range(1,5):p.append((anchor[0]+sgn*j*.045+rng.uniform(-.025,.025),anchor[1]+j*.055))
   polyline(px,w,p,.011,c2,.7*(1-t));polyline(px,w,p,.003,c3,.95*(1-t))
  disc(px,w,.5,.5,.22,.3,c2,(1-ease(t/.2))*.2,True)
 elif name=="spark":
  for a,s,z,d,ph,life in spec:
   age=clamp((t+ph*.12)/life)
   if age>=1:continue
   travel=age*(.12+s*.42);x=.5+math.cos(a)*travel+d*age*.1;y=.5+math.sin(a)*travel*.82+.35*age*age
   tail=(x-math.cos(a)*z*(3+s*3),y-math.sin(a)*z*(3+s*3)*.82)
   line(px,w,(x,y),tail,z*(1-age*.55),c2,(1-age)*.92);disc(px,w,x,y,z*.8,z*.8,c3,(1-age)*.95)
 elif name=="water_splash":
  # Broad impact body gives the event weight before the finer droplets resolve.
  pop=1.0-.42*t
  base=.74-.055*math.sin(t*math.pi)
  disc(px,w,.5,base,.20*pop,.115*pop,c1,.34*(1-t*.55),False,1.7)
  disc(px,w,.5,base-.025,.135*pop,.082*pop,c2,.44*(1-t*.5),True,2.2)
  disc(px,w,.5,base-.045,.074*pop,.055*pop,c3,.46*(1-t*.65),True,2.6)

  # Three overlapping crown sheets with a scalloped lip and bright foam edge.
  spread=.27+.17*ease(t)
  for layer in range(3):
   pts=[]
   for i in range(65):
    u=i/64
    x=.5+(u-.5)*spread*2
    scallop=math.sin(u*math.pi*9+t*2.4+layer*.45)
    y=base-(.16+layer*.045)*math.sin(u*math.pi)*(1-.28*t)+.018*scallop
    pts.append((x,y))
   width=.017-layer*.003
   polyline(px,w,pts,width,c1 if layer==0 else c2,(.56-layer*.11)*(1-t*.4),True)
   highlight=[(x,y-.012) for x,y in pts]
   polyline(px,w,highlight,max(.002,width*.24),c3,(.82-layer*.13)*(1-t*.45),True)

  # Tall separated water jets make the crown read at gameplay distance.
  for jet in range(7):
   side=(jet-3)/3
   start_x=.5+side*.065
   height=.20+.13*(1-abs(side))+.045*(jet%2)
   points=[]
   for step in range(18):
    u=step/17
    x=start_x+side*.065*u+.018*math.sin(u*math.pi*2+t*3+jet)
    y=base-.015-height*math.sin(u*math.pi*.5)+.055*u*u
    points.append((x,y))
   jet_width=.014 if jet in (2,3,4) else .009
   polyline(px,w,points,jet_width,c2,(.72-.16*abs(side))*(1-t*.45),True)
   polyline(px,w,[(x-.006,y-.004) for x,y in points],.0035,c3,.84*(1-t*.5),True)
   tx,ty=points[-1]
   disc(px,w,tx,ty,.018,.026,c3,.78*(1-t*.6),True,2.4)

  # Droplets launch over a wide upward arc, then fall under gravity.
  for i,(a,s,z,d,ph,life) in enumerate(spec):
   age=clamp((t+ph*.16)/life)
   if age>=1:continue
   direction=(i%2)*2-1
   vx=math.cos(a)*(.45+.55*abs(math.cos(a)))
   vy=-.45-abs(math.sin(a))*.72
   travel=.10+s*.22
   x=.5+direction*abs(vx)*travel*age+d*.06*age
   y=base-.10+vy*travel*age+.34*age*age
   radius=max(.004,z*(.65+.45*(1-age)))
   tail=(x-direction*radius*.45,y-radius*2.7)
   line(px,w,(x,y),tail,radius*.55,c2,(1-age)*.82,True)
   disc(px,w,x,y,radius*.72,radius*1.25,c3,(1-age)*.92,True,2.8)
   disc(px,w,x-radius*.22,y-radius*.22,radius*.22,radius*.38,c3,(1-age)*.48,True,2.5)

  # Bright foam beads and a low, expanding surface ripple.
  for i in range(18):
   angle=i*math.tau/18+t*.65
   radius=.11+.24*ease(t)+(i%3)*.012
   x=.5+math.cos(angle)*radius
   y=base+.035+math.sin(angle)*radius*.23
   bead=.006+(i%4)*.002
   disc(px,w,x,y,bead,bead*.72,c3,(1-t*.7)*.74,True)
  ring(px,w,.5,.79,.08+.28*ease(t),.045+.09*ease(t),.008,c2,(1-t)*.58,True)
  ring(px,w,.5,.80,.055+.24*ease(t),.022+.055*ease(t),.003,c3,(1-t)*.48,True)
 elif name=="ice_burst":
  rad=.07+.42*ease(t);ring(px,w,.5,.5,rad,rad*.9,.012,c2,(1-t)*.8)
  for i in range(12):
   a=i*math.tau/12+.07*math.sin(seed+i);ln=(.12+.18*(i%3)/2)*(1-.45*t)
   p0=(.5+math.cos(a)*.08,.5+math.sin(a)*.08);p1=(.5+math.cos(a)*(.08+ln),.5+math.sin(a)*(.08+ln));p2=(p1[0]+math.cos(a+.45)*.045,p1[1]+math.sin(a+.45)*.045)
   line(px,w,p0,p1,.008,c2,(1-t)*.8);line(px,w,p1,p2,.003,c3,(1-t)*.95)
  disc(px,w,.5,.5,.1*(1-t),.1*(1-t),c3,(1-t)*.7)
 elif name=="projectile_trail":
  x=.1+.78*t;y=.5+.035*math.sin(t*math.tau*2)
  for i in range(9):
   u=i/8;xx=x-u*.5;yy=y-.02*math.sin(u*5+t*4);r=.045*(1-u)+.004
   disc(px,w,xx,yy,r*1.8,r*.75,c1,(1-u)*.22,True);disc(px,w,xx,yy,r*.6,r*.3,c3,(1-u)*.55,True)
  disc(px,w,x,y,.035,.035,c3,.95,True)
 return px

def frame_quality(sheet,width,res,index,cols,padding=4):
 tile=res+2*padding;x0=index%cols*tile+padding;y0=index//cols*tile+padding;count=0;alpha_sum=0;sig=[]
 minx=miny=res;maxx=maxy=-1;edge=0
 for sy in range(0,res,max(1,res//16)):
  for sx in range(0,res,max(1,res//16)):sig.append(sheet[((y0+sy)*width+x0+sx)*4+3])
 for y in range(res):
  base=((y0+y)*width+x0)*4
  for x in range(res):
   a=sheet[base+x*4+3]
   if a:
    count+=1;alpha_sum+=a;minx=min(minx,x);maxx=max(maxx,x);miny=min(miny,y);maxy=max(maxy,y)
    if x==0 or y==0 or x==res-1 or y==res-1:edge+=1
 bbox=None if maxx<0 else [minx,miny,maxx-minx+1,maxy-miny+1]
 return {"nonTransparentPixels":count,"coverage":round(count/(res*res),5),"meanAlpha":round(alpha_sum/max(count,1)/255,5),
         "edgePixels":edge,"edgeCoverage":round(edge/max(count,1),5),"boundingBox":bbox,"signature":sig}

def profiles(preset,frames,cols,rows,fps,padding=4):
 loop=PRESETS[preset]["loop"];blend="Additive" if PRESETS[preset]["blend"]=="additive" else "Alpha";em=PRESETS[preset]["emitter"]
 return {
 "generic":{"renderer":"engine-neutral flipbook texture","frameGrid":[cols,rows],"fps":fps,"loop":loop,"blend":PRESETS[preset]["blend"],"framePaddingPixels":padding,"emitter":em},
 "roblox":{"service":"ParticleEmitter","flipbook":{"layout":"Custom" if cols not in (2,4,8) or rows not in (2,4,8) else f"Grid{cols}x{rows}","sizeX":cols,"sizeY":rows,"mode":"Loop" if loop else "OneShot","fps":min(fps,30),"framerateApplies":loop,"oneShotParticleLifetimeSeconds":None if loop else round(frames/min(fps,30),5),"blendFrames":True,"framePaddingPixels":padding},"blend":blend,"emitter":em},
 "unity":{"component":"ParticleSystem","textureSheetAnimation":{"enabled":True,"mode":"WholeSheet","tilesX":cols,"tilesY":rows,"timeMode":"FPS","fps":fps,"frameOverTime":[0,1],"framePaddingPixels":padding},"blend":blend,"emitter":em},
 "unreal":{"system":"Niagara","renderer":"Sprite Renderer","flipbookSubImageSize":[cols,rows],"playback":"Loop" if loop else "Once","fps":fps,"framePaddingPixels":padding,"materialBlend":blend,"emitter":em},
 "godot":{"node":"GPUParticles2D","texture":"RGBA flipbook","animation":{"columns":cols,"rows":rows,"fps":fps,"loop":loop,"framePaddingPixels":padding},"blend":"additive" if blend=="Additive" else "mix","emitter":em},
 "web":{"renderer":"Canvas2D/WebGL","texture":"RGBA flipbook","frameGrid":[cols,rows],"fps":fps,"loop":loop,"framePaddingPixels":padding,"blend":"lighter" if blend=="Additive" else "source-over","emitter":em}}

def preview_html(png,frames,cols,rows,res,fps,loop,padding=4):
 return f'''<!doctype html><meta charset="utf-8"><title>Sculta VFX preview</title><style>body{{background:#10151f;color:#edf3ff;font:14px system-ui;text-align:center}}canvas{{width:min(84vw,640px);background:conic-gradient(#283141 25%,#161d29 0 50%,#283141 0 75%,#161d29 0) 0 0/24px 24px;border:1px solid #53627a;border-radius:10px}}input{{width:min(84vw,640px)}}</style><h2>Sculta VFX preview</h2><canvas id="c" width="{cols*(res+2*padding)}" height="{rows*(res+2*padding)}"></canvas><p><button id="p">Pause</button> <input id="s" type="range" min="0" max="{frames-1}" value="0"></p><p>{frames} frames · {cols}×{rows} · {fps:g} FPS · {'loop' if loop else 'one-shot'}</p><script>const im=new Image();im.src={json.dumps(png)};const c=document.querySelector('#c'),x=c.getContext('2d'),s=document.querySelector('#s'),b=document.querySelector('#p');let f=0,last=0,run=true;function draw(){{x.clearRect(0,0,c.width,c.height);x.drawImage(im,f%{cols}*{res+2*padding}+{padding},Math.floor(f/{cols})*{res+2*padding}+{padding},{res},{res},0,0,c.width,c.height);s.value=f}}s.oninput=()=>{{f=+s.value;draw()}};b.onclick=()=>{{run=!run;b.textContent=run?'Pause':'Play'}};function tick(t){{if(run&&t-last>1000/{fps}){{f++;if(f>={frames})f={'f%'+str(frames) if loop else str(frames-1)};last=t;draw()}}requestAnimationFrame(tick)}}im.onload=()=>{{draw();requestAnimationFrame(tick)}}</script>'''

def generate_flipbook(preset,output_dir,frames=24,resolution=128,columns=4,seed=7,fps=24.0,engine="generic",tint=(255,255,255),padding=4):
 if preset not in PRESETS:raise ValueError(f"unknown VFX preset {preset!r}; choose from {', '.join(sorted(PRESETS))}")
 if not 2<=frames<=64:raise ValueError("frames must be in 2..=64")
 if not 32<=resolution<=2048:raise ValueError("resolution must be in 32..=2048")
 if not 1<=columns<=frames:raise ValueError("columns must be in 1..=frames")
 if not math.isfinite(fps) or not 0<fps<=120:raise ValueError("fps must be finite, > 0 and <= 120")
 if engine not in ENGINES:raise ValueError(f"engine must be one of: {', '.join(ENGINES)}")
 if len(tint)!=3 or any(not isinstance(c,int) or not 0<=c<=255 for c in tint):raise ValueError("tint must contain three integers in 0..255")
 if not isinstance(padding,int) or not 0<=padding<=32:raise ValueError("padding must be an integer in 0..32 pixels")
 rows=math.ceil(frames/columns);tile_size=resolution+2*padding;width=columns*tile_size;height=rows*tile_size
 max_pixels = int(__import__("os").environ.get("SCULTA_VFX_MAX_PIXELS", "32000000"))
 if max_pixels < 1_000_000 or max_pixels > 512_000_000:
  raise ValueError("SCULTA_VFX_MAX_PIXELS must be in 1,000,000..512,000,000")
 if width*height>max_pixels:raise ValueError(f"sprite sheet exceeds SCULTA_VFX_MAX_PIXELS budget ({width*height:,} > {max_pixels:,} pixels)")
 out=Path(output_dir);out.mkdir(parents=True,exist_ok=True);sheet=bytearray(width*height*4);spec=particles(seed)
 reports=[];frame_buffers=[];loop=PRESETS[preset]["loop"];em=PRESETS[preset]["emitter"]
 for idx in range(frames):
  t=idx/frames if PRESETS[preset]["loop"] else idx/max(frames-1,1)
  fr=render_frame(preset,resolution,t,seed,tint,spec);frame_buffers.append(bytes(fr));cx=idx%columns*tile_size+padding;cy=idx//columns*tile_size+padding
  for y in range(resolution):
   s=y*resolution*4;d=((cy+y)*width+cx)*4;sheet[d:d+resolution*4]=fr[s:s+resolution*4]
  reports.append(frame_quality(sheet,width,resolution,idx,columns,padding))
 path=out/f"{preset}_flipbook.png";path.write_bytes(encode_rgba_png(width,height,sheet))
 try:
  media_size_check=validate_final_media(path, f"{preset} VFX flipbook")
 except ValueError:
  # Never leave an undersized file in the output directory where it could be
  # mistaken for a usable final asset after a failed size-gate check.
  path.unlink(missing_ok=True)
  raise
 coverage=[r["coverage"] for r in reports];changed=sum(reports[i]["signature"]!=reports[i-1]["signature"] for i in range(1,len(reports)))
 frame_deltas=[sum(abs(a-b) for a,b in zip(frame_buffers[i],frame_buffers[i-1]))/(len(frame_buffers[i])*255) for i in range(1,len(frame_buffers))]
 loop_seam=(sum(abs(a-b) for a,b in zip(frame_buffers[-1],frame_buffers[0]))/(len(frame_buffers[0])*255)) if loop else None
 max_edge=max((r["edgeCoverage"] for r in reports),default=0.0)
 warnings=[]
 if not any(coverage):warnings.append("all frames transparent")
 if changed==0:warnings.append("sampled frames are identical")
 interior=coverage[1:-1] if len(coverage)>2 else coverage
 if min(interior,default=0)<.001:warnings.append("one or more interior frames are extremely sparse")
 if max(coverage,default=0)>.82:warnings.append("effect fills most of the tile; inspect clipping")
 if max_edge>.035:warnings.append("visible alpha reaches the frame boundary; inspect atlas clipping")
 if loop and loop_seam is not None and loop_seam>.105:warnings.append("loop seam differs visibly between final and first frame")
 if frame_deltas and max(frame_deltas)>.34:warnings.append("abrupt frame-to-frame change; inspect temporal flicker")
 manifest={"schemaVersion":2,"name":f"sculta_{preset}","studio":"sculta-vfx","preset":preset,"description":DESC[preset],"engineTarget":engine,"asset":path.name,"delivery":{"minimumMediaBytes":media_size_check["minimumBytes"],"mediaSizeCheck":media_size_check},
 "texture":{"format":"PNG","colorSpace":"sRGB","channels":"RGBA","alpha":"straight","premultiplied":False},
 "flipbook":{"frames":frames,"columns":columns,"rows":rows,"frameWidth":tile_size,"frameHeight":tile_size,"contentWidth":resolution,"contentHeight":resolution,"paddingPixels":padding,"fps":fps,"durationSeconds":round(frames/fps,5),"loop":loop,"playback":"Loop" if loop else "OneShot"},
 "rendering":{"blendMode":PRESETS[preset]["blend"],"softParticlesRecommended":preset in {"fire","smoke","dust","poison"},"renderer":"effect-specific layered CPU texture renderer"},
 "emitterDefaults":em,"engineProfiles":profiles(preset,frames,columns,rows,fps,padding),
 "quality":{"status":"pass" if not warnings else "review","coverage":{"min":min(coverage,default=0),"max":max(coverage,default=0),"mean":round(sum(coverage)/len(coverage),5)},"changedFrameTransitions":changed,"maxEdgeCoverage":round(max_edge,5),"meanFrameDelta":round(sum(frame_deltas)/max(len(frame_deltas),1),5),"maxFrameDelta":round(max(frame_deltas,default=0),5),"loopSeamMeanAbs":round(loop_seam,5) if loop_seam is not None else None,"warnings":warnings},
 "temporalQA":{"meanFrameDelta":round(sum(frame_deltas)/max(len(frame_deltas),1),5),"maxFrameDelta":round(max(frame_deltas,default=0),5),"loopSeamMeanAbs":round(loop_seam,5) if loop_seam is not None else None},
 "seed":seed,"tint":list(tint),"notes":["Flipbook and integration data only; this is not a native GPU particle project.","Match the engine material blend mode to the manifest, then tune scale and lighting in the actual level."]}
 mp=out/"effect.json";mp.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
 qa=out/"quality_report.json";qa.write_text(json.dumps({"preset":preset,"frameReports":[{k:v for k,v in r.items() if k!="signature"} for r in reports],"summary":manifest["quality"]},indent=2)+"\n",encoding="utf-8")
 pv=out/"preview.html";pv.write_text(preview_html(path.name,frames,columns,rows,resolution,fps,loop,padding),encoding="utf-8")
 if engine=="roblox":
  profile=manifest["engineProfiles"]["roblox"];layout=profile["flipbook"]["layout"]
  if loop:
   lifetime_min,lifetime_max=em["lifetimeSeconds"]
  else:
   lifetime_min=lifetime_max=frames/min(fps,30)
  lua=("return {\n"+f' Name = "sculta_{preset}", Texture = "rbxassetid://REPLACE_WITH_UPLOADED_ASSET_ID",\n'+
   f' FlipbookLayout = "{layout}", FlipbookMode = "{"Loop" if loop else "OneShot"}",\n'+f' FlipbookSizeX = {columns}, FlipbookSizeY = {rows}, FlipbookFramerate = {min(fps,30):g}, FlipbookBlendFrames = true,\n'+
   f' Rate = {em["rate"]}, BurstCount = {em["burstCount"]}, LifetimeMin = {lifetime_min}, LifetimeMax = {lifetime_max},\n'+
   f' SpeedMin = {em["speed"][0]}, SpeedMax = {em["speed"][1]}, BlendMode = "{PRESETS[preset]["blend"]}",\n}}\n')
  (out/"EffectConfig.lua").write_text(lua,encoding="utf-8")
 return {"png":str(path),"manifest":str(mp),"quality":str(qa),"preview":str(pv),"width":width,"height":height,"frames":frames,"engine":engine,"qualityStatus":manifest["quality"]["status"],"mediaSizeCheck":media_size_check}

def main(argv:Iterable[str]|None=None):
 p=argparse.ArgumentParser(description="Sculta VFX Studio: layered transparent game-effect flipbooks")
 sub=p.add_subparsers(dest="command",required=True);g=sub.add_parser("generate")
 g.add_argument("--preset",choices=sorted(PRESETS),default="explosion");g.add_argument("--output-dir",default="output/vfx")
 g.add_argument("--frames",type=int,default=24);g.add_argument("--resolution",type=int,default=128);g.add_argument("--columns",type=int,default=4)
 g.add_argument("--fps",type=float,default=24);g.add_argument("--seed",type=int,default=7);g.add_argument("--engine",choices=ENGINES,default="generic")
 g.add_argument("--tint",default="255,255,255");g.add_argument("--padding",type=int,default=4,help="transparent pixels around each frame for mip/filter bleed protection")
 a=p.parse_args(argv)
 try:print(json.dumps(generate_flipbook(a.preset,a.output_dir,a.frames,a.resolution,a.columns,a.seed,a.fps,a.engine,tuple(int(x.strip()) for x in a.tint.split(",")),a.padding),indent=2))
 except ValueError as e:p.error(str(e))
 return 0
if __name__=="__main__":raise SystemExit(main())
