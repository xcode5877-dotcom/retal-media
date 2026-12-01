# usage: python3 sfx_only.py cues.json out.wav
# SFX-only track (no synthesized music, per Fawaz 1/12: music comes from the Instagram library at scheduling).
# Adds retal's signature machine sounds: 'stamp' (press hit + cardboard thud) and 'tape'.
import sys, os, json, wave, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import sfx
SR = sfx.SR; rng = np.random.default_rng(51)

def stamp(gain=1.0):
    n = int(SR * 0.5); t = np.arange(n) / SR
    clank = (np.sin(2*np.pi*610*t) + .6*np.sin(2*np.pi*1370*t) + .4*np.sin(2*np.pi*2290*t)) * np.exp(-t*38) * .35
    thud = np.sin(2*np.pi*np.cumsum(70 + 60*np.exp(-t*30))/SR) * np.exp(-t*14)
    grit = rng.standard_normal(n) * np.exp(-t*60) * .35
    hiss = rng.standard_normal(n) * np.exp(-((t-.12)/.05)**2) * .08
    return (clank + thud + grit + hiss) * gain

def tape(gain=0.5):
    n = int(SR * 0.55); t = np.arange(n) / SR
    x = rng.standard_normal(n) * (0.6 + 0.4*np.sin(2*np.pi*38*t)**2)
    x = sfx.lowpass(x, 2500 + 2000*t)
    return x / (np.abs(x).max()+1e-9) * np.sin(np.pi*t/t[-1])**.6 * gain

S = dict(sfx.SOUNDS); S['stamp'] = stamp; S['tape'] = tape
spec = json.load(open(sys.argv[1])); total = spec['duration']; n = int(SR*total); mix = np.zeros(n)
for t0, name, g in spec['cues']:
    s = S[name]() * g; st = int(t0*SR); e = min(n, st+len(s)); mix[st:e] += s[:e-st]
fo = int(0.5*SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix / np.abs(mix).max() * 1.3) * 0.89
st = np.stack([mix, np.roll(mix, int(0.004*SR))*0.96], 1)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
