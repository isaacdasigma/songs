#!/usr/bin/env python3
"""Compose a ~2:30 fast swinging minor-key tune, write to a standard MIDI file (format 1)."""
import struct, os

TPB = 480
BPM = 160
BAR = 4

def vlq(n):
    out = [n & 0x7F]; n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80); n >>= 7
    return bytes(reversed(out))

def name_to_midi(s):
    base = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
    i = 1; v = base[s[0].upper()]
    while i < len(s) and s[i] in '#b':
        v += 1 if s[i] == '#' else -1; i += 1
    return 12 * (int(s[i:]) + 1) + v

class Track:
    def __init__(self, name, channel):
        self.name = name; self.ch = channel; self.ev = []
    def note(self, beat, dur, pitch, vel=96):
        t0 = int(round(beat * TPB)); t1 = t0 + max(12, int(round(dur * TPB)))
        p = name_to_midi(pitch) if isinstance(pitch, str) else pitch
        self.ev.append((t0, 1, bytes([0x90 | self.ch, p, max(1, min(127, vel))])))
        self.ev.append((t1, 0, bytes([0x80 | self.ch, p, 64])))
    def render(self):
        ev = sorted(self.ev, key=lambda e: (e[0], e[1]))
        out = bytearray()
        out += vlq(0) + b'\xff\x03' + vlq(len(self.name)) + self.name.encode()
        now = 0
        for tick, _o, msg in ev:
            out += vlq(tick - now) + msg; now = tick
        out += vlq(0) + b'\xff\x2f\x00'
        return b'MTrk' + struct.pack('>I', len(out)) + bytes(out)

CH = {
 'Dm':['D','F','A','C'], 'A7':['A','C#','E','G'], 'Bb':['Bb','D','F','A'],
 'Gm':['G','Bb','D','F'], 'Edim':['E','G','Bb','D'], 'C':['C','E','G','Bb'],
}
ROOT = {'Dm':'D2','A7':'A2','Bb':'Bb1','Gm':'G2','Edim':'E2','C':'C2'}

def shift(nm, semi):
    return name_to_midi(nm if nm[-1].isdigit() else nm + '4') + semi

lead = Track('lead', 0); comp = Track('comp', 1); bass = Track('bass', 2)
bell = Track('bell', 3); drum = Track('drums', 9)
SW = 0.07
def sw(b):
    return b + SW if abs(b % 1.0 - 0.5) < 1e-6 else b

def melody(bar, hook, vel=104, trans=0, tr=None, legato=0.0):
    tr = tr or lead
    for idx, nm, ln in hook:
        if nm is None: continue
        tr.note(sw(bar * BAR + idx * 0.5), ln * 0.5 + legato, shift(nm, trans), vel)

def chord_stab(bar, cname, vel=74, hits=(0,1.5,2.5,3.5), dur=0.28):
    for h in hits:
        for i, t in enumerate(CH[cname]):
            comp.note(sw(bar * BAR + h), dur, shift(t, 12), vel - i * 3)
    comp.note(bar * BAR, 0.4, shift(ROOT[cname], 12), vel - 12)

def pad(bar, cname, vel=52):
    for i, t in enumerate(CH[cname]):
        comp.note(bar * BAR, 3.9, shift(t, 12), vel - i * 4)

def walking(bar, cname, approach=None, vel=100):
    r = name_to_midi(ROOT[cname]); tones = [name_to_midi(t + '4') for t in CH[cname]]
    seq = [r, r+7, r+12, tones[2]-12, r, r+10, r+7, r+5]
    if approach: seq[-1] = name_to_midi(ROOT[approach]) - 1
    for i, p in enumerate(seq):
        bass.note(sw(bar * BAR + i * 0.5), 0.42, p, vel if i % 2 == 0 else vel - 12)

HAT, KICK, SNARE, CRASH = 42, 36, 38, 49
def drums(bar, intensity=2, fill=False):
    b = bar * BAR
    for i in range(8):
        v = 96 if i % 2 == 0 else 62
        if intensity >= 3 and i % 2 == 0: v = 108
        drum.note(sw(b + i * 0.5), 0.12, HAT, v)
    pattern = [0,1.5,2.5] if intensity >= 2 else [0,2.5]
    if intensity >= 3: pattern = [0,0.75,1.5,2.5,3.25]
    for p in pattern: drum.note(b + p, 0.2, KICK, 112)
    for p in (1,3): drum.note(b + p, 0.2, SNARE, 104)
    if fill:
        for i in range(8): drum.note(b + 3 + i*0.125, 0.1, SNARE, 70 + i*6)

A1 = [(0,'D5',1),(1,'D5',1),(2,'F5',1),(3,'A5',1),(4,'C6',1),(5,'A5',1),(6,'F5',1),(7,'D5',1),
      (8,'D5',1),(9,'E5',1),(10,'G5',1),(11,'A5',1),(12,'C6',1),(13,'A5',1),(14,'G5',1),(15,'E5',1)]
A2 = [(0,'F5',1),(1,'F5',1),(2,'A5',1),(3,'C6',1),(4,'D6',1),(5,'C6',1),(6,'A5',1),(7,'F5',1),
      (8,'G5',1),(9,'A5',1),(10,'Bb5',1),(11,'A5',1),(12,'G5',1),(13,'F5',1),(14,'D5',1),(15,'Bb4',1)]
A3 = [(0,'E5',1),(1,'G5',1),(2,'A5',1),(3,'C#6',1),(4,'E6',1),(5,'C#6',1),(6,'A5',1),(7,'G5',1),
      (8,'F5',1),(9,'E5',1),(10,'C#5',1),(11,'E5',1),(12,'G5',1),(13,'A5',1),(14,'C#6',1),(15,'E6',1)]
A4 = [(0,'A5',1),(1,'G5',1),(2,'E5',1),(3,'C#5',1),(4,'E5',1),(5,'G5',1),(6,'A5',1),(7,'C#6',1),
      (8,'E6',2),(10,'D6',1),(11,'C#6',1),(12,'A5',2),(14,'E5',2)]
B1 = [(0,'G5',1),(1,'Bb5',1),(2,'D6',1),(3,'Bb5',1),(4,'G5',2),(6,'F5',1),(7,'Eb5',1),
      (8,'D5',2),(10,'F5',1),(11,'G5',1),(12,'Bb5',2),(14,'D6',2)]
B2 = [(0,'D5',1),(1,'F5',1),(2,'A5',1),(3,'D6',1),(4,'C6',2),(6,'A5',1),(7,'F5',1),
      (8,'D5',2),(10,'E5',1),(11,'F5',1),(12,'G5',2),(14,'A5',2)]
B3 = [(0,'E5',1),(1,'G5',1),(2,'Bb5',1),(3,'E6',1),(4,'D6',2),(6,'Bb5',1),(7,'G5',1),
      (8,'E5',2),(10,'F5',1),(11,'G5',1),(12,'Bb5',2),(14,'D6',2)]
B4 = [(0,'A5',1),(1,'C#6',1),(2,'E6',1),(3,'G6',1),(4,'A6',2),(6,'G6',1),(7,'E6',1),
      (8,'C#6',2),(10,'A5',2),(12,'E5',2),(14,'C#5',2)]
C1 = [(0,'D6',1),(1,'C6',1),(2,'A5',1),(3,'F5',1),(4,'A5',1),(5,'C6',1),(6,'D6',1),(7,'F6',1),
      (8,'E6',1),(9,'D6',1),(10,'C6',1),(11,'A5',1),(12,'G5',2),(14,'E5',2)]
C2 = [(0,'C6',1),(1,'E6',1),(2,'G6',1),(3,'E6',1),(4,'C6',2),(6,'Bb5',1),(7,'G5',1),
      (8,'A5',1),(9,'C6',1),(10,'E6',1),(11,'C6',1),(12,'G5',2),(14,'E5',2)]
C3 = [(0,'Bb5',1),(1,'A5',1),(2,'F5',1),(3,'D5',1),(4,'F5',1),(5,'A5',1),(6,'Bb5',1),(7,'D6',1),
      (8,'F6',1),(9,'D6',1),(10,'Bb5',1),(11,'A5',1),(12,'F5',2),(14,'D5',2)]
C4 = [(0,'C#6',1),(1,'E6',1),(2,'A6',1),(3,'E6',1),(4,'C#6',2),(6,'A5',1),(7,'G5',1),
      (8,'E5',1),(9,'G5',1),(10,'A5',1),(11,'C#6',1),(12,'E6',2),(14,'A6',2)]
RUN_UP = [(0,'D5',1),(1,'E5',1),(2,'F5',1),(3,'G5',1),(4,'A5',1),(5,'Bb5',1),(6,'C6',1),(7,'C#6',1),
          (8,'D6',1),(9,'E6',1),(10,'F6',1),(11,'G6',1),(12,'A6',2),(14,'G6',2)]

drum.note(0, 1.0, CRASH, 100)
for bar in range(4):
    drums(bar, intensity=1 if bar < 2 else 2, fill=(bar == 3))
melody(0, RUN_UP, vel=100)
chord_stab(1, 'Dm', vel=62); chord_stab(2, 'A7', vel=66); chord_stab(3, 'A7', vel=70)
walking(2, 'A7'); walking(3, 'A7')
drum.note(3*BAR + 3.5, 0.3, SNARE, 110)

def theme(start, hooks, chords, vel=104, intens=2, bell_on=False):
    for i, (hk, cname) in enumerate(zip(hooks, chords)):
        bar = start + i
        melody(bar, hk, vel=vel)
        if bell_on: melody(bar, hk, vel=vel-22, trans=12, tr=bell)
        chord_stab(bar, cname, vel=68)
        walking(bar, cname, approach=chords[(i+1) % len(chords)])
        drums(bar, intensity=intens, fill=(i % 8 == 7))

PROG_A = ['Dm','Dm','Bb','Bb','A7','A7','A7','A7']
HOOKS_A = [A1,A1,A2,A2,A3,A3,A4,A4]
theme(4, HOOKS_A*2, PROG_A*2)
PROG_B = ['Gm','Dm','Edim','A7','Gm','Dm','Edim','A7']
HOOKS_B = [B1,B2,B3,B4,B1,B2,B3,B4]
theme(20, HOOKS_B*2, PROG_B*2, vel=108, bell_on=True)
drum.note(36*BAR, 1.0, CRASH, 110)
theme(36, HOOKS_A*2, PROG_A*2, vel=110, intens=3, bell_on=True)

BR = ['Bb','Bb','Gm','Gm','A7','A7','A7','A7']
BRH = [[(0,'F5',3),(3,'A5',1),(4,'C6',4)], [(0,'D6',2),(2,'C6',1),(3,'A5',1),(4,'F5',4)],
       [(0,'G5',3),(3,'Bb5',1),(4,'D6',4)], [(0,'F6',2),(2,'D6',1),(3,'Bb5',1),(4,'G5',4)],
       [(0,'A5',3),(3,'C#6',1),(4,'E6',4)], [(0,'G6',2),(2,'E6',1),(3,'C#6',1),(4,'A5',4)],
       [(0,'C#6',2),(2,'E6',2),(4,'G6',2),(6,'A6',2)], [(0,'A6',4),(4,'G6',1),(5,'E6',1),(6,'C#6',2)]]
for i, (hk, cname) in enumerate(zip(BRH, BR)):
    bar = 52 + i
    melody(bar, hk, vel=104, legato=0.2)
    pad(bar, cname, vel=58)
    walking(bar, cname)
    drums(bar, intensity=1 if i < 6 else 2, fill=(i == 7))

drum.note(60*BAR, 1.0, CRASH, 112)
theme(60, [C1,C2,C3,C4]*4, ['Dm','C','Bb','A7']*4, vel=106, intens=3, bell_on=True)
drum.note(76*BAR, 1.0, CRASH, 118)
theme(76, HOOKS_A*2, PROG_A*2, vel=116, intens=3, bell_on=True)

for i in range(4): drums(92+i, intensity=2, fill=(i == 3))
for i in range(4):
    chord_stab(96+i, 'Dm', vel=72, hits=(0,1,2,3), dur=0.5)
    if i < 2: drums(96+i, intensity=1, fill=(i == 1))
bass.note(96*BAR, 6.0, name_to_midi('D2'), 108)
bass.note(98*BAR, 7.5, name_to_midi('D2'), 100)
for t in ['D4','F4','A4','D5','F5']: lead.note(96*BAR, 6.0, name_to_midi(t), 96)
for t in ['D3','A3','D4','F4','A4','D5']: comp.note(96*BAR, 6.0, name_to_midi(t), 66)
drum.note(96*BAR, 2.0, CRASH, 112)
drum.note(98*BAR, 4.0, CRASH, 96)

tracks = [lead, comp, bass, bell, drum]
chunks = [t.render() for t in tracks]
cond = bytearray()
cond += vlq(0) + b'\xff\x51\x03' + struct.pack('>I', int(60000000 / BPM))[1:]
cond += vlq(0) + b'\xff\x58\x04\x04\x02\x18\x08'
cond += vlq(0) + b'\xff\x2f\x00'
chunks.insert(0, b'MTrk' + struct.pack('>I', len(cond)) + bytes(cond))
head = b'MThd' + struct.pack('>IHHH', 6, 1, len(chunks), TPB)
data = head + b''.join(chunks)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'the-world-revolving-ish.mid')
open(out, 'wb').write(data)
bars = 100; secs = bars * BAR * 60 / BPM
print('wrote', out, len(data), 'bytes')
print('bars', bars, 'length %.2f s = %d:%05.2f' % (secs, secs//60, secs % 60))
print('note-events', sum(len(t.ev)//2 for t in tracks))
