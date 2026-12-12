import json, re, os, tempfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen, Request
SOURCE = 'https://wildrift.leagueoflegends.com/en-us/news/'
class Cards(HTMLParser):
    def __init__(self):
        super().__init__(); self.href=None; self.parts=[]; self.cards=[]
    def handle_starttag(self, tag, attrs):
        if tag == 'a': self.href=dict(attrs).get('href'); self.parts=[]
    def handle_data(self, data):
        if self.href and data.strip(): self.parts.append(data.strip())
    def handle_endtag(self, tag):
        if tag == 'a' and self.href:
            self.cards.append((self.href,self.parts)); self.href=None

def parse(html):
    parser=Cards(); parser.feed(html); items={}
    for href, parts in parser.cards:
        link=urljoin(SOURCE,href); u=urlsplit(link)
        if u.scheme!='https' or u.netloc!='wildrift.leagueoflegends.com' or not re.fullmatch(r'/en-us/news/[^/]+/[^/]+/?',u.path): continue
        for i, part in enumerate(parts[:-1]):
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z',part): continue
            try: date=datetime.fromisoformat(part.replace('Z','+00:00'))
            except ValueError: continue
            headline=parts[i+1]; link=u._replace(query='',fragment='').geturl()
            items[link]={'headline':headline,'date':date.isoformat().replace('+00:00','Z'),'link':link}; break
    if not items: raise ValueError('No Riot article cards recognized; retaining previous output')
    return sorted(items.values(),key=lambda x:(x['date'],x['link']),reverse=True)

def write(items,path):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        temp=f.name
        try: json.dump(items,f,ensure_ascii=False,indent=2); f.write('\n')
        except Exception: os.unlink(temp); raise
    try: os.replace(temp,path)
    finally:
        if os.path.exists(temp): os.unlink(temp)

def main():
    with urlopen(Request(SOURCE,headers={'User-Agent':'LLF-news/1.0'}),timeout=30) as response:
        if response.geturl()!=SOURCE: raise ValueError('Unexpected redirect')
        raw=response.read(5_000_001)
        if len(raw)>5_000_000: raise ValueError('Response too large')
    write(parse(raw.decode('utf-8')),Path(__file__).with_name('news.json'))
if __name__=='__main__': main()
