"""Trans-Neptunian rows of Johnston's combined list, frozen. Run: python johnston_pairs.py asteroidmoonsall.html OUT.json"""
import hashlib, html, json, re, sys
b = open(sys.argv[1], 'rb').read()
t = b.decode('utf8', 'replace')
edition = re.search(r'last updated\s*([^<]+)', t).group(1).strip()
R = []
for l in re.findall(r'<tr>(.*?)(?=<tr>|</table>)', t, re.S | re.I):
    c = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip() for x in re.findall(r'<td[^>]*>(.*?)(?=</td>|<td)', l, re.S | re.I)]
    if len(c) >= 11 and c[1] == 'TNO':
        s = c[5].replace(',', '')
        R.append(dict(name=c[0], a_au=c[2], e=c[3], separation_km=float(s) if re.fullmatch(r'[\d.]+', s) else None, separation_text=c[5], method=c[7], reported=c[8], notes=c[10]))
P = [r for r in R if 'Pluto' not in r['name']]
W = sorted([r for r in P if r['separation_km']], key=lambda r: -r['separation_km'])
json.dump(dict(source='https://www.johnstonsarchive.net/astro/asteroidmoonsall.html', edition=edition, sha256=hashlib.sha256(b).hexdigest(), column='sep. (km). The page does not define it. For pairs with a solved orbit it is the semimajor axis, for the others an estimate, so it cannot be compared one to one with a distance on the sky at one date',
               scope='rows of type TNO. The five moons of Pluto are listed apart and left out of the comparison of pairs', rows=len(R), pluto_rows=len(R) - len(P), pair_rows=len(P), pair_rows_with_a_number=len(W), names_2015_GD59=sum('GD59' in r['name'] for r in R),
               above_50000_km=[r for r in W if r['separation_km'] > 5e4], pluto=[r for r in R if 'Pluto' in r['name']], all_pairs=W + [r for r in P if not r['separation_km']]), open(sys.argv[2], 'w', newline='\n', encoding='utf8'), indent=1)
print(edition, len(R), len(P), len(W), [(r['name'], r['separation_km']) for r in W[:8]])
