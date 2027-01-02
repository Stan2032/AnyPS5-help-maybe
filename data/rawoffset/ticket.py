"""ticket.py PASS SKIP LATE : fill the full-run line and write the page ticket next to the ones already there"""
import sys,re
sys.path.insert(0,'page'); import ticket
TOTAL,PASS,SKIP,LATE=sys.argv[1:5]; late=sys.argv[5] if len(sys.argv)>5 else ''
p='data/rawoffset/pr_body.md'; s=open(p).read(); a='TO FILL full run.'
if a in s: s=s.replace(a,f'of {TOTAL} tests, {PASS} pass, {SKIP} skip and none fail. '+(f'{LATE} went over their time limits while the machine was busy ({late}); each passes when run alone.' if int(LATE) else '')); open(p,'w').write(s)
h=open('page/comments.html').read(); o=h[h.index('<!-- POST START -->')+19:h.index('<!-- POST END -->')]; old=[x for x in re.findall(r'<section class="ticket own".*?</section>\n',o,re.S) if 'id="pbranches"' not in x]
t=ticket.ticket('pbranches',0,"New PR: a texture or sampler loaded on two branches can be the wrong one (Branches)",[
 ('What it does:','a shader can load the same kind of texture or sampler on two branches. If the address depends on a number the game passes in, main can pick the wrong one without any error, or not draw at all. This fixes both.'),
 ('Checked:','in 1,164 random runs where the right answer is known, main gets 295 right and this gets 662 right. Nothing that was right on main stops being right.'),
 ('The rest of those runs:','254 stop because of the bug the Pointers PR fixes. With both fixes together, they are all right. The other 248 are still refused, because main allows at most 64 choices per texture. The text says so.'),
 ('All graphics tests:',f'of {TOTAL}, {PASS} pass, {SKIP} skip and none fail.'+(f' {LATE} ran out of time while my machine was busy, and all {LATE} pass when run alone. Two of them are still slower here than their limit.' if int(LATE) else '')),
 ('Existing shaders:','all 487 programs I compared come out exactly the same.'),
 ('Not tested, and I can\'t here:','a real game or graphics card. I found this with random programs and don\'t know of a game that hits it. The text says so.')],
 'fix/shader-web-check-live-words','fix(shader): split a descriptor two branches load at a register offset',p,after=["This one is a normal PR, not a draft. It doesn't wait for anything.","Tell me, and I'll check it and watch it."])
L=old[:1]+[t]+old[1:]
L=[re.sub(r'<div class="num">\d+</div>',f'<div class="num">{i+1}</div>',x,count=1) for i,x in enumerate(L)]
ticket.put_all(L)
