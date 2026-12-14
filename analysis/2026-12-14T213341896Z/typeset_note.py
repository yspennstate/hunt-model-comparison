"""Static note compositor. It accepts only local tables and plain copy."""
import re,json,sys,hashlib
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
import fitz
root=Path('/System/Library/Fonts/Supplemental')
for k,font in [('Body','Georgia'),('BI','Georgia Italic'),('BB','Georgia Bold'),('BX','Georgia Bold Italic'),('Sans','Arial'),('SB','Arial Bold'),('SI','Arial Italic'),('SX','Arial Bold Italic')]:
 fm.registerFont(TTFont(k,str(root/(font+'.ttf'))))
fm.registerFontFamily('Body',normal='Body',bold='BB',italic='BI',boldItalic='BX')
fm.registerFontFamily('Sans',normal='Sans',bold='SB',italic='SI',boldItalic='SX')
W,H=595.276,841.89
ink='#122942'; black='#182733'; muted='#435B6A'; teal='#00665E'; blue='#22558A'; gold='#934523'; light='#DCE6E8'; shade='#F3F7F8'; gray='#D9E3E8'
sub='#4A6071'
M=42;R=W-M;C=R-M
c=None
def pdfnew(path,title):
 global c
 c=canvas.Canvas(str(path),pagesize=(W,H),pageCompression=1,invariant=True)
 c.setTitle(title);c.setAuthor('Yitzchak Shmalo');c.setSubject('Research note, 14 December 2026')
def rect(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,x2,y2,col=light,lw=.6):
 c.setStrokeColor(HexColor(col));c.setLineWidth(lw);c.line(x,H-y,x2,H-y2)
def text(x,y,v,size=10,font='Sans',col=ink,align='left',maxw=None,url=None):
 v=str(v); w=fm.stringWidth(v,font,size)
 if maxw and w>maxw+.2: raise ValueError(('line too long',v,round(w,1),maxw))
 if align=='right':x-=w
 if align=='center':x-=w/2
 if x<1 or x+w>W-1 or y<0 or y>H-8:raise ValueError(('bounds',v,x,y,w))
 c.setFillColor(HexColor(col));c.setFont(font,size);c.drawString(x,H-y,v)
 if url:c.linkURL(url,(x,H-y-2,x+w,H-y+size),relative=0,thickness=0)
def para(y,s,size=11.1,lead=16,x=M,w=C,font='Body',color=black):
 sty=ParagraphStyle('p',fontName=font,fontSize=size,leading=lead,textColor=HexColor(color),spaceBefore=0,spaceAfter=0,splitLongWords=0,allowWidows=0,allowOrphans=0)
 p=Paragraph(s,style=sty)
 ww,hh=p.wrap(w,9000)
 if y+hh>H-9: raise ValueError(('paragraph overflow',s[:54],y,hh))
 p.drawOn(c,x,H-y-hh)
 return y+hh
def link(t,u):
 if not u.startswith('https://github.com/'):raise ValueError('link')
 return '<a href="'+u+'" color="'+teal+'"><u>'+t+'</u></a>'
def emit(path,report,copy):
 pdfnew(path,copy['title'])
 arm=report['runs']
 T=[a for a in arm if not a['day']]
 L=[a for a in arm if a['day']]
 assert len(copy['groups'])==2
 assert len(T)==9 and len(L)==11
 assert set(v['arm']for v in arm)==set(copy['labels'])
 assert [sum(x['score']for x in group)for group in (T,L)]==[456,1697]
 assert sum(x['graded']for x in arm)==2163
 assert sorted(x['score']for x in L if x['arm'].startswith('cx'))==[333,363,369,407]
 assert sum(x['exceptions']for x in T)==9
 assert sum(x['event']=='ApiRateLimitError'for x in L)==4
 assert report['cutoff']=='2026-12-14T21:33:41.896+00:00'
 assert not any(x['missing']for x in arm)
 for x in arm:x['label']=copy['labels'][x['arm']]
 title=copy['title']
 m=33;r=W-m;w=r-m
 text(m,28,copy['heading'],8.3,'SB',teal)
 text(r,28,copy['date'],8.3,'SB',muted,'right')
 line(m,36,r,36,ink,.8)
 text(W/2,60,title,17.05,'Body',ink,'center',w)
 text(W/2,77,copy['byline'],10.0,'BB',ink,'center')
 for j,value in enumerate(copy['institution']):
  text(W/2,90+11*j,value,8.65,'Sans',muted,'center',w)
 for x,value,col in zip((m,171,374),copy['columns'],(ink,teal,blue)):
  text(x,126,value,10.5,'SB',col)
 text(m,139,'Solo or helper setting',8,'Sans',muted)
 text(171,139,'0',7.6,'Sans',muted);text(284,139,'525',7.6,'Sans',muted,'right')
 text(311,139,'Steps',7.5,'SB',muted,'right');text(353,139,'s/step',7.5,'SB',muted,'right')
 text(374,139,'0',7.6,'Sans',muted);text(457,139,'150M',7.6,'Sans',muted,'right')
 text(508,139,'Total (M)',7.5,'SB',muted,'right');text(r,139,'k/step',7.5,'SB',muted,'right')
 y=145
 for group,name in zip((T,L),copy['groups']):
  total=sum(a['score'] for a in group)
  rect(m,y,w,17,shade)
  text(m+4,y+11.6,name,8.85,'SB',ink)
  text(r-4,y+11.6,f"{len(group)} runs     /     {total:,} passes in total     /     {total/len(group):.1f} per run",8.45,'Sans',muted,'right')
  y+=18
  for j,a in enumerate(sorted(group,key=lambda a:-a['score'])):
   n=a['score']; tok=a['total']/1e6
   assert n<=525 and tok<=150
   yy=y+9.75
   if j:line(m,y,r,y,light,.35)
   text(m+3,yy,a['label'],8.65,'Sans',ink,maxw=133)
   rect(171,y+4.4,113,5.3,'#EDF3F2');rect(171,y+4.4,113*n/525.,5.3,teal)
   rect(374,y+4.4,83,5.3,'#EEF2F6');rect(374,y+4.4,83*tok/150.,5.3,blue)
   text(311,yy,str(n)+('+' if a['day'] and a['event']!='zero' else ''),8.4,'SB',teal,'right')
   text(353,yy,f"{a['sec']:,.0f}",8.4,'Sans',ink,'right')
   text(508,yy,f"{tok:.2f}"+('*' if a['missing'] else ''),8.4,'SB',blue,'right')
   text(r-1,yy,f"{a['average']/1e3:,.0f}",8.4,'Sans',ink,'right')
   y+=13.08
 line(m,y,r,y,ink,.7)
 main=lambda yy,s:para(yy,s,9.26,11.84,m,w)
 note=lambda yy,s:para(yy,s,8.31,10.34,m,w,'Sans',muted)
 y=note(y+5,copy['caption'])
 a,b=report['matched']['62-333'],report['matched']['63-333']
 assert a[5]>0 and b[5]<0
 for j,txt in enumerate(copy['text']):
  y=main(y+(6 if j==0 else 4),txt.format(r62=a[4],r63=b[4],t62=a[5],t63=-b[5]))
 y=note(y+6,'Methods and software     '+'     '.join(link(label,url)for label,url in copy['links'].items()))
 print('Body ends at',y)
 if y>765:raise ValueError(('footer',y))
 y=max(750,y+5)
 line(m,y,r,y,light,.7)
 end=para(y+5,copy['support'],8.1,10.2,m,w,'Sans',muted)
 print('Support ends at',end)
 if end>826:raise ValueError(end)
 c.showPage();c.save()

def main():
 dest=Path(sys.argv[1]);inputs=Path(sys.argv[2]);name=Path(sys.argv[3])
 assert re.fullmatch('study[0-9]{2}',str(dest))
 assert re.fullmatch('endv[0-9]+',str(inputs))
 assert re.fullmatch('copy[0-9]{2}.json',str(name))
 data=(inputs/'summary.json').read_bytes()
 if hashlib.sha256(data).hexdigest()!=sys.argv[4]:raise ValueError('review summary bytes')
 report=json.loads(data)
 copy=json.loads(name.read_bytes())
 dest.mkdir()
 doc=dest/'Long-Horizon-Benchmarking.pdf'
 emit(doc,report,copy)
 f=fitz.open(doc)
 assert len(f)==1 and len(f[0].get_links())==len(copy['links'])
 page=f[0]
 image=page.get_pixmap(matrix=fitz.Matrix(1.65,1.65),alpha=False)
 image.save(str(dest/'study.png'))
 out=page.get_text()
 (dest/'text5.txt').write_text(out,encoding='utf8')
 for phrase in ['407+','363+','369+','333+','2,153','107.65','1,697','3.71','2.07','7.6%','12.3%','BRAG','Axia','AI agents']:
  assert phrase in out,phrase
 print('study',doc.stat().st_size,hashlib.sha256(doc.read_bytes()).hexdigest())
if __name__=='__main__':main()
