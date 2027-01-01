"""For every `rl` program of the soak: was each lane that v_readlane reads active when its registers were written?"""
import sys, json, random, re, collections
sys.path.insert(0, '/tmp/claude-0/s/148478877255/scratchpad/fz'); sys.argv = ['x']
import pick2; from pick2 import Q_, inputs
import numpy as np
SH = ["uu","uuu","ifuu","ifuuz","uz","zu","d0","u4","br","scs","sc64","rl","rfl1","hzf","hzl","hzm","ifg","ifgz"]
rec = []
old = Q_.resource
def resource(self, tag):
    ex = np.array(self.ex).copy(); n = len(self.a); R = old(self, tag)
    lanes = sorted({int(m.group(1)) for l in self.a[n:] for m in [re.search(r'v_readlane_b32 s\d+, v\d+, (\d+)$', l)] if m})
    self.__dict__.setdefault('rdl', []).append([(l, bool(ex[l])) for l in lanes]); return R
Q_.resource = resource
tab = collections.Counter(); same = 0; tot = 0
for w in (32, 64):
    for seed in (21, 22, 23, 24):
        for junk, wrap, count in (('none', 'none', 1), ('alu', 'if', 2), ('load', 'loop', 1)):
            r = random.Random(seed); inp = inputs(r); Q_.inp = inp; Q = []
            for src in SH:
                n = tries = 0
                while n < 3 and tries < 400:
                    tries += 1
                    try: Q.append((src, Q_(r, inp, w, dict({'kind': 'image', 'src': src, 'drop': 0, 'inner': 'plain', 'wrap': 'none', 'count': 1}, junk=junk, wrap=wrap, count=count)))); n += 1
                    except AssertionError: pass
            d = json.load(open(f'/tmp/claude-0/s/148478877255/scratchpad/lc/soak/{w}.{seed}.{junk}.{wrap}.{count}.json'))
            assert len(d) == len(Q), (len(d), len(Q))
            for (src, p), (s2, sh, x, text) in zip(Q, d):
                tot += 1; same += (p.text() == text)
                if src in ('rl', 'hzl'):
                    off = any(not a for R in p.rdl for _, a in R); tab[(src, wrap, 'a read lane is off' if off else 'all read lanes on', x[0])] += 1
print('regenerated programs identical to the soak:', same, 'of', tot)
for k, v in sorted(tab.items()): print(v, k)
