"""Produce the one-page research note and the optional 4+1 report offline."""
import csv, datetime as dt, hashlib, io, json, math, statistics, zipfile
from pathlib import Path
import fitz

R=Path('result')
read=lambda name: (R/name).read_bytes()
def tab(b):
    return list(csv.DictReader(io.StringIO(b.decode()),delimiter='\t'))
def si(n):return '{:,}'.format(int(n))
def scaled(n,p=1):
    n=float(n)
    if n>=1e6:return f'{n/1e6:.{p}f}M'
    if n>=1e3:return f'{n/1e3:.{p}f}k'
    return str(int(n))
def sha(b):return hashlib.sha256(b).hexdigest()

summary=tab(read('summary.tsv'))
matches={r['arm']:r for r in tab(read('matched.tsv'))}
stats=json.loads(read('totals.json'))
audit=json.loads(read('audit.json'))
assert stats['prefix_passes']==audit['grades_and_stops']['passes']
assert stats['comparisons']==len(summary)==20
assert all(r['total_tokens'] for r in summary)
n=stats['prefix_passes']
nall=stats['all_passes']
graded=stats['counted_steps']
groups=[[r for r in summary if r['day']==str(i)] for i in (0,1)]
assert [len(g) for g in groups]==[9,11]
total=sum(int(r['total_tokens']) for r in summary)
for r in summary:
    assert 0<=int(r['score'])<=525 and float(r['median_s'])>0
    assert float(r['total_tokens'])<=150e6
    assert int(r['token_steps'])==int(r['graded'])

# Numbers on the page have an independent, machine-readable counterpart.
pdf=fitz.open()
page=pdf.new_page(width=612,height=792)
def rgb(s):return tuple(bytes.fromhex(s)[i]/255 for i in range(3))
ink=rgb('172937');dim=rgb('485E6D');light=rgb('B7C5CC');track=rgb('E5EBEE')
navy=rgb('195A80'); green=rgb('087962'); ochre=rgb('A4571B')
teal=rgb('126F70')
label='helv'; bold='hebo'; roman='tiro'; title='tibo'
def width(s,f,pt):
    return fitz.get_text_length(s,fontname=f,fontsize=pt)
def draw(x,y,s,size=9,face=label,color=ink,align='left',maxw=None):
    w=width(s,face,size)
    if maxw and w>maxw+0.01:raise ValueError((s,round(w,1),maxw))
    if align=='right':x-=w
    if align=='center':x-=w/2
    if x<23 or x+w>589:raise ValueError(('overflow',s,x,w))
    page.insert_text((x,y),s,fontname=face,fontsize=size,color=color)
def line(x,y,x1,y1,color=track,w=.55):
    page.draw_line((x,y),(x1,y1),color=color,width=w)
def box(x,y,w,h,c):
    if w>0:page.draw_rect((x,y,x+w,y+h),fill=c,color=None,width=0)
def flow(x,y,s,w,sz=9.4,spacing=11.45,face=roman,color=ink):
    words=s.split()
    row=''
    for word in words:
        cand=(row+' '+word).strip()
        if width(cand,face,sz)>w:
            draw(x,y,row,sz,face,color,maxw=w)
            y+=spacing
            row=word
        else:row=cand
    if row:draw(x,y,row,sz,face,color,maxw=w)
    return y
def family(r):return green if r['arm'].startswith('gem_') else ochre if r['arm'].startswith('cl_') else navy
def graph(rows,y,name,caption):
    draw(31,y,name,12.4,title,maxw=249)
    draw(581,y-1,caption,7.65,bold,dim,'right',280)
    y+=15
    for x,t,p in [(31,'AGENT AND SETTING','left'),(176,'STEPS PASSED','left'),(317,'MEDIAN','right'),(354,'TOKEN TOTAL','left'),(518,'PER GRADE','right'),(581,'END','right')]:
        draw(x,y,t,6.5,bold,dim,p)
    y+=5
    line(31,y,581,y,light,.65)
    y+=11
    for i,r in enumerate(rows):
        c=family(r)
        score=int(r['score']);tt=int(r['total_tokens'])
        val=float(r['tokens_per_grade'])
        lab=r['label'].replace('extra high','xhigh')
        lab=lab.replace('Opus + Fable advisor','Opus 5.5 + Fable advisor').replace('Fable + Sonnet helper','Fable 5.2 + Sonnet')
        if r['arm'].startswith('gem_'):lab='Gemini '+lab
        draw(31,y,lab,8.05,label,ink,maxw=139)
        box(176,y-5.45,82,3.85,track);box(176,y-5.45,82*score/525,3.85,c)
        draw(278,y,str(score),8.4,bold,c,'right')
        draw(317,y,si(round(float(r['median_s'])))+' s',8.05,label,ink,'right')
        box(354,y-5.45,72,3.85,track); box(354,y-5.45,72*tt/150e6,3.85,c)
        draw(463,y,scaled(tt,2 if tt<10e6 else 1),8.05,label,ink,'right')
        draw(518,y,scaled(val,2 if val>=1e6 else 0),8.05,label,ink,'right')
        event={'provider limit':'Rate limit','owner stop':'Stopped','grade zero':'Rejected','timeout':'Timeout'}[r['event']]
        draw(581,y,event,7.8,label,dim,'right')
        y+=12.25
    return y

heading="Long-Horizon Benchmarking with Gemini, Codex and Claude"
draw(31,28,'LONGITUDINAL TESTS     /     EXACT COMPUTATION',7.1,bold,teal)
draw(581,28,'14 DECEMBER 2026     /     AWS',7.1,bold,dim,'right')
line(31,35,581,35,ink,1.05)
draw(31,58,heading,18.7,title,ink,maxw=550)
draw(31,74,'Yitzchak Shmalo',10.3,bold)
draw(581,74,'Axia, BRAG Research Partnership',8.3,label,dim,'right')
draw(31,86,'Einstein Institute of Mathematics and the Rachel and Selim Benin School of Computer Science and Engineering,',8.1,label,dim)
draw(31,96,'The Hebrew University of Jerusalem, Jerusalem, Israel',8.1,label,dim)
line(31,105,581,105,light)
for x,a,b in [(31,si(n),'consecutive passes'),(177,f'{n/len(summary):.2f}','mean score per run'),(316,scaled(total,1),'recorded tokens'),(455,'407 / 525','longest streak')]:
    draw(x,123,a,14.8,title,ink)
    draw(x,134,b,7.8,label,dim)
line(31,142,581,142,light)
end=graph(groups[0],159,'1    Timed steps','24 to 480 seconds per step   /   9 runs')
end=graph(groups[1],end+11,'2    Extended steps','One day per step   /   11 runs')
line(31,end-3,581,end-3,light)
end=flow(31,end+7,"Bars start at zero and end at 525 steps or 150 million tokens. Median times include verification. Token averages use graded steps through the first miss. Full totals and per-step records are attached inside the PDF.",550,7.75,9.3,label,dim)
end+=19
draw(31,end,'What the scores mean',11.9,title)
end=flow(31,end+12,
    f"Each run used the same 525 exact computations in 21 modules of 25. A step needs the preceding answer within its module. The score counts consecutive passes from step 1. Across 20 settings on this single hunt, the agents passed {si(n)} of {si(graded)} graded steps through the first miss. Carbon passed {nall-n} more after its first miss. These later passes do not extend its streak.",550,9.05,10.55)
end=flow(31,end+13,
    "Eight timed runs ended at a deadline. GPT-6.2 high and Gemini Carbon first failed a grade at steps 28 and 12. Four extended Claude runs hit a service limit. The operator stopped the other live runs at 21:33:41 UTC. Their streaks are lower bounds. A GPT-6.3 helper run passed step 364 after that cutoff. The table keeps its 363 earlier passes.",550,9.05,10.55)
end=flow(31,end+13,
    f"On the first 333 steps, GPT-6.2 solo used {scaled(matches['cx62nu_nl']['tokens'],2)} tokens in {float(matches['cx62nu_nl']['seconds'])/3600:.2f} hours. GPT-6.3 solo used {scaled(matches['cx63nu_nl']['tokens'],2)} in {float(matches['cx63nu_nl']['seconds'])/3600:.2f} hours. With helpers, GPT-6.3 used {scaled(matches['cx63u_nl']['tokens'],2)} against {scaled(matches['cx62u_nl']['tokens'],2)} for GPT-6.2, or {1-int(matches['cx63u_nl']['tokens'])/int(matches['cx62u_nl']['tokens']):.0%} fewer. Start times and load varied. One run per setting cannot establish a ranking or a memory effect.",550,9.05,10.55)
end+=17
draw(31,end,'Method and data',11.8,title)
end=flow(31,end+12,
   "The same AWS host ran Codex and Claude Code under Harbor and Gemini under a separate driver. The network policy allowed only model hosts. Four timed trials interrupted by a shortage of Docker networks are in the data only. The totals count cached input once and include reported reasoning in output. Totals include recorded helper use and retries. Three timed Claude misses use session counts. Provider bills were unavailable.",550,8.75,10.1)
print('end method line',end)
if end>704:raise ValueError(('content too long',end))
line(31,711,581,711,light)
end=flow(31,724,
   "Funding. ERC 101041711, the Simons Foundation Collaboration on the Mathematical and Scientific Foundations of Deep Learning, Heights Labs, Convex Nexus Capital, ISF 2258/19 and 4101/25, and Axia through BRAG. Google Cloud education credits supported the wider project. I hold equity in Heights Labs and Convex Nexus Capital. AI tools helped run the study, check the data and draft the text.",550,7.85,9.4,label,dim)
print('chart and foot lines',end)
if end>758:raise ValueError(('footer',end))
draw(31,771,'Harbor  /  Codex CLI  /  Claude Code  /  Gemini',7.25,bold,dim)
draw(581,771,'Data cutoff 21:33:41 UTC    ·    14 December 2026',7.25,label,dim,'right')

# Each embedded file is readable independently, with no executable content.
def attach(doc,filename,data,descr):
    doc.embfile_add(filename,data,filename=filename,ufilename=filename,desc=descr)
def save(doc,path):
    doc.set_metadata({'title':heading if len(doc)==1 else 'Math Brain and long-horizon benchmarking',
                      'author':'Yitzchak Shmalo','subject':'Graded chains and recorded token use on a single 525-step hunt'})
    for attachment,data,description in attachments:attach(doc,attachment,data,description)
    doc.save(path,deflate=True,garbage=4)
    doc.close()
    with fitz.open(path) as check:
        assert sorted(check.embfile_names())==sorted(n for n,d,t in attachments)
        for name,data,desc in attachments:assert check.embfile_get(name)==data
        assert len(check)==(1 if path.startswith('Long_') else 5)
        text=check[-1].get_text()
        assert all(s in text for s in ['Yitzchak Shmalo','407',si(stats['prefix_passes']),'363','369','333','Rate limit','Carbon','Sonnet','45%']),text[-1100:]
        for block in check[-1].get_text('blocks'):
            if min(block[0],block[1])<18 or block[2]>594 or block[3]>781:
                raise ValueError('text outside bounds '+repr(block[:4]))
        if len(check)==1:
            check[0].get_pixmap(matrix=fitz.Matrix(2.0,2.0),alpha=False).save('page.png')
        else:
            for i in range(4):
                assert check[i].get_text()==original_text[i]
                assert check[i].get_pixmap(alpha=False).samples==original_pix[i]
            check[4].get_pixmap(matrix=fitz.Matrix(1.4,1.4),alpha=False).save('paired.png')
            for i in range(4):
                check[i].get_pixmap(matrix=fitz.Matrix(1.3,1.3),alpha=False).save('report-'+str(i+1)+'.png')
        print(path,len(check),'pages',len(check.embfile_names()),'embedded files checked')

def numeric_records():
    blob=io.BytesIO()
    def add(name,content):
        i=zipfile.ZipInfo(name,(2026,12,14,22,13,40))
        i.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(i,content)
    with zipfile.ZipFile(blob,'w') as z:
        for k in ('summary.tsv','interruptions.tsv','matched.tsv','steps.tsv','totals.json','audit.json'):
            add('results/'+k,read(k))
        for name in ('observations','supplement','attempts'):
            with zipfile.ZipFile(name+'.zip') as source:
                for item in sorted(source.namelist()):
                    assert '..' not in item and not item.startswith('/') and item.endswith(('.tsv','.json'))
                    data=source.read(item)
                    if any(w in data.lower() for w in [b'password=',b'prompt_text',b'authorization:',b'-----begin',b'ghp_',b'access_token',b'@gmail.',b'/users/',b'http://',b'https://',b'api_key',b'prompt":',b'conversation_id']):
                        raise ValueError('needs review '+item)
                    add('sources/'+name+'/'+item,data)
        add('README.txt',Path('notes.txt').read_bytes())
    return blob.getvalue()
proof=numeric_records()
Path('Hunt_data.zip').write_bytes(proof)
attachments=[('Hunt_data.zip',proof,'All metric archives, event receipts and calculations'),
 ('Run_summary.tsv',read('summary.tsv'),'The chart data, one row per setting'),
 ('Steps.tsv',read('steps.tsv'),'Every graded, interrupted and late step for the comparison runs'),
 ('Guide.txt',Path('notes.txt').read_bytes(),'Scope, inclusion rules, token conventions and limitations')]
front=Path('front.pdf')
assert sha(front.read_bytes()).startswith('9df22771f1601838')
with fitz.open(front) as prior:
    assert len(prior)==5
    original_text=[prior[i].get_text() for i in range(4)]
    original_pix=[prior[i].get_pixmap(alpha=False).samples for i in range(4)]
    pair=fitz.open()
    pair.insert_pdf(prior,from_page=0,to_page=3)
    pair.insert_pdf(pdf)
    assert pair[4].get_text()==page.get_text()
save(pdf,'Long_Horizon_Benchmarking.pdf')
save(pair,'Math_Brain_and_Hunt.pdf')
with fitz.open('Long_Horizon_Benchmarking.pdf') as a,fitz.open('Math_Brain_and_Hunt.pdf') as b:
    assert a[0].get_pixmap().samples==b[-1].get_pixmap().samples
