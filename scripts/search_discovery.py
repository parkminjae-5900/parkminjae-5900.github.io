"""Static search entry points. Source snapshots are not operating guarantees."""
import json
import re
from urllib.parse import quote
from collections import defaultdict
from html import escape as e
import xml.etree.ElementTree as ET
from funeral_hall_photos import BASE, facility_id, repair_photo_page

APP = 'https://ongyeol-development.parkmj0378.chatgpt.site'
PROVINCES = dict(zip(
    ['서울특별시','부산광역시','대구광역시','인천광역시','광주광역시','대전광역시','울산광역시','세종특별자치시','경기도','강원특별자치도','충청북도','충청남도','전북특별자치도','전라남도','경상북도','경상남도','제주특별자치도'],
    ['seoul','busan','daegu','incheon','gwangju','daejeon','ulsan','sejong','gyeonggi','gangwon','chungbuk','chungnam','jeonbuk','jeonnam','gyeongbuk','gyeongnam','jeju']))
BEGIN, END = '<!-- search-discovery:start -->', '<!-- search-discovery:end -->'

def ld(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')

def links():
    return f'<nav class="directory-index" aria-label="장례 준비 안내"><a href="/funeral-halls/provinces/">시·도별 장례식장</a><a href="/burial-places/">장지·봉안당·수목장</a><a href="/cost.html">장례비용 안내</a><a href="{APP}/">온결로 예상비용 알아보기</a></nav>'

def block(source, content):
    value = BEGIN + '<section class="family-nohall-guide">' + content + '</section>' + END
    if BEGIN in source:
        source = re.sub(re.escape(BEGIN)+'.*?'+re.escape(END), lambda _:value, source, flags=re.S)
    elif '</main>' in source:
        source = source.replace('</main>',value+'</main>',1)
    else:
        source = source.replace('</body>',value+'</body>',1)
    if 'href="/assets/family-nohall-guide.css"' not in source:
        source = source.replace('</head>','<link rel="stylesheet" href="/assets/family-nohall-guide.css"></head>',1)
    return source

def page(path, title, desc, body, items=()):
    url = BASE + path
    if path.endswith('index.html'): url = url[:-10]
    graph = [{'@type':'CollectionPage','@id':url+'#page','url':url,'name':title,'description':desc,'inLanguage':'ko-KR'},
             {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'다함상조','item':BASE},{'@type':'ListItem','position':2,'name':title,'item':url}]}]
    if items:
        graph.append({'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i+1,'name':name,'url':url+'#'+ident} for i,(ident,name) in enumerate(items)]})
    out = f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | 다함상조</title><meta name="description" content="{e(desc,quote=True)}"><meta name="robots" content="index,follow,max-snippet:-1"><meta name="daham-directory" content="source-records"><link rel="canonical" href="{url}"><meta property="og:title" content="{e(title,quote=True)} | 다함상조"><meta property="og:description" content="{e(desc,quote=True)}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><link rel="stylesheet" href="/assets/family-nohall-guide.css"><script type="application/ld+json">{ld({"@context":"https://schema.org","@graph":graph})}</script></head><body class="directory-page"><header class="directory-hero"><div class="directory-wrap"><a href="/">다함상조 홈</a><h1>{e(title)}</h1><p>{e(desc)}</p></div></header><main class="directory-wrap">{links()}{body}</main><footer><div class="directory-wrap"><a href="tel:16006131">다함상조 상담 1600-6131</a><p>시설의 운영 주체와 다함상조는 다릅니다. 협약·예약 가능 여부를 뜻하는 목록이 아닙니다.</p>{links()}</div></footer></body></html>\n'
    out = out.replace('</head>', '<script src="/analytics-config.js" defer></script><script src="/analytics-tracking.js" defer></script><script src="/assets/funeral-hall-directory.js" defer></script></head>', 1)
    return repair_photo_page(out,url,{'facility_id':None,'photo':None,'directory':True})[0]

def enhance(root, outputs, raw, records, evidence, holds, photos, pilots, regions, card):
    new_pages = []
    groups = defaultdict(list)
    for row in raw['items']: groups[row['ctpv']].append(row)
    burial = json.loads((root/'data/burial-discovery.json').read_text(encoding='utf-8'))
    burial_groups = defaultdict(list)
    for row in burial['items']: burial_groups[row['province']].append(row)
    for kind, grouping in [('funeral-halls/provinces',groups),('burial-places',burial_groups)]:
        burial_mode = kind == 'burial-places'
        label = '장지·봉안당·수목장' if burial_mode else '장례식장'
        index_body = '<section><h2>지역을 선택하세요</h2><p>회원과 일반 방문자 모두 로그인 없이 목록과 안내를 볼 수 있습니다. 아래 목록은 수집 당시 기록이며 현재 운영·예약·이용자격·요금은 시설 확인이 필요합니다.</p><nav class="directory-index" aria-label="시도 선택">'
        for province, slug in PROVINCES.items():
            rows = grouping.get(province,[])
            if not rows: continue
            path = f'{kind}/{slug}.html'
            index_body += f'<a href="/{path}">{province} {label} · {len(rows)}개 기록</a>'
            title = f'{province} {label} 찾기'
            desc = f'{province} {label} {len(rows)}개 수집 기록의 이름과 주소, 이용 전 확인사항을 살펴보고 장례비용 안내와 온결 예상견적으로 이어가세요.'
            timestamp = (burial['collectedAt'] if burial_mode else raw['updatedAt'])[:10]
            body = f'<p><a href="/{kind}/">전국 {label} 목록</a></p><section><h2>이 목록을 읽는 방법</h2><p>자료 수집 시점: {e(timestamp)}. 현재 운영 확인일이 아닙니다. 행정구역은 원자료에 옛 명칭이 남아 있을 수 있습니다. 이용 전 시설명과 주소를 함께 확인하세요.</p></section>'
            body += '<section><h2>시설 이름이나 주소로 찾기</h2><label for="hall-filter">이 지역의 시설명·주소</label><input id="hall-filter" type="search" placeholder="시설명 또는 시·군·구 입력" autocomplete="off"><p id="filter-status" role="status" aria-live="polite">선택한 시·도의 전체 기록을 보여 드립니다.</p><noscript><p>검색창 없이도 아래 지역별 전체 목록과 시설 링크를 이용할 수 있습니다.</p></noscript></section>'
            districts = defaultdict(list)
            for row in rows: districts[row['district'] if burial_mode else row['sigungu']].append(row)
            body += '<nav class="directory-index" aria-label="지역 내 목록">'+''.join(f'<a href="#district-{i}">{e(d)} {len(v)}개</a>' for i,(d,v) in enumerate(sorted(districts.items())))+'</nav>'
            items = []
            for i,(district, entries) in enumerate(sorted(districts.items())):
                body += f'<section id="district-{i}"><h2>{e(district)} {label}</h2><div class="hall-grid">'
                for row in sorted(entries,key=lambda r:r['name'] if burial_mode else r['fcltNm']):
                    if burial_mode:
                        ident,name = row['id'],row['name']
                        body += f'<article class="hall-card" id="{e(ident)}" data-burial-id="{e(ident)}"><h3>{e(name)}</h3><dl><dt>자료상 시설 종류</dt><dd>{e(row["category"])}</dd><dt>자료상 주소</dt><dd>{e(row["address"])}</dd></dl><p>운영·안치 가능 여부와 사용기간, 관리비, 이용자격은 시설에 확인하세요. 확인되지 않은 요금은 표시하지 않습니다.</p><a class="detail-link" href="{APP}/facility-library.html?kind=jangji&amp;id={quote(ident)}">온결에서 {e(name)} 살펴보기 →</a><p><a href="tel:16006131">이 장지 이용과 비용 상담 · 1600-6131</a></p></article>'
                    else:
                        ident = facility_id(row)
                        name = evidence.get(ident,{}).get('display_name_review',{}).get('display_name',row['fcltNm'])
                        body += card(row,evidence,holds,photos,pilots)
                    if ident not in holds: items.append((ident,name))
                body += '</div></section>'
            body += '<section class="family-nohall-guide"><h2>비용은 무엇을 비교해야 하나요?</h2><p>장례식장 빈소·안치·입관 비용, 상조 상품비, 음식·접객비, 차량·화장 비용과 장지 사용료·관리비를 나누어 비교하세요. 사용기간과 인원, 이용자격에 따라 달라지므로 시설명만으로 총액을 확정하지 않습니다.</p><p>장지는 봉안당·봉안묘·수목장 등 형태와 사용기간, 갱신 조건을 함께 확인하세요. 화장 예약과 장지 계약은 별도 절차입니다.</p>'+links()+'</section>'
            outputs[path] = page(path,title,desc,body,items); new_pages.append(path)
        index_body += '</nav></section><section class="family-nohall-guide"><h2>시설 선택 후 준비할 사항</h2><p>장례식장은 빈소 이용시간·안치·입관 조건을, 장지는 안치 형태·사용기간·관리 조건을 확인합니다. 시설 선택이 끝나면 비용 항목별 포함·별도·미확정 내역을 나누어 온결에서 예상비용을 살펴보세요.</p><a href="/cremation-burial-guide.html">화장·장지 준비 절차</a></section>'
        path = f'{kind}/index.html'
        outputs[path] = page(path,f'전국 시·도별 {label} 안내',f'전국 {sum(map(len,grouping.values())):,}개 {label} 수집 기록을 지역별로 찾아보고 시설 선택과 비용 확인을 준비하세요.',index_body)
        new_pages.append(path)
    targets = set(outputs).intersection(p['page'] for ev in evidence.values() for p in ev.get('pages',[]))
    targets.update(x['page'] for x in regions)
    targets.update(p for p in outputs if p.startswith('funeral-halls/') and p not in new_pages)
    targets.update(['index.html','regions.html','cost.html','funeral-hall-cost.html','cremation-burial-guide.html','funeral-hospital-guide.html'])
    for path in sorted(targets):
        source = outputs.get(path) or (root/path).read_text(encoding='utf-8')
        outputs[path] = block(source,'<h2>장례식장·장지·장례비용을 함께 확인하세요</h2><p>지역별 시설 안내를 살펴보고, 온결에서 가족 상황에 맞는 예상비용을 확인할 수 있습니다.</p>'+links())
    tree = ET.fromstring(outputs['sitemap.xml']); ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    known = {x.text for x in tree.findall('{*}url/{*}loc')}
    for path in new_pages:
        url = BASE + (path[:-10] if path.endswith('index.html') else path)
        if url not in known:
            ET.SubElement(ET.SubElement(tree,'{'+ns+'}url'),'{'+ns+'}loc').text = url
    outputs['sitemap.xml'] = ET.tostring(tree,encoding='unicode',xml_declaration=True)
