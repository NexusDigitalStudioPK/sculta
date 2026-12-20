#!/usr/bin/env python3
"""Layered procedural game-audio synthesis for Sculta (standard library only).

Outputs a mono 16-bit WAV for clean 3D engine spatialization plus separate
layer stems, recipe metadata and objective signal QA. It is not recorded Foley.
"""
from __future__ import annotations
import argparse, json, math, random, wave
from array import array
from pathlib import Path
from studios.media_policy import minimum_duration_seconds, validate_final_media
from typing import Iterable

PRESETS = {
 "laser":"Fast pitch-swept electronic shot with a bright crack and resonant tail.",
 "explosion":"Sub impact, filtered blast noise, debris and low-frequency decay.",
 "impact":"Sharp contact transient, tuned low body and gritty material texture.",
 "whoosh":"Band-limited rushing air with a shaped pitch and amplitude sweep.",
 "magic":"Inharmonic shimmer, soft tonal bed and delayed sparkle.",
 "powerup":"Rising harmonic charge with a bright terminal accent.",
 "pickup":"Short two-note confirmation chime with harmonic partials.",
 "footstep":"Low contact thud, material grit and a short body resonance.",
 "electric":"Pulsed electrical tone, crackle and bright noisy arcing.",
 "sword_slash":"Fast airy blade sweep with a sharp metallic edge.",
 "sword_clash":"Metallic strike transient, inharmonic ring and low collision body.",
 "shield_block":"Damped low impact with a resonant protective-metal shimmer.",
 "gunshot":"Dry broadband crack, low thump and short mechanical tail.",
 "ricochet":"Bright falling metallic ping with a short Doppler-like sweep.",
 "dash":"Fast air displacement with a compact low-end push.",
 "jump":"Short upward body tone and airy launch transient.",
 "land":"Weighted landing thump with surface grit and low resonance.",
 "teleport":"Reverse-like airy swell followed by a bright spatial snap.",
 "portal_open":"Low resonant swell and layered shimmering energy.",
 "heal":"Soft ascending harmonic chime and sparkling tail.",
 "damage":"Short distorted hit with noisy edge and dark body.",
 "death":"Descending dark tonal fall with a low resonant tail.",
 "ui_click":"Short dry tactile click with a subtle high tick.",
 "ui_confirm":"Bright two-tone confirmation with a short decay.",
 "ui_error":"Compact descending dissonant pair.",
 "coin":"Bright metallic coin ping with inharmonic partials.",
 "chest":"Low creak-like sweep and bright treasure chime.",
 "water_splash":"Broad filtered splash, droplets and resonant liquid plips.",
 "thunder":"Low rolling rumble and noisy crack.",
 "wind":"Soft filtered broadband wind with slow modulation.",
 "ice":"Cold brittle crack, crystalline partials and tiny fragments.",
 "poison":"Bubbly resonant pulses and filtered low fizz.",
 "monster_growl":"Synthetic formant-like growl with rough low modulation.",
 "footstep_grass":"Muted step with soft leafy noise.",
 "footstep_gravel":"Crunchy step with many tiny noise transients.",
 "footstep_metal":"Hard step with bright metallic ring.",
 "impact_wood":"Short woody knock with a hollow mid resonance.",
 "impact_metal":"Bright metallic clank with inharmonic ringing.",
 "impact_stone":"Dense stone hit with a short low crack and grainy tail.",
}
DEFAULTS = {
 "laser":.55,"explosion":1.8,"impact":.32,"whoosh":.65,"magic":1.15,"powerup":1.0,"pickup":.42,
 "footstep":.22,"electric":.9,"sword_slash":.48,"sword_clash":.62,"shield_block":.55,"gunshot":.42,
 "ricochet":.72,"dash":.42,"jump":.32,"land":.5,"teleport":1.1,"portal_open":1.8,"heal":1.0,
 "damage":.4,"death":1.4,"ui_click":.09,"ui_confirm":.36,"ui_error":.28,"coin":.5,"chest":1.25,
 "water_splash":.9,"thunder":2.0,"wind":2.2,"ice":.55,"poison":1.2,"monster_growl":1.35,
 "footstep_grass":.22,"footstep_gravel":.25,"footstep_metal":.32,"impact_wood":.24,"impact_metal":.5,"impact_stone":.42,
}

# Voice tuple: name, waveform, amplitude, start Hz, end Hz, decay seconds,
# attack seconds, low-pass cutoff Hz (0=no filter), echo amount, echo delay ms.
def V(name,shape,amp,f0,f1,decay,attack=.002,cutoff=0,echo=0,delay=0,
      sustain=None,release=.12,cutoff_end=None,mod_rate=0.0,mod_depth=0.0):
 return {"name":name,"shape":shape,"amp":amp,"f0":f0,"f1":f1,"decay":decay,"attack":attack,
         "cutoff":cutoff,"echo":echo,"delay":delay,"sustain":sustain,"release":release,
         "cutoffEnd":cutoff_end,"modRate":mod_rate,"modDepth":mod_depth}

RECIPES = {
 "laser":[V("shot-crack","noise_hp",.36,1200,500,.055,.0004,0),V("falling-core","fm",.62,1500,75,.29,.001,0),V("resonant-tail","sine",.2,310,110,.42,.002,0,.22,68)],
 "explosion":[V("sub-boom","sine",.88,78,34,.72,.001,0),V("blast-noise","noise_lp",.72,1200,150,.38,.001,1700,.18,95),V("debris-crackle","crackle",.25,1700,450,.58,.003,5200,.12,130)],
 "impact":[V("contact-crack","noise_hp",.48,2600,900,.036,.0003,0),V("low-body","sine",.72,132,48,.17,.0005,0),V("surface-grit","noise_band",.22,1500,550,.095,.001,0)],
 "whoosh":[V("air-sweep","noise_band",.8,250,3600,.48,.012,0),V("low-pressure","sine",.17,95,48,.38,.008,0)],
 "magic":[V("warm-bed","sine",.32,440,392,.95,.08,0,.24,120),V("glass-partials","metal",.42,784,1175,.72,.008,0,.3,85),V("sparkle","crackle",.14,3600,1800,.8,.05,7500,.24,170)],
 "powerup":[V("rising-tone","saw",.36,150,1450,.8,.025,3200,.1,80),V("harmonic-stack","sine",.28,300,2900,.55,.04,0),V("terminal-shine","metal",.25,900,1700,.25,.55,6500)],
 "pickup":[V("first-note","metal",.5,660,660,.2,.001,0),V("second-note","metal",.46,990,990,.27,.13,0,.16,70)],
 "footstep":[V("sole-thump","sine",.72,96,52,.11,.001,0),V("surface-contact","noise_lp",.3,900,300,.075,.0005,1800),V("micro-grit","crackle",.12,2800,1000,.08,.003,5000)],
 "electric":[V("electric-buzz","square",.26,92,140,.65,.002,1400),V("arc-noise","noise_hp",.62,4800,1100,.36,.001,0),V("pulse-body","fm",.22,230,90,.55,.01,0)],
 "sword_slash":[V("air-cut","noise_band",.75,240,4300,.34,.004,0),V("blade-whistle","sine",.2,1250,480,.25,.001,0),V("metal-edge","metal",.26,2100,1150,.2,.008,0)],
 "sword_clash":[V("metal-crack","noise_hp",.44,5200,1600,.08,.0004,0),V("metal-body","metal",.72,620,440,.82,.0007,6000,.28,90),V("collision-thump","sine",.34,115,65,.22,.001,0)],
 "shield_block":[V("block-thud","sine",.68,110,62,.28,.001,0),V("shield-ring","metal",.42,460,790,.72,.003,4400,.22,90),V("deflect-swish","noise_lp",.2,1200,280,.22,.003,2400)],
 "gunshot":[V("muzzle-crack","noise_hp",.75,5400,1200,.045,.0002,0),V("weapon-body","sine",.62,105,45,.22,.0005,0),V("mechanical-tail","noise_band",.18,2200,600,.23,.001,0,.12,48)],
 "ricochet":[V("metal-ping","metal",.62,1800,520,.72,.001,7200,.2,95),V("passing-sweep","sine",.18,900,220,.33,.002,0)],
 "dash":[V("air-rush","noise_band",.75,600,2600,.3,.004,0),V("sub-push","sine",.33,100,48,.18,.001,0)],
 "jump":[V("launch-air","noise_lp",.22,1000,380,.16,.002,1500),V("lift-tone","sine",.28,190,390,.24,.01,0)],
 "land":[V("ground-thud","sine",.82,82,35,.3,.0008,0),V("surface-grit","noise_band",.32,2400,500,.15,.001,0),V("body-resonance","sine",.17,140,85,.48,.003,0,.1,80)],
 "teleport":[V("reverse-swell","noise_lp",.38,300,2400,.72,.2,3500),V("phase-tone","fm",.34,180,970,.58,.05,0,.18,110),V("arrival-snap","noise_hp",.6,6000,1400,.045,.72,0)],
 "portal_open":[V("deep-resonance","sine",.45,58,95,1.5,.25,0,.32,180,sustain=.12,release=.38,mod_rate=.16,mod_depth=.025),V("energy-wind","noise_band",.38,350,1600,1.25,.22,2600,.25,130,sustain=.1,release=.32,cutoff_end=900,mod_rate=.23,mod_depth=.13),V("high-shimmer","metal",.26,820,1320,1.1,.38,7000,.3,210,sustain=.06,release=.28)],
 "heal":[V("warm-rise","sine",.3,392,784,.8,.04,0,.18,110),V("crystal-notes","metal",.42,784,1568,.72,.16,0,.32,145),V("soft-air","noise_lp",.12,1200,700,.7,.03,1700)],
 "damage":[V("hit-crack","noise_hp",.5,4000,1100,.065,.0003,0),V("dark-body","sine",.64,125,45,.22,.0004,0),V("distortion","square",.18,85,62,.16,.001,800)],
 "death":[V("descending-body","sine",.46,240,42,1.1,.02,0,.2,180),V("dark-air","noise_lp",.22,800,180,.9,.04,900),V("dissonant-tail","metal",.2,330,245,1.2,.2,2100,.3,260)],
 "ui_click":[V("tactile-click","noise_hp",.35,4000,1800,.018,.0001,0),V("click-body","sine",.2,950,510,.04,.0001,0)],
 "ui_confirm":[V("confirm-note","metal",.4,740,740,.18,.001,0),V("confirm-up","metal",.36,990,1320,.23,.11,0,.12,55)],
 "ui_error":[V("error-low","square",.22,260,190,.15,.001,1800),V("error-high","sine",.28,340,255,.2,.025,0)],
 "coin":[V("coin-strike","metal",.56,1250,940,.55,.001,8500,.24,82),V("coin-tick","noise_hp",.16,6200,2400,.035,.0001,0)],
 "chest":[V("wooden-creak","noise_band",.26,180,920,.52,.09,1900),V("treasure-chime","metal",.5,880,1320,.72,.4,7000,.28,140),V("lid-thump","sine",.22,110,72,.24,.25,0)],
 "water_splash":[V("splash-body","noise_lp",.52,1100,210,.44,.001,2300,.1,55),V("liquid-resonance","sine",.23,420,180,.62,.002,0,.22,90),V("droplets","metal",.18,1500,900,.48,.04,5200,.25,110)],
 "thunder":[V("thunder-crack","noise_hp",.35,1800,250,.14,.0002,0),V("rolling-rumble","noise_lp",.72,260,32,1.6,.06,600,.22,180),V("sub-roll","sine",.42,48,28,1.8,.03,0,.2,260)],
 "wind":[V("wind-bed","noise_lp",.56,950,190,.95,.12,900,.22,190,sustain=.24,release=.42,cutoff_end=260,mod_rate=.19,mod_depth=.12),V("gust-layer","noise_band",.22,240,900,.65,.24,0,sustain=.08,release=.3,mod_rate=.31,mod_depth=.1)],
 "ice":[V("ice-crack","noise_hp",.42,6500,1600,.06,.0002,0),V("crystal-ring","metal",.42,1400,2100,.55,.002,8500,.2,70),V("cold-body","sine",.17,260,120,.3,.001,0)],
 "poison":[V("toxic-bubbles","metal",.26,360,180,.8,.03,1300,.18,130,sustain=.08,release=.25,mod_rate=2.7,mod_depth=.08),V("low-fizz","noise_lp",.32,900,220,.95,.08,800,sustain=.12,release=.3,cutoff_end=360),V("bubbles","formant",.16,520,270,.6,.06,0,mod_rate=1.7,mod_depth=.06)],
 "monster_growl":[V("throat-body","formant",.46,86,52,.98,.04,720,.12,130,sustain=.2,release=.32,cutoff_end=360,mod_rate=4.7,mod_depth=.07),V("formant-grind","fm",.33,185,120,.82,.025,1450,sustain=.08,release=.26,mod_rate=3.1,mod_depth=.05),V("breath-noise","noise_lp",.24,1100,300,.66,.02,1000,sustain=.05,release=.24,cutoff_end=400)],
 "footstep_grass":[V("soft-thump","sine",.48,88,48,.1,.001,0),V("leaf-brush","noise_band",.42,1200,4200,.12,.0005,0)],
 "footstep_gravel":[V("gravel-thump","sine",.55,98,48,.12,.001,0),V("stone-crunch","crackle",.45,3600,850,.18,.0004,6000)],
 "footstep_metal":[V("metal-step","sine",.42,115,75,.16,.001,0),V("metal-ring","metal",.48,740,1120,.48,.002,5200,.18,65)],
 "impact_wood":[V("wood-knock","noise_band",.34,1700,420,.055,.0004,0),V("hollow-body","sine",.62,185,92,.16,.0005,0)],
 "impact_metal":[V("metal-hit","noise_hp",.4,5200,1500,.07,.0003,0),V("metal-ring","metal",.72,780,1260,.68,.001,6000,.26,80)],
 "impact_stone":[V("stone-crack","noise_band",.38,2300,420,.085,.0003,0),V("stone-body","sine",.75,105,43,.21,.0004,0),V("stone-grain","noise_lp",.2,650,180,.31,.002,1200)],
}

def _clamp(v):return max(-1.0,min(1.0,v))
def _poly_blep(phase,step):
 if step<=0.0:return 0.0
 t=(phase/math.tau)%1.0
 if t<step:
  x=t/step;return x+x-x*x-1.0
 if t>1.0-step:
  x=(t-1.0)/step;return x*x+x+x+1.0
 return 0.0

def _wave(shape,phase,phase2,noise,low,band,phase_step=0.0):
 s=math.sin(phase)
 if shape=="sine":return s
 if shape=="triangle":return 2/math.pi*math.asin(s)
 if shape=="saw":
  p=(phase/math.tau)%1.0
  return 2.0*p-1.0-_poly_blep(phase,phase_step)
 if shape=="square":
  p=(phase/math.tau)%1.0
  base=1.0 if p<.5 else -1.0
  return base+_poly_blep(phase,phase_step)-_poly_blep(phase+math.pi,phase_step)
 if shape=="fm":return math.sin(phase+2.2*math.sin(phase2))
 if shape=="metal":return .58*s+.27*math.sin(phase*2.756)+.15*math.sin(phase*4.19+.27)
 if shape=="formant":return .43*s+.34*math.sin(phase*1.91+phase2*.21)+.23*math.sin(phase*2.73-phase2*.13)
 if shape=="noise_lp":return low
 if shape=="noise_hp":return noise-low
 if shape=="noise_band":return band
 if shape=="crackle":return noise if abs(noise)>.96 else 0.0
 return s

def _render_voice(voice,duration,sample_rate,seed,pitch):
 count=round(duration*sample_rate);out=array("f");rng=random.Random(seed)
 phase=0.0;phase2=0.0;low=0.0;low2=0.0
 attack=max(voice["attack"],1/sample_rate);decay=max(voice["decay"],.005)
 cutoff=voice["cutoff"];cutoff_end=voice.get("cutoffEnd")
 sustain=voice.get("sustain");release=max(.015,float(voice.get("release",.12)))
 for i in range(count):
  t=i/sample_rate;u=i/max(count-1,1)
  f_raw=voice["f0"]*((max(voice["f1"],1)/max(voice["f0"],1))**u)*pitch
  f=min(f_raw,sample_rate*.45)
  phase_step=f/sample_rate
  phase+=math.tau*phase_step;phase2+=math.tau*(f*1.414+17)/sample_rate
  n=rng.uniform(-1,1)
  current_cutoff=cutoff if cutoff_end is None else cutoff+(cutoff_end-cutoff)*u
  alpha=1-math.exp(-math.tau*max(current_cutoff,1)/sample_rate) if current_cutoff else 1.0
  low+=alpha*(n-low);low2+=alpha*.22*(low-low2);band=low-low2
  if sustain is None:
   env=(1-math.exp(-t/attack))*math.exp(-t/decay)
   old_release=max(.015,min(.18,duration*.18))
   if t>duration-old_release:env*=max(0,(duration-t)/old_release)
  else:
   sustain_level=max(0.0,min(1.0,float(sustain)))
   if t<attack:env=t/attack
   elif t<attack+decay:env=1.0-(1.0-sustain_level)*((t-attack)/decay)
   else:env=sustain_level
   release_start=max(attack+decay,duration-release)
   if t>release_start:env*=max(0.0,(duration-t)/max(duration-release_start,1/sample_rate))
  mod_rate=max(0.0,float(voice.get("modRate",0.0)));mod_depth=max(0.0,float(voice.get("modDepth",0.0)))
  vib=1.0+mod_depth*math.sin(math.tau*mod_rate*t) if mod_rate and mod_depth else 1.0
  sample=_wave(voice["shape"],phase*vib,phase2,n,low,band,phase_step)*voice["amp"]*env
  out.append(sample)
 if voice["echo"]>0:
  delay=max(1,round(voice["delay"]*sample_rate/1000));gain=voice["echo"]
  for i in range(delay,len(out)):out[i]+=(out[i-delay]*gain)
  if delay*2<len(out):
   for i in range(delay*2,len(out)):out[i]+=(out[i-delay*2]*gain*gain*.55)
 return out

def _goertzel_energy(samples,sample_rate,frequency):
 n=min(2048,len(samples))
 if n<16:return 0.0
 omega=math.tau*frequency/sample_rate;coefficient=2.0*math.cos(omega);s1=s2=0.0
 for i in range(n):
  window=.5-.5*math.cos(math.tau*i/max(n-1,1))
  value=samples[i]*window+coefficient*s1-s2;s2=s1;s1=value
 return max(0.0,s1*s1+s2*s2-coefficient*s1*s2)

def _rms(samples):
 return math.sqrt(sum(x*x for x in samples)/max(1,len(samples)))

def _metrics(samples,sample_rate=44100):
 if not samples:return {"peak":0,"rms":0,"dcOffset":0,"crestFactor":0,"clippedSamples":0}
 peak=max(abs(x) for x in samples);rms=_rms(samples);dc=sum(samples)/len(samples)
 zc=sum(1 for a,b in zip(samples,samples[1:]) if (a<0)!=(b<0))/max(1,len(samples)-1)
 silence_threshold=max(peak*.001,1e-5);first=next((i for i,x in enumerate(samples) if abs(x)>silence_threshold),len(samples))
 last=next((i for i in range(len(samples)-1,-1,-1) if abs(samples[i])>silence_threshold),-1)
 third=max(1,len(samples)//3);attack_rms=_rms(samples[:third]);body_rms=_rms(samples[third:2*third]);tail_rms=_rms(samples[2*third:])
 bands={str(freq):round(_goertzel_energy(samples,sample_rate,freq),3) for freq in (80,250,1000,4000,8000) if freq<sample_rate/2}
 band_total=sum(bands.values()) or 1.0
 band_share={k:round(v/band_total,4) for k,v in bands.items()}
 db=lambda x:round(20*math.log10(max(x,1e-12)),2)
 return {"peak":round(peak,6),"rms":round(rms,6),"peakDbfs":db(peak),"rmsDbfs":db(rms),
         "dcOffset":round(dc,7),"crestFactor":round(peak/max(rms,1e-9),4),
         "zeroCrossingRate":round(zc,5),"silenceRatio":round(sum(1 for x in samples if abs(x)<=silence_threshold)/len(samples),5),
         "leadingSilenceMs":round(first/sample_rate*1000,2),"trailingSilenceMs":round((len(samples)-1-last)/sample_rate*1000,2),
         "attackRms":round(attack_rms,6),"bodyRms":round(body_rms,6),"tailRms":round(tail_rms,6),
         "bandEnergyShare":band_share,"clippedSamples":sum(1 for x in samples if abs(x)>=.999)}

def _pcm(samples,volume):
 # Apply volume before a gentle tanh safety limiter. Lower volume is never normalized up.
 values=[math.tanh(x*volume*1.35) for x in samples]
 buf=bytearray(len(values)*2)
 for i,x in enumerate(values):
  value=max(-32768,min(32767,round(x*32767)))
  buf[i*2:i*2+2]=value.to_bytes(2,"little",signed=True)
 return bytes(buf),values,(max((abs(x*volume) for x in samples),default=0.0))

def _engine_profiles():
 return {
  "generic":{"source":"mono positional one-shot","loop":False,"normalization":"preserve authored dynamics; avoid per-instance loudness boosting"},
  "roblox":{"component":"Sound","parent":"BasePart or Attachment for 3D","rollOffMode":"InverseTapered","rollOffMinDistance":8,"rollOffMaxDistance":120,"looped":False},
  "unity":{"component":"AudioSource","spatialBlend":1.0,"dopplerLevel":0.0,"minDistance":4.0,"maxDistance":60.0,"rolloffMode":"Logarithmic","loop":False},
  "unreal":{"component":"Audio Component","spatialization":True,"attenuation":"project-defined Sound Attenuation asset","concurrency":"use a Sound Concurrency asset for repeated events"},
  "godot":{"node":"AudioStreamPlayer3D","unitSize":2.0,"maxDistance":64.0,"attenuationModel":"INVERSE_DISTANCE","autoplay":False},
  "web":{"nodes":["AudioBufferSourceNode","PannerNode"],"panningModel":"HRTF","distanceModel":"inverse","refDistance":4.0,"maxDistance":64.0}
 }

def _synthesize(preset,duration,sample_rate,seed,volume,pitch):
 if preset not in RECIPES:raise ValueError(f"unknown SFX preset {preset!r}; choose from {', '.join(sorted(RECIPES))}")
 if not math.isfinite(duration) or not .05<=duration<=20:raise ValueError("duration must be finite and in 0.05..=20 seconds")
 if not 8000<=sample_rate<=48000:raise ValueError("sample_rate must be in 8000..=48000")
 if not math.isfinite(volume) or not 0<=volume<=1:raise ValueError("volume must be finite and in 0..=1")
 if not math.isfinite(pitch) or not .25<=pitch<=4:raise ValueError("pitch must be finite and in 0.25..=4")
 count=round(duration*sample_rate)
 if count>1_000_000:raise ValueError("requested audio exceeds 1,000,000-sample safety budget")
 stems={};mix=array("f")
 for i,voice in enumerate(RECIPES[preset]):
  samples=_render_voice(voice,duration,sample_rate,seed+i*7919,pitch)
  stems[voice["name"]]=samples
  if not mix:mix=array("f",[0.0])*count
  for j,s in enumerate(samples):mix[j]+=s
 pcm,limited,pre_limiter_peak=_pcm(mix,volume);mix_metrics=_metrics(limited,sample_rate)
 stem_meta={}
 stem_pcm={}
 for name,samples in stems.items():
  data,limited_stem,stem_pre_peak=_pcm(samples,volume);stem_pcm[name]=data;stem_meta[name]=_metrics(limited_stem,sample_rate);stem_meta[name]["preLimiterPeak"]=round(stem_pre_peak,6)
 meta={"schemaVersion":2,"studio":"sculta-sfx","preset":preset,"description":PRESETS[preset],
  "format":"WAV PCM signed 16-bit little-endian","channels":1,"sampleRate":sample_rate,"durationSeconds":count/sample_rate,
  "frames":count,"pitch":pitch,"volume":volume,"seed":seed,"mix":mix_metrics,"nyquistLimitedVoices":sum(1 for voice in RECIPES[preset] if max(voice["f0"],voice["f1"])*pitch>sample_rate*.45),"oscillatorBandlimiting":"polyBLEP for saw/square; frequency capped at 0.45× sample rate","layerRecipes":[{k:v for k,v in voice.items()} for voice in RECIPES[preset]],"preLimiterPeak":round(pre_limiter_peak,6),"limiterReductionDb":round(20*math.log10(max(mix_metrics["peak"],1e-9)/max(pre_limiter_peak,1e-9)),3),"layers":stem_meta,
  "quality":{"status":"pass" if mix_metrics["peak"]<.999 and abs(mix_metrics["dcOffset"])<.02 and mix_metrics["rms"]>.003 else "review",
             "checks":["peak below digital full scale","DC offset below 0.02","RMS above -50 dBFS"],
             "warnings":[] if mix_metrics["rms"]>.003 else ["very quiet signal; inspect source envelope"],
             "listeningRequired":True},
  "synthesis":{"oscillators":["sine","triangle","saw","square","FM","inharmonic partial stack","formant-like stack"],"noise":["low-pass","high-pass","band-pass-like","crackle"],"envelopes":"legacy exponential plus optional ADSR sustain/release","filtering":"optional time-swept one-pole noise filter","modulation":"optional low-rate amplitude/pitch wobble"},
   "notes":["Mono output is intentional for 3D positional effects; let the target engine spatialize it.",
           "Separate layer stems are provided so transient, body and tail can be remixed independently.",
           "Procedural synthesis only: this is not recorded Foley, voice or music. Audition before shipping."]}
 return pcm,meta,stem_pcm

def synthesize(preset,duration,sample_rate=44100,seed=7,volume=.85,pitch=1.0):
 pcm,meta,_=_synthesize(preset,duration,sample_rate,seed,volume,pitch);return pcm,meta

def _write_wav(path,pcm,sample_rate):
 with wave.open(str(path),"wb") as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sample_rate);f.writeframes(pcm)

def generate_sound(preset,output_dir,duration=None,sample_rate=44100,seed=7,volume=.85,pitch=1.0,engine="generic"):
 if preset not in DEFAULTS:raise ValueError(f"unknown SFX preset {preset!r}; choose from {', '.join(sorted(DEFAULTS))}")
 if engine not in _engine_profiles():raise ValueError("engine must be generic, roblox, unity, unreal, godot or web")
 duration=DEFAULTS[preset] if duration is None else duration
 required_duration=minimum_duration_seconds(sample_rate)
 if duration < required_duration:
  raise ValueError(f"50 MB final SFX master and every stem need at least {required_duration:.2f} seconds at {sample_rate} Hz mono 16-bit PCM; this short-form preset renderer is capped at 20 seconds, so it cannot produce a compliant final asset. No silence or filler padding is allowed.")
 if duration > 20:
  raise ValueError("the short-form preset renderer supports at most 20 seconds; it cannot create a 50 MB final SFX asset. Do not pad or repeat the sound.")
 pcm,meta,stems=_synthesize(preset,duration,sample_rate,seed,volume,pitch)
 out=Path(output_dir);out.mkdir(parents=True,exist_ok=True)
 wav_path=out/f"{preset}.wav";_write_wav(wav_path,pcm,sample_rate)
 layers_dir=out/f"{preset}_layers";layers_dir.mkdir(exist_ok=True);layer_files=[]
 for name,data in stems.items():
  p=layers_dir/f"{name}.wav";_write_wav(p,data,sample_rate);layer_files.append(str(p))
 media_size_checks={"master":validate_final_media(wav_path, f"{preset} SFX master"),"stems":{Path(stem_path).name:validate_final_media(stem_path, f"{preset} SFX stem") for stem_path in layer_files}}
 meta["mediaSizeChecks"]=media_size_checks
 meta["layerFiles"]=[str(Path(p).relative_to(out)) for p in layer_files]
 meta["engineTarget"]=engine
 meta["engineProfiles"]=_engine_profiles()
 json_path=out/f"{preset}.json";json_path.write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")
 return {"wav":str(wav_path),"metadata":str(json_path),"layers":layer_files,"durationSeconds":meta["durationSeconds"],"sampleRate":sample_rate,"frames":meta["frames"],"qualityStatus":meta["quality"]["status"],"mediaSizeChecks":media_size_checks}

def main(argv:Iterable[str]|None=None):
 p=argparse.ArgumentParser(description="Sculta SFX Studio: layered procedural game-audio synthesis")
 sub=p.add_subparsers(dest="command",required=True);g=sub.add_parser("generate")
 g.add_argument("--preset",choices=sorted(PRESETS),default="impact");g.add_argument("--output-dir",default="output/sfx")
 g.add_argument("--duration",type=float);g.add_argument("--sample-rate",type=int,default=44100);g.add_argument("--seed",type=int,default=7)
 g.add_argument("--volume",type=float,default=.85);g.add_argument("--pitch",type=float,default=1.0);g.add_argument("--engine",choices=("generic","roblox","unity","unreal","godot","web"),default="generic")
 a=p.parse_args(argv)
 try:print(json.dumps(generate_sound(a.preset,a.output_dir,a.duration,a.sample_rate,a.seed,a.volume,a.pitch,a.engine),indent=2))
 except ValueError as e:p.error(str(e))
 return 0
if __name__=="__main__":raise SystemExit(main())
