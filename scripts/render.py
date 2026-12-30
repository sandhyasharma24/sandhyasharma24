#!/usr/bin/env python3
"""Generate static, GitHub-compatible SVG profile cards from public data.
Run with --refresh on GitHub Actions to refresh the public snapshot.
No dependencies other than the Python standard library.
"""
import argparse, calendar, datetime as dt, html, json, os, re, urllib.request
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'scripts/snapshot.json'
ASSETS=ROOT/'assets'
USER='sandhyasharma24'
BG='#071426'; PANEL='#0c1c32'; BORDER='#233a56'; ORANGE='#ff923c'; LIGHT='#f2f6fc'; MUTED='#9fb2cc'; BLUE='#6fabe2'; DIM='#47617c'
FONT='ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace'
SANS='Arial, Helvetica, sans-serif'
PROJECTS=[
 ('ModernizeX','ModernizeX','AI-assisted Java API modernization.','Analyze legacy REST behavior and risks.'),
 ('Event-Driven-Notification-Service','Notification service','Event registration and notification workflows.','Spring Boot · MySQL · scheduled processing'),
 ('API-Contract-Monitoring-Platform','API contract monitor','Detect drift between API expectations and responses.','Spring Boot · REST · OpenAPI'),
 ('real_estate_lead_management_system','Lead management','AI-assisted lead scoring and management APIs.','Python · FastAPI · ML'),
 ('studymate.ai','StudyMate AI','AI-powered study companion.','AI application · TypeScript'),
 ('Image_generation_system','Image generation','Stable Diffusion and LoRA image-generation API.','Python · FastAPI · generative AI')
]
ROUTES=[
 ('Java',ORANGE,[('ModernizeX','ModernizeX'),('Event-Driven-Notification-Service','Notification'),('API-Contract-Monitoring-Platform','API contracts'),('Ticket-Booking-API','Ticket booking'),('neetcode-submissions','NeetCode')]),
 ('Python',BLUE,[('real_estate_lead_management_system','Lead scoring'),('Image_generation_system','Image gen'),('hand_digit_classifier','Digit classifier'),('smart-legal-doc-manager','Legal docs')]),
 ('JS / TS','#ffb87e',[('studymate.ai','StudyMate'),('customer_engagement_dashboard','Engagement'),('electoral-analysis','Electoral analysis'),('OpsPilot','OpsPilot')]),
 ('Notebooks','#8297c3',[('Bearing-Fault-Detector','Bearing fault'),('Smart_Attendance_System','Attendance'),('Bearing_fault_detection_using_RL','RL detection')])
]
def esc(x): return html.escape(str(x),quote=True)
def text(x,y,s,size=14,color=LIGHT,weight=400,anchor='start',font=FONT,extra=''):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'
def rect(x,y,w,h,fill=PANEL,stroke='none',r=12,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" {extra}/>'
def line(x1,y1,x2,y2,color=BORDER,width=1,extra=''):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" {extra}/>'
def circle(x,y,r,fill,stroke='none',sw=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def frame(w,h,title,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{esc(title)}</title><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="{PANEL}"/><stop offset="1" stop-color="{BG}"/></linearGradient><pattern id="mesh" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{BORDER}" stroke-opacity=".20"/></pattern></defs>{rect(1,1,w-2,h-2,'url(#bg)',BORDER,16)}{body}</svg>\n'
def save(name,w,h,title,body):
    (ASSETS/name).write_text(frame(w,h,title,body),encoding='utf-8')
def section(kicker,title,description=None):
    return text(26,30,kicker,11,ORANGE,700)+text(26,62,title,25,LIGHT,700,font=SANS)+(text(26,85,description,12,MUTED) if description else '')
def trunc(s,limit): return s if len(s)<=limit else s[:limit-1]+'…'
def get_stats(d):
    active={dt.date.fromisoformat(day):count for day,level,count in d['days'] if level>0}
    longest=run=0; previous=None
    for day in sorted(active):
        run=run+1 if previous and day-previous==dt.timedelta(days=1) else 1
        longest=max(longest,run); previous=day
    current=0
    end=dt.date.fromisoformat(d['to'])
    # A streak can include yesterday if today has not registered activity yet.
    now=end if end in active else end-dt.timedelta(days=1)
    while now in active:
        current+=1; now-=dt.timedelta(days=1)
    return dict(total=sum(active.values()),active=len(active),longest=longest,current=current,stars=sum(p.get('stars',0) or 0 for p in d['repos']),repos=len(d['repos']))
def render(d):
    ASSETS.mkdir(exist_ok=True)
    st=get_stats(d); lookup={p['name']:p for p in d['repos']}
    # PROFILE // ASCII avatar from the supplied profile portrait.
    b=rect(16,14,868,34,'#10253c',BORDER,8)
    for i,c in enumerate([ORANGE,'#ffbb78','#6fabe2']): b+=circle(33+i*16,31,4,c)
    b+=text(450,35,'sandhyasharma24  /  profile.sh',11,MUTED,400,'middle')
    b+=circle(834,31,4,ORANGE)+text(846,35,'ONLINE',9,ORANGE,700)
    b+=rect(20,61,302,310,BG,BORDER,10)+rect(334,61,546,310,BG,BORDER,10)
    b+=text(34,85,'ASCII / PORTRAIT',11,ORANGE,700)+text(350,85,'IDENTITY / SYSTEM INFO',11,ORANGE,700)
    rows=(ROOT/'scripts/portrait.txt').read_text().splitlines()
    for i,row in enumerate(rows):
        b+=text(29,100+i*8.1,row,8.15,'#ffac6c',700,font=FONT,extra='xml:space="preserve"')
    b+=line(34,352,306,352)+text(35,363,'@sandhyasharma24',9,MUTED)
    b+=text(350,124,'Sandhya Sharma',35,LIGHT,700,font=SANS)
    b+=text(350,150,'Java & Spring Boot Backend Engineer',17,ORANGE,700)
    b+=text(350,173,'AI/ML  /  B.Tech CSE ’26',13,MUTED)
    b+=line(350,190,862,190)
    for i,(k,v) in enumerate([('STATUS','Open to SDE & backend roles'),('FOCUS','REST APIs · service design · data'),('BUILDING','Backend systems + AI applications'),('STACK','Java · Spring Boot · Python · SQL')]):
        yy=211+i*29
        b+=text(350,yy,k,11,DIM,700)+text(462,yy,v,13,LIGHT)
    b+=rect(350,327,510,27,'#192a3c','none',5)
    b+=text(365,345,'BUILDING  /  LEARNING  /  SHIPPING',11,ORANGE,700)
    b+=rect(20,385,860,47,'#11243a',BORDER,8)
    for i,(label,val) in enumerate([('PUBLIC REPOS',st['repos']),('STARS RECEIVED',st['stars']),('FOLLOWERS',d['followers']),('CONTRIBUTIONS',st['total'])]):
        x=42+i*215
        b+=text(x,407,str(val),18,ORANGE,700)+text(x+50,406,label,10,MUTED,700)
        if i<3:b+=line(x+190,394,x+190,422)
    save('profile.svg',900,446,'Sandhya Sharma — backend engineer profile scan',b)
    # PROJECT NETWORK — four routes converge on one hub, with readable labels.
    b=section('PROJECT NETWORK','One developer. Four engineering routes.','Selected public projects grouped by primary language.')
    b+=rect(14,106,872,250,'url(#mesh)','none',8)
    hub=(111,230)
    for i,(name,col,stops) in enumerate(ROUTES):
        y=135+65*i
        path=f'M{hub[0]} {hub[1]} H140 L196 {y} H864'
        b+=f'<path d="{path}" stroke="{col}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        # label route above start of line
        b+=rect(205,y-25,109,21,BG,col,6)+text(259,y-10,name.upper(),10,col,700,'middle')
        n=len(stops)
        for j,(repo,label) in enumerate(stops):
            x=345+j*(498/(n-1)) if n>1 else 590
            b+=circle(round(x,2),y,7,BG,col,3)
            b+=text(round(x,2),y+22,label,12,LIGHT,600,'middle',SANS)
    b+=circle(*hub,48,BG,BORDER,2)+circle(*hub,39,PANEL,ORANGE,3)
    b+=text(111,239,'SS',28,ORANGE,700,'middle',SANS)
    b+=text(111,291,'SANDHYA',10,MUTED,700,'middle')
    b+=line(26,375,874,375)+text(26,394,'Backend engineering',11,ORANGE,700)+text(205,394,'•',11,MUTED)+text(225,394,'Applied AI and data',11,BLUE,700)+text(874,394,'Selected repos →',11,MUTED,400,'end')
    save('network.svg',900,410,'Project metro network by language',b)
    # Clickable README image cards (each image links to the corresponding repo).
    for i,(repo,title,desc,stack) in enumerate(PROJECTS):
        meta=lookup.get(repo,{})
        lang=meta.get('language') or 'Project'
        accent=ORANGE if lang=='Java' else BLUE if lang=='Python' else '#ffb87e'
        b=rect(1,1,438,5,accent,'none',2)
        b+=text(20,29,lang.upper(),10,accent,700)+text(420,30,'↗',17,accent,700,'end')
        b+=text(20,60,title,22,LIGHT,700,font=SANS)
        b+=text(20,85,desc,13,MUTED,font=SANS)+text(20,106,stack,11,MUTED)
        b+=line(20,117,420,117)
        b+=text(20,137,f'★ {meta.get("stars",0)} stars',11,accent,700)+text(420,137,'VIEW REPOSITORY',10,MUTED,700,'end')
        save(f'project-{i+1}.svg',440,151,title,b)
    # COMMIT TRAIL — actual commit hashes and messages on selected public repos.
    b=section('GIT LOG','Recent commit trail','Recent commits authored by Sandhya in selected repositories.')
    entries=d.get('commits',[])[:6]
    for i,c in enumerate(entries):
        y=111+i*43
        if i<len(entries)-1:b+=line(38,y+4,38,y+46,ORANGE,2)
        b+=circle(38,y+4,5,BG,ORANGE,2)+text(59,y+6,c['date'],12,MUTED)+text(162,y+6,c['sha'],12,ORANGE,700)+text(241,y+6,trunc(c['repo'],34),13,LIGHT,700)
        b+=text(162,y+24,trunc(c['message'],87),12,MUTED)
        b+=line(58,y+32,872,y+32)
    if not entries:b+=text(40,125,'No recent authored commits returned.',13,MUTED)
    save('commits.svg',900,122+max(1,len(entries))*43,'Recent authored commit trail',b)
    # ACTIVITY STATS — original snapshot and live data from public calendar.
    b=section('ACTIVITY SUMMARY','Contribution statistics',None)
    metrics=[('Contributions',st['total']),('Active days',st['active']),('Longest streak',str(st['longest'])+'d'),('Current streak',str(st['current'])+'d')]
    for i,(k,v) in enumerate(metrics):
        xx=24+i*216
        b+=rect(xx,80,204,87,BG,BORDER,9)+text(xx+14,114,v,31,ORANGE,700,font=SANS)+text(xx+14,143,k,12,MUTED)
    b+=text(26,188,'Public GitHub contribution calendar · trailing year',11,MUTED)
    b+=text(874,188,'As of '+d['to'],11,DIM,400,'end')
    save('stats.svg',900,205,'GitHub contribution statistics',b)
    # Contribution grid, using verified day-level colors rather than fabricated data.
    b=section('CONTRIBUTION GRID','A year of building','GitHub contribution activity · trailing year')
    start=dt.date.fromisoformat(d['from']); end=dt.date.fromisoformat(d['to'])
    dates={dt.date.fromisoformat(dd):level for dd,level,count in d['days']}
    sunday=start-dt.timedelta(days=(start.weekday()+1)%7)
    totalweeks=(end-sunday).days//7+1
    ox=59; oy=121; step=15.2; size=12.4
    palette=['#14263c','#78391e','#ac5529','#e47b32','#ffc078']
    for row,name in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:b+=text(44,oy+row*step+10,name,10,MUTED,400,'end')
    for day in range((end-start).days+1):
        date=start+dt.timedelta(days=day); delta=(date-sunday).days
        week,weekday=divmod(delta,7); x=ox+week*step; y=oy+weekday*step
        b+=rect(round(x,2),round(y,2),size,size,palette[dates.get(date,0)],'none',2)
        if date.day<=7 and weekday==0:b+=text(round(x,2),110,calendar.month_abbr[date.month],10,MUTED)
    b+=text(26,253,f'{st["total"]} contributions across {st["active"]} active days',13,LIGHT,700)
    b+=text(704,253,'Less',10,MUTED)
    for i,col in enumerate(palette):b+=rect(743+i*17,242,12,12,col,'none',2)
    b+=text(837,253,'More',10,MUTED)
    save('grid.svg',900,274,'Public GitHub contribution heatmap for the trailing year',b)

class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.cells={}; self.tip=None; self.tips={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'data-date' in a and 'data-level' in a and a.get('id'):
            self.cells[a['id']]=(a['data-date'],int(a['data-level']))
        if tag=='tool-tip' and a.get('for'):
            self.tip=a['for']; self.tips[self.tip]=''
    def handle_data(self,data):
        if self.tip:self.tips[self.tip]+=data
    def handle_endtag(self,tag):
        if tag=='tool-tip':self.tip=None
def request(url,api=True):
    headers={'User-Agent':'Sandhya-Profile-Refresh/1.0'}
    if api:
        headers['Accept']='application/vnd.github+json'
        token=os.getenv('GITHUB_TOKEN')
        if token:headers['Authorization']='Bearer '+token
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30) as response:
        raw=response.read().decode()
    return json.loads(raw) if api else raw
def refresh(previous):
    # Read public contribution calendar without authentication to avoid publishing private activity.
    raw=request('https://github.com/users/'+USER+'/contributions',api=False)
    parser=CalendarParser();parser.feed(raw)
    if len(parser.cells)<300:raise ValueError('Public calendar incomplete; retaining previous snapshot')
    dates=sorted(v[0] for v in parser.cells.values())
    days=[]
    for key,(date,level) in parser.cells.items():
        if level:
            found=re.search(r'([\d,]+) contributions?',parser.tips.get(key,''))
            if not found:raise ValueError('Contribution tooltip missing; retaining previous snapshot')
            days.append([date,level,int(found.group(1).replace(',',''))])
    days.sort()
    user=request('https://api.github.com/users/'+USER)
    repos=[]
    for page in range(1,21):
        batch=request(f'https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}')
        repos.extend({'name':p['name'],'language':p['language'],'stars':p['stargazers_count'],'forks':p['forks_count'],'fork':p['fork']} for p in batch if not p['private'])
        if len(batch)<100:break
    repos.sort(key=lambda p:p['name'])
    commits=[]
    recent_names=['neetcode-submissions','ModernizeX','Event-Driven-Notification-Service','API-Contract-Monitoring-Platform','studymate.ai','OpsPilot','depzero','productpulse','hygieneMojo','real_estate_lead_management_system']
    for name in recent_names:
        if name not in {p['name'] for p in repos}:continue
        try:
            items=request(f'https://api.github.com/repos/{USER}/{name}/commits?author={USER}&per_page=5')
        except Exception as exc:
            print(f'Skipping {name}: {exc}');continue
        for c in items:
            if (c.get('author') or {}).get('login')!=USER:continue
            message=c['commit']['message'].splitlines()[0]
            if 'hard-coded credentials' in message.lower():continue
            commits.append(dict(repo=name,sha=c['sha'][:7],message=message,date=c['commit']['author']['date'][:10],url=c['html_url']))
    commits.sort(key=lambda x:x['date'],reverse=True)
    return dict(repos=repos,followers=user['followers'],**{'from':dates[0],'to':dates[-1]},days=days,commits=commits[:8] or previous['commits'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--refresh',action='store_true');args=p.parse_args()
    d=json.loads(DATA.read_text())
    if args.refresh:
        d=refresh(d)
        DATA.write_text(json.dumps(d,indent=2)+'\n')
    render(d)
