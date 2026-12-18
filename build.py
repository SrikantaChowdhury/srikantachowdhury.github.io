"""Build the static site with Python 3. Data uses the JSON subset of YAML."""
import json, itertools
from pathlib import Path
from html import escape as e
def read(name):
    return json.loads(Path(name+'.yml').read_text())
s=read('site')
pubs=sorted(read('publications'),key=lambda x:-x['year'])
def link(url,label):
    return f'<a href="{e(url)}">{e(label)}</a>' if url else '[['+label+']]'
def heading(t):
    return '<h2>'+e(t)+'</h2>'
def para(t):
    return '<p>'+e(t)+'</p>'
def paper(x):
    cite=e(x['citation']).replace('Chowdhury S,','<b>Chowdhury S</b>,').replace('Chowdhury S*','<b>Chowdhury S</b>*').replace('Chowdhury S.','<b>Chowdhury S</b>.')
    if not x['doi']: return '<article>'+cite+'</article>'
    return '<article>'+cite+'<br>'+link('https://doi.org/'+x['doi'],'doi:'+x['doi'])+'</article>'
def rows(items):
    out=''
    for item in items:
        date,body=item.split(': ',1)
        out+='<article class="row"><b>'+e(date)+'</b><span>'+e(body).replace('*Cell*','<i>Cell</i>')+'</span></article>'
    return out
email=link('mailto:'+s['email'] if s['email'] else '',s['email'] or 'Work email')
profiles=' '.join([email,link(s['scholar'],'Google Scholar'),link(s['orcid'],'ORCID'),link(s['pubmed'],'PubMed URL' if not s['pubmed'] else 'PubMed')])
bio=s['bio'].split(' He received',1)
note='<small>* Equal contribution.</small>'
home='<div class="role">'+e(s['role'])+'</div><div class="intro">'+e(bio[0])+'</div><div class="links">'+profiles+'</div>'
if not s['lab']:
    home+=heading('Biography')+para('He received'+bio[1])
home+=heading('Selected publications')+''.join(paper(x) for x in pubs if x['selected'])+note+'<p>'+link('publications.html','All publications →')+'</p>'
research=para(s['overview'])+''.join(heading(x['title'])+para(x['body']) for x in s['themes'])
papers=note+''.join(heading(str(y))+''.join(map(paper,g)) for y,g in itertools.groupby(pubs,lambda x:x['year']))
cv=link('Chowdhury-CV.pdf','Download public CV (PDF)')+heading('Appointments')+rows(s['career'][:5])+heading('Education')+rows(s['career'][5:])+heading('Funding and awards')+''.join('<article>'+e(a)+'</article>' for a in read('awards'))+heading('Mentoring and teaching')+''.join(map(para,s['mentoring']))
pages={'Home':home,'Research':research,'Publications':papers,'CV':cv,'News':rows(read('news')),'Contact':email+'<address>'+e(s['address']).replace(', ','<br>',3)+'</address>'}
for name in ['people','join']:
    if not s['lab']:
        Path(name+'.html').unlink(missing_ok=True)
if s['lab']:
    pages['People']=heading('Principal investigator')+para(s['bio'])+''.join(map(para,read('people')))
    pages['Join']=para(s['join'])
def filename(k):
    return ('index' if k=='Home' else k.lower())+'.html'
for name,body in pages.items():
    nav=''.join(f'<a href="{filename(k)}" '+('aria-current="page"' if k==name else '')+'>'+k+'</a>' for k in pages)
    title=e(s['title'])
    h=(title if s['lab'] else e(s['name'])+', PhD') if name=='Home' else name
    Path(filename(name)).write_text(f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | {title}</title><link rel="stylesheet" href="style.css">
<header><a class="brand" href="index.html">{title}</a><nav>{nav}</nav></header>
<main><h1>{h}</h1>{body}</main>
<footer>Department of Medicine · Columbia University Irving Medical Center</footer></html>""")
