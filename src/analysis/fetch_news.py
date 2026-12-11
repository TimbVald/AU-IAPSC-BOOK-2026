import urllib.request, json, re, time, sys

def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            return urllib.request.urlopen(req, timeout=60).read()
        except Exception as e:
            print('retry', i, e, file=sys.stderr)
            time.sleep(3 * (i + 1))
    raise SystemExit('failed ' + url)

base = 'https://au-iapsc.org/wp-json/wp/v2/posts?per_page=100&_fields=id,date,link,title,excerpt'
d = json.loads(get(base))
print(len(d), 'posts')
out = []
for p in d:
    exc = re.sub(r'<[^>]+>', '', p['excerpt']['rendered']).strip()
    out.append({'date': p['date'][:10], 'link': p['link'],
                'title': re.sub(r'<[^>]+>', '', p['title']['rendered']),
                'excerpt': exc})
    print(p['date'][:10], '|', exc[:200])
json.dump(out, open('data/raw/news_articles.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved data/raw/news_articles.json')
