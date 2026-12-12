import unittest, tempfile, json
from pathlib import Path
from fetch_news import parse, write

def card(path,date='2020-01-01T02:00:00.000Z',title='Fixture headline'):
    return f'<a href="{path}"><span>Category</span><time>{date}</time><h2>{title}</h2><p>Not copied</p></a>'
class Tests(unittest.TestCase):
    def test_schema(self):
        x=parse(card('/en-us/news/game-updates/example/'))[0]
        self.assertEqual(set(x),{'headline','date','link'}); self.assertEqual(x['headline'],'Fixture headline')
    def test_sort_dedupe(self):
        a=card('/en-us/news/game-updates/a/'); b=card('/en-us/news/game-updates/b/','2020-02-01T00:00:00Z')
        self.assertEqual([x['link'].split('/')[-2] for x in parse(a+b+a)],['b','a'])
    def test_external(self):
        with self.assertRaises(ValueError): parse(card('https://example.org/en-us/news/a/b/'))
    def test_invalid(self):
        with self.assertRaises(ValueError): parse(card('/en-us/news/a/b/','2020-99-01T00:00:00Z'))
    def test_empty(self):
        with self.assertRaises(ValueError): parse('<html>error</html>')
    def test_write(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'news.json'; x=parse(card('/en-us/news/a/b/')); write(x,p); self.assertEqual(json.loads(p.read_text()),x)
if __name__=='__main__': unittest.main()
