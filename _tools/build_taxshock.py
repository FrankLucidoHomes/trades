#!/usr/bin/env python3
"""Build tax-analysis/index.html from _tools/taxshock_template.html.
The page reads city millage live from estimator/index.html (one copy of the data).
This script only stamps a fallback snapshot of that same data into the page.
Usage: python3 _tools/build_taxshock.py"""
import re, json, os, sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
est=open(os.path.join(R,'estimator','index.html')).read()
i=est.index('const CITIES'); j=est.index('];',i)
rows=[{"c":m[0],"n":m[1],"s":m[2],"h":float(m[3]),"x":float(m[4])} for m in re.findall(r'\{c:"([^"]+)",\s*n:"([^"]+)",\s*s:"([^"]+)",\s*h:([\d.]+),\s*x:([\d.]+)\}',est[i:j])]
if len(rows)<20: sys.exit('build_taxshock: city list not found in the estimator page')
year=int(re.search(r'const MILLAGE_YEAR\s*=\s*(\d{4})',est).group(1))
cap=re.search(r'The cap is ([^<]*?)\.</li>',est); cap=cap.group(1) if cap else ''
t=open(os.path.join(R,'_tools','taxshock_template.html')).read()
assert t.count('/*SNAPSHOT*/null/*END*/')==1
out=t.replace('/*SNAPSHOT*/null/*END*/',json.dumps({"cities":rows,"year":year,"cap":cap},separators=(',',':')))
d=os.path.join(R,'tax-analysis'); os.makedirs(d,exist_ok=True)
open(os.path.join(d,'index.html'),'w').write(out)
json.dump({"name":"Michigan Tax Analysis Calculator","short_name":"MI Tax Calc","start_url":"./","scope":"./","display":"standalone","background_color":"#f3f5f6","theme_color":"#0f2d5c","icons":[{"src":"../estimator/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"../estimator/icon-512.png","sizes":"512x512","type":"image/png"}]},open(os.path.join(d,'manifest.json'),'w'))
print(len(rows),'cities,',year,'millage, cap:',cap)
