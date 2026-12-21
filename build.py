"""Build the static site with Python 3. Data uses the JSON subset of YAML."""
import json, itertools, re
from pathlib import Path
from urllib.parse import quote_plus
from html import escape as e
from datetime import datetime
def read(name):
    return json.loads(Path(name+'.yml').read_text())
s=read('site')
pubs=sorted(read('publications'),key=lambda x:-x['year'])
def link(url, label, *, new_tab=None, download=False, markup=False):
    if not url:
        return ''
    if new_tab is None:
        new_tab=url.startswith(('https://', 'http://'))
    content=label if markup else e(label)
    attrs=''
    if new_tab:
        attrs=' target="_blank" rel="noopener noreferrer"'
        content+='<span class="out" aria-hidden="true">&nbsp;↗</span><span class="sr"> (opens in a new tab)</span>'
    elif download:
        attrs=' download'
        content+='<span aria-hidden="true"> ↓</span>'
    return f'<a href="{e(url)}"{attrs}>{content}</a>'
def heading(t):
    return '<h2>'+e(t)+'</h2>'
def para(t):
    return '<p>'+e(t)+'</p>'
def paragraphs(body):
    return ''.join(para(part) for part in body.split('\n\n'))
def paper(x,featured=False):
    parts=x['citation'].split('. ',2)
    if len(parts)!=3: return '<article>'+e(x['citation'])+'</article>'
    authors,title,source=map(e,parts)
    authors=authors.replace('Chowdhury S','<b>Chowdhury S</b>')
    doi=x['doi']
    url='https://doi.org/'+doi if doi else ''
    title=link(url,parts[1]) if url else title
    if featured:
        journal=source.split('.')[0].split(',')[0]
        return f'<article><div class="label">{journal} &nbsp; / &nbsp; {x["year"]}</div><h3>{title}</h3><div class="authors">{authors}.</div></article>'
    # Journal citations start with the journal name followed by a period or
    # comma and the year. Skip status lines and multipart book references.
    journal=re.fullmatch(r'([^;]+?)([.,]\s+\d{4}\b.*)',parts[2])
    if journal:
        source=f'<cite>{e(journal[1])}</cite>{e(journal[2])}'
    identifier=link(url,'doi:'+doi) if doi else ''
    return f'<article><h3>{title}</h3><div class="authors">{authors}.</div><div class="source">{source} {identifier}</div></article>'
def rows(items):
    out=''
    for item in items:
        date,body=item.split(': ',1)
        out+='<article class="row"><b>'+e(date)+'</b><span>'+e(body).replace('*Cell*','<i>Cell</i>')+'</span></article>'
    return out
def news_rows(items, *, preview=False):
    by_year={}
    for item in items:
        date=item['date']
        fmt=('%Y','%b %Y','%b %d, %Y')[date.count(' ')]
        year=datetime.strptime(date,fmt).strftime('%Y')
        # Asterisks mark journal names in news text and mobile headlines.
        body=re.sub(r'\*([^*]+)\*', r'<cite>\1</cite>', e(item['text']))
        if item.get('url'):
            label=item['label']
            if label not in item['text']:
                raise ValueError(f'Missing news link label: {label}')
            body=body.replace(e(label),link(item['url'],label),1)
        headline=e(item.get('headline',''))
        by_year.setdefault(year,[]).append(f'<article class="news-item" data-headline="{headline}"><div>{body}</div></article>')
    out=[]
    years=sorted(by_year,reverse=True)
    if not preview and len(years)>1:
        links=''.join(link('#year-'+year,year) for year in years)
        out.append(f'<div class="years" role="navigation" aria-label="News by year">{links}</div>')
    tag='h3' if preview else 'h2'
    layout='news-preview' if preview else 'block'
    for year in years:
        label=f'<{tag}><time datetime="{year}">{year}</time></{tag}>'
        stories=''.join(by_year[year])
        out.append(f'<section class="{layout}" id="year-{year}">{label}<div>{stories}</div></section>')
    return ''.join(out)
news=read('news')
email=link('mailto:'+s['email'] if s['email'] else '',s['email'])
profiles=''.join(link(s[k],t) for k,t in [('scholar','Google Scholar'),('orcid','ORCID'),('pubmed','PubMed')] if s[k])
bio=paragraphs(s['bio'])
note='<small>* Equal contribution.</small>'
cv_pdf='Chowdhury-CV.pdf?v=4'
download=link(cv_pdf,'Download CV',download=True)
open_cv=link(cv_pdf,'Open PDF (4 pages)',new_tab=True)
themes=[section for section in s['research'] if section['id'].startswith('theme-')]
home_name=s.get('home_name',s['name'])
credentials=e(s['credentials'])
identity=e(s['title']) if s['lab'] else f'{e(home_name)}, <span>{credentials}</span>'
position, _, department = s['role'].split(', Columbia')[0].partition(', Department')
affiliation = f'<span>Department{e(department)}</span>' if department else ''
home=f"""<div class="hero"><div class="wrap split"><div>
<img class="cuimc" src="assets/cuimc.svg" width="516" height="45" alt="Columbia University Irving Medical Center">
<h1>{identity}</h1>
<div class="position">{e(position)}{affiliation}</div></div>
<div class="actions"><div class="links">{download}{email}</div><div class="profiles">{profiles}</div></div>
</div></div>
<div class="wrap">
<section class="section"><div class="bar"><h2>Selected publications</h2>{link('publications.html','All publications →')}</div>
<div class="features">{''.join(paper(x,True) for x in pubs if x['selected'])}</div>{note}</section>"""
if not s['lab']:
    home+=f'''<section class="block home-news" id="news">{heading('News')}
<div>{news_rows(news[:3],preview=True)}
<div class="all-news">{link('news.html','All news →')}</div></div></section>'''
    home+=f"""<section class="block biography" id="biography">
<div class="bio-heading"><h2>Biography</h2>
<span class="portrait"><img src="assets/sri-portrait.webp" alt="{e(home_name)}" width="1254" height="1254" decoding="async"></span></div>
<div class="bio-copy">{bio}</div></section>"""
def funder(item):
    asset=e(item['logo'])
    logo=f'<img src="assets/{asset}" alt="{e(item["name"])}" loading="lazy">'
    agency=f'<span class="agency">{e(item["agency"])}</span>' if item.get('agency') else ''
    return (f'<li class="logo-{Path(asset).stem}"><div class="funding-mark">{logo}{agency}</div>'
            f'<span>{e(item["award"])}</span></li>')
if s.get('funding'):
    home+='<section class="funding" id="funding">'+heading('Funding')+'<ul>'+''.join(map(funder,s['funding']))+'</ul></section>'
home+='</div>'
def block(title,body,anchor=''):
    return f'<section class="block" id="{anchor or title.lower().replace(" ","-")}">{heading(title)}<div>{body}</div></section>'
def study(entry):
    title='<h3>'+e(entry['heading'])+'</h3>' if entry.get('heading') else ''
    links=[link('https://doi.org/'+doi,label) for label,doi in entry.get('papers',[])]
    if entry.get('publication'):
        label,year=entry['publication']
        links.append(link('publications.html#year-'+str(year),label+' →'))
    refs='<div class="refs">'+''.join(links)+'</div>' if links else ''
    status='<p class="status">'+e(entry['status'])+'</p>' if entry.get('status') else ''
    return '<article>'+title+paragraphs(entry['body'])+refs+status+'</article>'
def research_section(section):
    label='<div class="label">'+e(section['label'])+'</div>' if section.get('label') else ''
    title=label+heading(section['title'])
    body=''.join(map(study,section['studies']))
    return '<section class="block" id="'+e(section['id'])+'"><div>'+title+'</div><div>'+body+'</div></section>'
areas={t['id']:t for t in s['research']}
research=research_section(areas['overview'])
def project_link(theme):
    anchor=e(theme['id'])
    return f'<a id="{anchor}" href="projects.html#{anchor}">{e(theme["title"])}<span aria-hidden="true">→</span></a>'
research+=block('Research areas','<div class="index">'+''.join(map(project_link,themes))+'</div>','areas')
projects='\n'.join(research_section(t) for t in s['research'] if t['id'] not in ('overview','approach'))
def method(item):
    anchor=e(item['id'])
    diagram=f'<img src="assets/methods/{anchor}.svg?v=12" alt="{e(item["diagram"])}" width="136" height="{item.get("diagram_height",86)}">'
    body=para(item['body']).replace('*ex vivo*','<i lang="la">ex vivo</i>')
    return (f'<section class="method" id="{anchor}">{diagram}'
            f'{heading(item["heading"])}{body}</section>')
methods=areas['approach']
approach='<div id="approach">'+''.join(map(method,methods['methods']))+'</div>'
years=list(dict.fromkeys(x['year'] for x in pubs))
papers='<div class="years">'+''.join(link('#year-'+str(y),str(y)) for y in years)+'</div>'+note
papers+=''.join(block(str(y),''.join(map(paper,g)),'year-'+str(y)) for y,g in itertools.groupby(pubs,lambda x:x['year']))
cv=block('Appointments',rows(s['appointments']))+block('Education',rows(s['education']))
cv+=block('Funding and awards',''.join('<article>'+e(a)+'</article>' for a in read('awards')))
for item in s['cv_sections']:
    body=rows([item['date']+': '+item['body']]) if item.get('date') else paragraphs(item['body'])
    cv+=block(item['title'],body,item.get('anchor',''))
department, institution, street, city=s['address'].split(', ',3)
maps='https://www.google.com/maps/search/?api=1&query='+quote_plus(street+', '+city)
map_image=f'<img src="campus.svg" width="600" height="400" alt="{e(s["map_alt"])}">'
contact=f"""<div class="contact">
  <div class="contact-info">
    {email}
    <address><strong>{e(department)}</strong><br>{e(institution)}<br>{e(street)}<br>{e(city)}</address>
    <div class="map-links">{link(maps,'Google Maps')}{link(s['campus_map'],'CUIMC campus map')}</div>
  </div>
  <div class="locator">{link(maps,map_image,new_tab=True,markup=True)}</div>
</div>"""
pages={'Home':home,'Research':research,'Projects':projects,'Approach':approach,'Publications':papers,'CV':cv,'News':news_rows(news),'Contact':contact}
for name in ['people','join']:
    if not s['lab']:
        Path(name+'.html').unlink(missing_ok=True)
if s['lab']:
    pages['People']=heading('Principal investigator')+bio+''.join(map(para,read('people')))
    pages['Join']=para(s['join'])
def filename(k):
    return ('index' if k=='Home' else k.lower())+'.html'
research_tabs=('Research','Projects','Approach','Publications')
navigation=[p for p in pages if p!='CV' and p not in research_tabs[1:]]
def nav_link(page,active):
    current=' aria-current="page"' if page==active else ''
    return f'<a href="{filename(page)}"{current}>{e(page)}</a>'
def page_navigation(active):
    in_research=active in research_tabs
    items=''
    tabs=''.join(nav_link(k,active) for k in research_tabs)
    for k in navigation:
        if k!='Research':
            items+=nav_link(k,active)
        else:
            selected=' class="in-research"' if in_research else ''
            items+=f"""<div class="research-menu"><a{selected} href="research.html">Research</a>
<details><summary aria-label="Research menu"><span aria-hidden="true"></span></summary>
<div class="research-options">{tabs}</div></details></div>"""
    bar=''
    if in_research:
        bar=f'<div class="research-bar"><nav class="wrap" aria-label="Research sections">{tabs}</nav></div>'
    return items,bar
copyright_year=datetime.now().year
footer=f"""<footer><div class="wrap footer-inner">
<small><b>© {copyright_year} {e(home_name)}</b></small>
</div></footer>"""
for name,body in pages.items():
    nav,bar=page_navigation(name)
    title=e(s['title'])
    display_name=e(home_name if name=='Home' and not s['lab'] else s['name'])
    description=e(s['descriptions'].get(name,s['descriptions']['Home']))
    if name!='Home':
        head=f'<h1>{e(name)}</h1>'
        if name=='CV':
            head=f'<div class="page-title"><h1>Curriculum vitae</h1><div class="links">{open_cv}{download}</div></div>'
        body=f'<div class="wrap inside {name.lower()}-page">{head}{body}</div>'
    extra_css='<link rel="stylesheet" href="research.css?v=6">' if name in ('Research','Projects','Approach') else ''
    behavior='<script src="navigation.js?v=2" defer></script>'
    if name in ('Home','News'):
        behavior+='<script src="news.js?v=2" defer></script>'
    if name=='Research':
        behavior+='<script src="research-links.js"></script>'
    Path(filename(name)).write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{display_name}, {credentials} | {name} · {title}</title><meta name="description" content="{description}">
<link rel="stylesheet" href="style.css?v=28">{extra_css}{behavior}</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="wrap"><a class="brand" href="index.html" aria-label="{title} home"><span aria-hidden="true">SC</span>{title}</a><nav aria-label="Main">{nav}</nav></header>{bar}
<main id="main">{body}</main>
{footer}</body></html>""")
