import html, os
P = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(P, '..', 'COMMENTS.md')).read()
boxes = {'t13538': '## 2. #13538', 't13538b': '## 5. #13538 follow-up', 't13538c': '## 6. #13538 short follow-up', 't13538d': '## 8. #13538: the same modules on NVIDIA', 't28515': '## 9. #28515: ask for the failing shader request', 't28469': '## 10. PR 28469: the write side and RADV compile time', 't13538e': '## 11. #13538: which variables are left after the reorder', 't28515b': '## 12. #28515: please attach the .req file', 't28476': '## 13. PR 28476: RADV numbers for the per-build estimate', 'tlvp': '## 14. NEW ISSUE: six AGC tests fail on lavapipe from Mesa 26.1 on'}
p = open(os.path.join(P, 'comments.html')).read()
for tid, heading in boxes.items():
    tag = '<textarea id="' + tid + '"'
    if tag not in p or heading not in s:
        continue
    sec = s[s.index(heading):]
    start = sec.index('```markdown\n') + 12
    txt = sec[start:sec.index('\n```', start)]
    i = p.index(tag); j = p.index('>', i) + 1; k = p.index('</textarea>', j)
    p = p[:j] + html.escape(txt) + p[k:]
open(os.path.join(P, 'comments.html'), 'w').write(p)
