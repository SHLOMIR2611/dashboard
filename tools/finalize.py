"""Bump header version by 1, add changelog row, update Blossom date line.
usage: python3 tools/finalize.py <index.html> "DD/MM/YYYY" "changelog text" ["blossom DD/MM/YYYY, שעה HH:MM"] [NEW_VERSION e.g. A100]
Version prefix letter is kept (B…, A…); numbering continues upward."""
import re,sys
P,DATE,TXT=sys.argv[1:4]; BL=sys.argv[4] if len(sys.argv)>4 else None
s=open(P,encoding='utf-8').read()
m=re.search(r'(<span style="font-size:12px;font-weight:400;color:#999">\()([A-Z]?)(\d+)(\)</span>)',s); PFX=m.group(2) or 'B'; v=int(m.group(3))+1
if len(sys.argv)>5: PFX,v=sys.argv[5][0],int(sys.argv[5][1:])  # explicit new version, e.g. A100
s=s[:m.start()]+m.group(1)+PFX+str(v)+m.group(4)+s[m.end():]
row=f'<tr style="border-bottom:1px solid #eee"><td style="padding:8px 12px;font-weight:700">{PFX}{v}</td><td style="padding:8px 12px">{DATE}</td><td style="padding:8px 12px">{TXT}</td></tr>\n            '
k=s.index('<tbody>',s.index('changelogContent'))+len('<tbody>\n            '); s=s[:k]+row+s[k:]
# A196: keep only the newest KEEP changelog rows (user rule 15/12/2026)
KEEP=50; t0=s.index('<tbody>',s.index('changelogContent')); t1=s.index('</tbody>',t0)
body=s[t0:t1]; rows=re.findall(r'<tr style="border-bottom:1px solid #eee">.*?</tr>\s*',body,re.S)
if len(rows)>KEEP: cut=body.index(rows[KEEP]); s=s[:t0]+body[:cut].rstrip()+'\n        '+s[t1:]
if BL: s=re.sub(r'דוחות אביגל \(בלוסום\) עודכנו: [^·<]*',f'דוחות אביגל (בלוסום) עודכנו: {BL} ',s,count=1)
open(P,'w',encoding='utf-8').write(s); print(PFX+str(v))
