"""Build original SVG atlas using public-domain Natural Earth 1:50m data."""
import json,urllib.request,hashlib,html
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
url='https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_50m_admin_0_countries.geojson'
with urllib.request.urlopen(url,timeout=25) as f:raw=f.read()
data=json.loads(raw); countries={x['code']:x for x in json.loads((ROOT/'public/countries.json').read_text())}
regions={'North America':'آمریکای شمالی','South America':'آمریکای جنوبی','Europe':'اروپا','Africa':'آفریقا','Asia':'آسیا','Oceania':'اقیانوسیه','Antarctica':'جنوبگان'}
esc=lambda x:html.escape(str(x),quote=True)
parts=defaultdict(list); covered=set()
def xy(p):return f'{(p[0]+180)*2.5+10:.1f} {(90-p[1])*2.5+10:.1f}'
def path(poly):return ' '.join('M'+'L'.join(xy(p) for p in ring)+'Z' for ring in poly if len(ring)>2)
for f in data['features']:
 p=f['properties'];g=f['geometry'];reg=p['CONTINENT']
 if not g:continue
 if reg not in regions:reg='Oceania'
 code=p['ISO_A2'];code=code if code in countries else p.get('ISO_A2_EH','')
 # No fabricated country data for territories / disputed map units.
 # Only exact primary country feature is assigned a catalogue record.
 if p['ADM0_A3'] in ('IOA','ATC'):code=''
 c=countries.get(code); name=c['name'] if c else p.get('NAME_FA') or p['NAME'];en=c['name_en'] if c else p['NAME']
 if c:covered.add(code);reg=c['continent']
 d=' '.join(path(poly) for poly in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]))
 parts[reg].append(f'<path class="atlas-country" data-code="{esc(code if c else "")}" data-fa="{esc(name)}" data-en="{esc(en)}" data-continent="{esc(reg)}" role="button" tabindex="-1" aria-label="{esc(name)} — {esc(en)}" fill-rule="evenodd" d="{d}"/>')
assert covered==set(countries),(set(countries)-covered)
svg='<svg class="atlas-map" viewBox="0 0 920 470" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="Interactive world map"><g class="atlas-world">'
for r in regions:svg+=f'<g class="atlas-region" data-continent="{r}" data-fa="{regions[r]}">'+''.join(parts[r])+'</g>'
svg+='</g></svg>'
section='''<section class="atlas panel" aria-labelledby="atlas-title"><div class="atlas-heading"><h2 id="atlas-title">اطلس تعاملی جهان <bdi lang="en" dir="ltr">Interactive Atlas</bdi></h2><p>کشیدن نقشه برای حرکت، بزرگ‌نمایی و انتخاب کشور · Drag, zoom &amp; explore</p></div><div class="atlas-study-summary"><span>پیشرفت مطالعه / Study progress</span><progress id="atlas-study-progress" max="195" value="0" aria-label="Study progress"></progress><bdi id="atlas-study-count" dir="ltr">0 / 195</bdi></div><div class="atlas-view-tools"><label>فعالیت / Activity<select id="atlas-activity"><option value="explore">مرور / Explore</option><option value="paint">رنگ‌آمیزی / Paint</option><option value="quiz">آزمون نقشه / Map quiz</option></select></label><label>نمای نقشه / View<select id="atlas-view"><option value="globe">کره زمین / 3D Globe</option><option value="flat">نقشه تخت / Flat map</option></select></label><label>پوسته / Style<select id="atlas-style"><option value="color">آموزشی / Colorful</option><option value="classic">کلاسیک / Classic</option><option value="night">شب / Night</option></select></label><label><input id="atlas-grid" type="checkbox" checked>شبکه و اقیانوس‌ها / Grid &amp; oceans</label><small id="atlas-globe-status" role="status"></small></div><div class="atlas-toolbar"><label>حالت نقشه / Mode<select id="atlas-mode"><option value="country">کشورها / Countries</option><option value="continent">قاره‌ها / Continents</option></select></label><label>جست‌وجو / Search<input id="atlas-search" type="search" placeholder="ایران / Iran" autocomplete="off"></label><label>قاره / Continent<select id="atlas-filter"><option value="All">همه / All</option>'''
for r,fa in regions.items():section+=f'<option value="{r}">{fa} / {r}</option>'
section+='''</select></label><div class="atlas-actions"><button type="button" id="atlas-minus" aria-label="Zoom out">−</button><output id="atlas-zoom">100%</output><button type="button" id="atlas-plus" aria-label="Zoom in">+</button><button type="button" id="atlas-reset">بازنشانی / Reset</button><button type="button" id="atlas-expand" aria-pressed="false">⛶ بزرگ‌نمایی صفحه</button></div></div><div id="atlas-results" class="atlas-results" hidden></div><div id="atlas-paint-tools" class="atlas-mode-tools" hidden><label>رنگ / Color <input type="color" id="atlas-paint-color" value="#eb7755"></label><span id="atlas-painted-count"></span><button type="button" id="atlas-paint-clear">پاک کردن / Clear</button><button type="button" id="atlas-paint-export">خروجی رنگ‌ها / Export JSON</button></div><div id="atlas-quiz-tools" class="atlas-mode-tools" hidden><strong id="atlas-quiz-prompt"></strong><span id="atlas-quiz-score"></span><span id="atlas-quiz-result" role="status"></span><button type="button" id="atlas-quiz-next" disabled>بعدی / Next</button></div><fieldset id="atlas-geography" class="atlas-geography"><legend>لایه‌های جغرافیایی / Geography layers</legend><div class="geo-toggles"><label><input type="checkbox" value="river">رودخانه / Rivers</label><label><input type="checkbox" value="lake">دریاچه / Lakes</label><label><input type="checkbox" value="sea">دریا و خلیج / Seas &amp; gulfs</label><label><input type="checkbox" value="mountain">کوه / Mountains</label><label><input type="checkbox" value="waterfall">آبشار / Waterfalls</label><label><input type="checkbox" value="landmark">آثار تاریخی / Landmarks</label></div><label>عارضه / Feature <select id="atlas-geo-select"><option value="">انتخاب / Select</option></select></label><small id="atlas-geo-status" role="status"></small><div id="atlas-geo-details" hidden aria-live="polite"></div></fieldset><div class="atlas-stage">'''+svg+'''<div class="atlas-tooltip" id="atlas-tooltip" hidden><span id="atlas-fa"></span><bdi id="atlas-en" lang="en" dir="ltr"></bdi></div></div><div class="atlas-legend" aria-label="قاره‌ها">'''
for r,fa in regions.items():section+=f'<button type="button" data-continent="{r}" aria-pressed="false"><span>{fa}</span><bdi lang="en" dir="ltr">{r}</bdi></button>'
section+='''</div><section id="atlas-info" class="atlas-info" hidden aria-live="polite"><div class="atlas-info-head"><h3 id="atlas-country-title"></h3><button type="button" id="atlas-close" aria-label="Close country details">×</button></div><div id="atlas-facts"></div><button type="button" id="atlas-study" aria-pressed="false" hidden>ثبت مطالعه / Mark studied</button><button type="button" id="atlas-learn">فلش‌کارت کشور / Learn</button></section><small class="atlas-note">نمای آموزشی؛ مرزها و وابستگی‌های جغرافیایی تقریبی و مبتنی بر داده منبع هستند. <bdi lang="en" dir="ltr">Natural Earth · Public Domain · 1:50m</bdi></small></section>'''
p=ROOT/'public/index.html';s=p.read_text();start=s.index('<section class="atlas panel"');end=s.index('<flags-game>',start);p.write_text(s[:start]+section+s[end:])
(ROOT/'public/atlas-fragment.html').write_text(section)
(ROOT/'docs/atlas-source.json').write_text(json.dumps({'source':url,'license':'Public domain','terms':'https://www.naturalearthdata.com/about/terms-of-use/','sha256':hashlib.sha256(raw).hexdigest(),'scale':'1:50m','catalogue_coverage':len(covered),'map_units':len(data['features']),'method':'Natural Earth admin-0 features; ISO_A2/EH match, catalogue continent convention; territories without catalogue data are labelled separately. Political boundaries not authoritative.'},indent=2)+'\n')
print('atlas:',len(covered),'catalogue countries;',sum(map(len,parts.values())),'map units;',len(section),'characters')

