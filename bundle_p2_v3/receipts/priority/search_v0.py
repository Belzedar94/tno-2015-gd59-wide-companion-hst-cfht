"""Live search for an earlier report of a companion of 2015 GD59. Stores for each source the address, time, status, size, hash and every place where the name occurs. Run: python search_v0.py OUT.json"""
import concurrent.futures as cf
import hashlib, html, json, re, sys, time, urllib.parse, urllib.request

q = urllib.parse.quote
NAMES = re.compile(r'2015[\s_]*(?:&nbsp;)?GD[\s_{<sub>}]*59|15GD59|K15G59D', re.I)
S = dict(
    johnston_companions='https://www.johnstonsarchive.net/astro/asteroidmoonsall.html',
    johnston_tno_list='https://www.johnstonsarchive.net/astro/tnoslist.html',
    grundy_live='http://www2.lowell.edu/users/grundy/tnbs/status.html',
    grundy_archived='https://web.archive.org/web/2026/http://www2.lowell.edu/users/grundy/tnbs/status.html',
    grundy_captures='https://web.archive.org/cdx/search/cdx?url=www2.lowell.edu/users/grundy/tnbs/status.html&output=json&from=2025&fl=timestamp,statuscode,digest',
    jpl_satellites='https://ssd-api.jpl.nasa.gov/sb_sat.api',
    jpl_object='https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015%20GD59&alt-des=true&phys-par=true&full-prec=true',
    mpc_object='https://minorplanetcenter.net/db_search/show_object?object_id=2015+GD59',
    cbet_index='https://www.cbat.eps.harvard.edu/cbet/RecentCBETs.html',
    arxiv_name='https://export.arxiv.org/api/query?search_query=' + q('all:"2015 GD59"') + '&max_results=20',
    arxiv_new='https://export.arxiv.org/api/query?search_query=' + q('(abs:"trans-Neptunian" OR abs:"transneptunian" OR abs:"Kuiper belt" OR abs:TNO OR abs:KBO) AND (abs:binary OR abs:binaries OR abs:companion OR abs:satellite)') + '&max_results=80&sortBy=submittedDate&sortOrder=descending',
    zenodo_name='https://zenodo.org/api/records?q=' + q('"2015 GD59"') + '&size=25&sort=bestmatch',
    zenodo_topic='https://zenodo.org/api/records?q=' + q('wide binary trans-Neptunian object') + '&size=25&sort=bestmatch',
    datacite_name='https://api.datacite.org/dois?query=' + q('"2015 GD59"') + '&page%5Bsize%5D=25',
    openalex_name='https://api.openalex.org/works?search=' + q('"2015 GD59"') + '&per-page=25',
    openalex_topic='https://api.openalex.org/works?search=' + q('wide trans-Neptunian binary Hubble') + '&filter=from_publication_date:2026-01-01&per-page=50',
    crossref_icarus='https://api.crossref.org/works/10.1016/j.icarus.2026.117165',
    ssols_data='https://www.ssols.space/data',
    ads='https://api.adsabs.harvard.edu/v1/search/query?q=' + q('full:"2015 GD59"') + '&fl=bibcode,title')


def one(k):
    u = S[k]
    r = dict(source=k, url=u)
    for n in range(3):
        r['utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-client'}), timeout=50) as f:
                b, r['http'], r['final_url'] = f.read(), f.status, f.url
            break
        except urllib.error.HTTPError as e:
            b, r['http'] = e.read(), e.code
            if e.code not in (429, 503):
                break
        except Exception as e:
            b, r['http'], r['error'] = b'', None, repr(e)[:200]
        time.sleep(6)
    t = html.unescape(b.decode('utf8', 'replace'))
    r.update(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), name_found=[re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t[max(0, m.start() - 80):m.end() + 120])).strip() for m in NAMES.finditer(t)][:6])
    if k == 'grundy_captures':
        r['captures'] = t[:1500]
    if k.startswith(('zenodo', 'datacite', 'openalex')) and b[:1] == b'{':
        j = json.loads(b)
        r['records'] = (j.get('hits', {}).get('total') if 'hits' in j else j.get('meta', {}).get('total', j.get('meta', {}).get('count')))
        r['titles'] = [str(x.get('metadata', {}).get('title') or x.get('attributes', {}).get('titles') or x.get('title'))[:160] for x in (j.get('hits', {}).get('hits') if 'hits' in j else j.get('data') or j.get('results') or [])][:50]
    if k.startswith('arxiv'):
        r['titles'] = [re.sub(r'\s+', ' ', x)[:160] for x in re.findall(r'<entry>.*?<title>(.*?)</title>', t, re.S)][:80]
    return r


if __name__ == '__main__':
    with cf.ThreadPoolExecutor(6) as ex:
        R = list(ex.map(one, S))
    with open(sys.argv[1], 'w', newline='\n', encoding='utf8') as f:
        json.dump(R, f, indent=1, ensure_ascii=True)
        f.write('\n')
    for r in R:
        print(r['source'], r['http'], r['bytes'], r.get('records'), len(r['name_found']), r.get('error', ''))
