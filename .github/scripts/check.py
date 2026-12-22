"""Check local assets and remote references without sending any credentials."""
import html
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

root=Path(__file__).resolve().parents[2]
text=(root/'README.md').read_text(encoding='utf-8')
links=set(html.unescape(s) for s in re.findall(r'(?:src="|href="|\]\()([^")\s]+)',text))
anchors={re.sub(r'[^a-z0-9 -]','',h.lower()).replace(' ','-') for h in re.findall(r'^## (.+)$',text,re.M)}
errors=[]
for url in sorted(links):
    if url.startswith('#'):
        if url[1:] not in anchors:
            errors.append(url)
    elif url.startswith('./assets/'):
        svg=ET.parse(root/url).getroot()
        assert svg.tag=='{http://www.w3.org/2000/svg}svg'
        assert not any(e.tag.endswith(('script','foreignObject')) for e in svg.iter())
    elif url.startswith('https://'):
        if '--offline' in sys.argv:
            continue
        for attempt in range(3):
            try:
                req=urllib.request.Request(url,headers={'User-Agent':'GitHub-Profile-Link-Check/1.0'})
                with urllib.request.urlopen(req,timeout=10) as res:
                    print(res.status,url)
                break
            except urllib.error.HTTPError as exc:
                if exc.code in (401,403,429,999):
                    print(f'::warning::Blocked or rate limited ({exc.code}) {url} — verify manually')
                    break
                reason=str(exc)
            except (OSError,ValueError) as exc:
                reason=str(exc)
            if attempt==2:
                errors.append(url+' '+reason)
            else:
                time.sleep(2)
    elif not url.startswith('mailto:'):
        errors.append(url)
if errors:
    raise SystemExit('\n'.join(errors))
print('Checked',len(links),'references', '(remote requests skipped)' if '--offline' in sys.argv else '')
