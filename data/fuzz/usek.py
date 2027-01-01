import sys, collections; from wf import *
binary, icd = sys.argv[1:3]; r = random.Random(77); inp = inputs(r); P = []; f = {"kind":"image","drop":0,"wrap":"none","count":1,"inner":"plain","src":"vload","sel":"rfl","cmp":"v32","upd":"andn2ex","order":"order"}
while len(P) < 24: P.append(W(r, inp, 32, f))
R = batch(binary, inp, P, icd, 'usek'); t = collections.defaultdict(collections.Counter)
for p, x in zip(P, R): j = [i for i, l in enumerate(p.a) if 'image_load' in l][0]; t[p.a[j + 1].split()[0]].update([x[0]])
print({k: dict(v) for k, v in t.items()})
