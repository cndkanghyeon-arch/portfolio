# -*- coding: utf-8 -*-
"""지원용 포트폴리오 폴더를 공개 후 30일이 지나면 지운다.

쓰는 법: python -I _만료정리.py          (지울 목록만 본다)
         python -I _만료정리.py --delete (실제로 지운다)

기준은 그 폴더에 마지막으로 커밋한 날이다. 아직 커밋하지 않은 폴더는 건드리지 않는다.
KEEP에 적은 폴더는 날짜와 무관하게 남긴다. 지원이 진행 중이거나 곧 다시 쓸 폴더를 적는다.
"""
import subprocess, sys, os, datetime

KEEP = {'_workspace', 'assets', 'deutschmotors'}
DAYS = 30
today = datetime.date.today()
delete = '--delete' in sys.argv

rows = []
for d in sorted(os.listdir('.')):
    if not os.path.isdir(d) or d.startswith('.') or d in KEEP:
        continue
    out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', d],
                         capture_output=True, text=True).stdout.strip()
    if not out:
        rows.append((None, d, '미커밋이라 건너뛴다'))
        continue
    age = (today - datetime.date.fromisoformat(out)).days
    rows.append((age, d, out))

old = [(a, d, s) for a, d, s in rows if a is not None and a > DAYS]
for a, d, s in sorted(old, reverse=True):
    print('%4d일  %-24s %s' % (a, d, s))
print('\n30일 초과 %d개 / 전체 %d개' % (len(old), len(rows)))

if delete:
    for _, d, _ in old:
        subprocess.run(['git', 'rm', '-r', '-q', '--', d])
    print('지웠다. git commit과 push를 해야 공개 주소에서 사라진다.')
else:
    print('실제로 지우려면 --delete를 붙인다.')
