"""Build the monochrome manuscript with ReportLab. Run from any directory."""
from pathlib import Path
import math,csv,os,sys
D=Path(__file__).resolve().parent

from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.enums import TA_JUSTIFY,TA_LEFT,TA_CENTER
from reportlab.lib import colors
for k,f in zip(['R','I','B','BI'],['times','timesi','timesbd','timesbi']):
    fm.registerFont(TTFont(k,str(Path(os.getenv('FONT_DIR','C:/Windows/Fonts'))/(f+'.ttf'))))
fm.registerFontFamily('R',normal='R',bold='B',italic='I',boldItalic='BI')
W,H=A4;M=76;L=W-2*M
supplement='--supplement' in sys.argv
filename='SRRP-supplement.pdf' if supplement else 'SRRP-preprint.pdf'
c=Canvas(str(D/filename),pagesize=A4,invariant=0)
c.setTitle(('Supplement to ' if supplement else '')+'Exact replenishment routing on a sparse warehouse benchmark')
c.setAuthor('Przemysław Lepiarz, Futuriti Research')
c.setCreator('Futuriti Research | SRRP preprint builder (ReportLab)')
c.setSubject('Preprint, FR-0004, version 1.0.0. DOI 10.5281/zenodo.25719181. Storage replenishment routing.')
def text(x,y,s,font='R',size=10,align='left',space=0):
    width=fm.stringWidth(s,font,size)+space*max(0,len(s)-1)
    if align=='center':x-=width/2
    if align=='right':x-=width
    if min(x,W-x-width)<30:print('Horizontal margin',page,s[:30],x,width)
    t=c.beginText(x,y);t.setFont(font,size);t.setCharSpace(space);t.textOut(s);t.setCharSpace(0);c.drawText(t)
def line(x,y,x2,y2,weight=.45):
    c.setLineWidth(weight);c.line(x,y,x2,y2)
def rule(y,w=.5):line(M,y,W-M,y,w)
def para(s,size=11.4,leading=14.85,after=7,indent=0,align=TA_JUSTIFY,font='R'):
    global y
    st=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading,alignment=align,allowWidows=1,allowOrphans=1,spaceAfter=0,splitLongWords=0,spaceShrinkage=0)
    s=s.replace('<sub>',f'<sub rise="{size*.17:.2f}" size="{size*.73:.2f}">')
    p=Paragraph(s,st)
    w,h=p.wrap(L-2*indent,800)
    for row in p.blPara.lines:
        if getattr(row,'extraSpace',0)<-1:print('Overflow',page,s[:45])
    p.drawOn(c,M+indent,y-h);y-=h+after
def title():
    global y
    text(W/2,y-2,'SUPPLEMENTARY MATERIAL' if supplement else 'RESEARCH ARTICLE     /     PREPRINT','R',8.5,'center',1.18)
    y-=40
    for s in ['Exact replenishment routing on a','sparse warehouse benchmark']:
        text(W/2,y,s,'B',23,'center');y-=26
    y-=2
    text(W/2,y,'A joint inventory and routing formulation for the Bath instances','I',13.2,'center');y-=30
    text(W/2,y,'Przemysław Lepiarz','R',14,'center');y-=17
    text(W/2,y,'Futuriti Research    ·    research@futuriti.pl','R',10.7,'center');y-=16
    text(W/2,y,'ORCID 0009-0005-2458-2994    ·    28 December 2026','R',9.6,'center');y-=19
    text(W/2,y,'FR-0004    ·    Version 1.0.0    ·    DOI 10.5281/zenodo.25719181','R',9.6,'center')
    c.linkURL('https://doi.org/10.5281/zenodo.25719181',(W/2-110,y-3,W/2+110,y+10),relative=0)
    y-=12
    rule(y,.55);y-=13
def table(rows,widths,align=None,fs=10.4,rh=16.5,emphasis=False):
    global y
    x=M+(L-sum(widths))/2
    align=align or 'l'+'r'*(len(widths)-1)
    line(x,y,x+sum(widths),y,.85)
    for i,r in enumerate(rows):
        if emphasis and i==len(rows)-1:line(x,y,x+sum(widths),y,.35)
        left=x
        for j,s in enumerate(r):
            f='B' if not i or (emphasis and i==len(rows)-1) else 'R'
            wid=widths[j];size=fs if i else fs-.25
            if fm.stringWidth(s,f,size)>wid-6:print('width',page,s,wid)
            a=align[j]
            text(left+({'l':4,'r':wid-4,'c':wid/2}[a]),y-rh/2-size*.33,s,f,size,{'l':'left','r':'right','c':'center'}[a]);left+=wid
        y-=rh
        if not i:line(x,y,x+sum(widths),y,.45)
    line(x,y,x+sum(widths),y,.85);y-=9
def csvrows(f):return list(csv.DictReader(open(D.parent/'results'/(f+'.csv'))))
def draw(name):
    global y
    if name=='panels':
        rows=[['Policy','Figures','Cycle 1','Cycle 2','Cycle 3','Total','Published']]
        for method,ref in [('RR+',1023),('S+',1078),('LG+',993)]:
            data=[r for r in csvrows('appendix_e') if r['method']==method]
            rows.append([method,'E.'+data[0]['figure']+'–'+data[-1]['figure'],*[r['cost'] for r in data],f"{sum(int(r['cost']) for r in data):,}",f"{ref:,}"])
        table(rows,[50,65,56,56,56,60,70],rh=18)
    if name=='alternatives':
        rows=[['Order','Slots','Stage one','Rerouted','Saving','Range','Wins']]
        for r in csvrows('policy_totals')[:4]:
            rule,slots=r['policy'].split('_')
            rows.append([rule.upper(),slots.title(),f"{int(r['stage_one']):,}",f"{int(r['rerouted']):,}",
                         f"{float(r['percent']):.2f}%",r['minimum']+'–'+r['maximum'],r['wins']+'/40'])
        table(rows,[50,65,68,71,58,56,53],rh=19)
    if name=='ties':
        data=csvrows('ties')
        rows=[['Demand','Joint','Returned','Local edits','Favorable','Saving','Wins']]
        for label in ('uniform','20-40','20-60','20-80','all'):
            group=[r for r in data if label in ('all',r['group'])]
            totals=[sum(int(r[k]) for r in group) for k in ('joint','returned','local','favorable','saving')]
            wins=sum(int(r['saving'])>0 for r in group)
            rows.append([label.title().replace('-','–')]+[f'{x:,}' for x in totals]+[f'{wins}/{len(group)}'])
        table(rows,[62,52,65,68,67,53,45],rh=18,emphasis=True)
    if name=='scenario':
        rows=[['Demand','Plot H','Joint C','LG+ here','Max. C','G.5','Floor (pp)']]
        for r in csvrows('scenario'):
            rows.append([r['skew'].title().replace('-','–')]+[f"{int(r[k]):,}" for k in ['plotted','joint','lg_demand','max_joint']]+[f"{float(r['appendix_G']):.2f}%",f"{float(r['lower_pp']):.3f}"])
        table(rows,[64,57,58,66,54,49,71],rh=19)
    if name=='edits':
        data=csvrows('ties')
        rows=[['ID','Demand','File','Joint','Returned','Local','Tied LG+','Δ','Best of 4']]
        fields=['joint','returned','local','favorable','saving','best_four']
        for r in data:
            rows.append([r['id']+('*' if int(r['extra_rows']) else ''),r['group'].title().replace('-','–'),r['file']]+
                        [f"{int(r[k]):,}" for k in fields])
        rows.append(['All','','']+[f"{sum(int(r[k]) for r in data):,}" for k in fields])
        table(rows,[34,55,34,48,57,45,57,36,56],fs=9.7,rh=13.35,emphasis=True)
    if name=='overlap':
        rows=[['Instance','Joint','LG+ here','Gap here','Gap in [1]','Comparison']]
        for r in csvrows('overlap'):
            rows.append([r['file'],r['joint'],r['local_LGplus'],r['local_pct']+'%',r['printed_pct']+'%',r['local_gap']])
        table(rows,[83,54,67,65,68,85],fs=10.4,rh=16.5)
    if name=='threshold':
        rows=[['Policy','Start','Matches','Total difference','Max. absolute']]
        for title,field,skip in [('Demand','demand',0),('Triggered-0','zero',0),('Triggered-0','zero',1),('Triggered-1/4','quarter',0),('Triggered-1/2','half',0)]:
            if field=='demand':
                vals=[round(10*float(r['demand']))-round(10*float(r['ref_demand'])) for r in csvrows('controls')]
            else:
                vals=[round(10*float(r['excess'])) for r in csvrows('thresholds') if r['policy']==field and r['skip']==str(skip) and r['ceil']=='0']
            assert len(vals)==32
            rows.append([title,str(skip+1),str(vals.count(0))+' / 32',f"{sum(vals):,}",f"{max(map(abs,vals))/10:.1f}"])
        table(rows,[99,49,66,100,98],rh=16)
    if name=='open':
        rows=[['Files','Count','Plan total','Bound total','Pooled gap','Max. gap']]
        for r in csvrows('open_gaps'):
            rows.append([r['group'].title(),r['files'],f"{int(r['upper']):,}",f"{int(r['lower']):,}",f"{float(r['gap_pct']):.2f}%",f"{float(r['max_pct']):.2f}%"])
        table(rows,[56,46,87,87,74,67],rh=17)
    if name=='sparse':
        rows=[['No.','Uniform','20–40','20–60','20–80']]
        s=csvrows('instances')
        for i in range(10):rows.append([str(i+1).zfill(4)]+[f"{int(s[k+i]['cost']):,}" for k in [150,120,130,140]])
        table(rows+[['Total','9,945','8,623','8,319','7,367']],[54,87,87,87,87],emphasis=True)
    if name=='local':
        rows=[['Case','Orders','LG+ default','LG+ best tie','Joint','Difference']]
        for r in csvrows('small30')[-10:]:
            a,b,d=[int(float(r[k])) for k in ['LGplus','bestLGplus','opt']]
            rows.append([r['id'][-2:],r['orders'],f'{a:,}',f'{b:,}',f'{d:,}',str(b-d)])
        table(rows+[['Total','28','13,349','13,282','13,161','121']],[48,52,87,90,68,76],emphasis=True)
    if name=='full':
        rows=[['Per cycle','Uniform','20–40','20–60','20–80','All four','Plot','Diff.']]
        data=csvrows('groups')
        for count in ['25','50','75','100','150','200','250','300']:
            rec=[r for r in data if r['count']==count]
            vals=[round(10*float(r['mean'])) for r in rec]
            ref=sum(round(10*float(r['ref_mean'])) for r in rec)
            rows.append([count]+[f'{x:,}' for x in vals+[sum(vals),ref]]+[f'{100*(1-sum(vals)/ref):.2f}%'])
        table(rows,[50,56,50,50,50,60,61,47],fs=9.9,rh=17)
    if name=='control':
        rows=[['Demand size','25','50','75','100','150','200','250','300'],['File Q','1,500','3,000','4,500','6,000','9,000','12,000','15,000','18,000'],['File L','500','500','750','750','1,000','1,250*','1,500*','1,750*']]
        table(rows,[72]+[45]*8,fs=9.5,rh=17)
    if name=='gaps':
        data=csvrows('groups')
        x=M+86;w=L-115;top=y-16
        for q in range(6):
            pos=x+w*q/5
            text(pos,top+3,str(q),'R',9.7,'center')
            c.setStrokeGray(.78);line(pos,top-4,pos,top-117,.38);c.setStrokeGray(0)
        for j,label in enumerate(['uniform','20-40','20-60','20-80']):
            row=top-20-26*j
            text(x-14,row-3,label.title().replace('-','–'),'R',10.6,'right')
            vs=[float(r['gain_pct']) for r in data if r['skew']==label]
            line(x+min(vs)*w/5,row,x+max(vs)*w/5,row,.65)
            for i,v in enumerate(vs):
                c.setLineWidth(.9);c.setFillGray(1 if i else 0)
                c.circle(x+v*w/5,row,2.1,fill=1);c.setFillGray(0)
        text(x+w/2,top-132,'Relative reduction from the plotted group mean (%)','I',10.3,'center')
        y-=160
    if name=='demo':
        for j,(letters,dist) in enumerate([('ABCD',48),('AB',30),('ABC',30),('ABD',44)]):
            x=M+22+111*j;top=y-14
            scale=6.9
            def loc(a,b):return (x+a*scale,top-(10-b)*scale)
            c.setStrokeGray(.55)
            for a in (0,5,10):line(*loc(a,0),*loc(a,10),.65)
            for b in (0,10):line(*loc(0,b),*loc(10,b),.65)
            c.setStrokeGray(0)
            for a,b,tag in [(0,4,'A'),(5,8,'B'),(5,2,'C'),(10,4,'D')]:
                px,py=loc(a,b);c.setLineWidth(.9);c.setFillGray(0 if tag in letters else 1);c.circle(px,py,3,fill=1);c.setFillGray(0)
                text(px+(6 if a else -6),py-3,tag,'B' if tag in letters else 'R',9,'left' if a else 'right')
            c.rect(x-2.7,top-scale*10-2.7,5.4,5.4,fill=1)
            text(x+34.5,top-86,letters+'   ('+str(dist)+')','R',10,'center')
        line(W/2,y-4,W/2,y-104,.4)
        text(M+111,y-120,'Nested groups','I',10.5,'center')
        text(M+333,y-120,'Feasible regrouping','I',10.5,'center')
        y-=132
def build(src):
    global y,page
    for page,block in enumerate(src.strip().split('@@@'),1):
        block=block.strip().splitlines();head=block.pop(0)
        y=H-72
        if page>1 or supplement:
            text(M,H-45,'P. LEPIARZ','R',8.6,'left',1)
            text(W-M,H-45,head.upper(),'R',8.6,'right',.8)
            rule(H-53,.5)
        else:title()
        text(M,40,'Futuriti Research    ·    FR-0004    ·    Preprint 1.0.0    ·    DOI 10.5281/zenodo.25719181','I',9.3)
        c.linkURL('https://doi.org/10.5281/zenodo.25719181',(M,36,M+290,49),relative=0)
        text(W-M,40,('S' if supplement else '')+str(page),'R',10.5,'right')
        for s in block:
            s=s.strip()
            if not s:continue
            k,v=s[:1],s[1:].strip()
            if k=='#':
                c.bookmarkPage('p'+str(page));c.addOutlineEntry(v,'p'+str(page))
                para(v,16.3,20,10,align=TA_LEFT,font='B')
            elif k=='%':y-=4;para(v,12.1,15,4,align=TA_LEFT,font='B')
            elif k=='!':para(v,10.55,13.3,9,15)
            elif k=='~':para(v,9.85,12.4,8,align=TA_LEFT)
            elif k=='=':
                body,tag=v.rsplit('(',1)
                body=body.strip().replace('     ','&#160;&#160;&#160;&#160;&#160;')
                text(W-M-3,y-13,'('+tag,'R',11.4,'right')
                para(body,12,17,9,20,align=TA_CENTER)
            elif k=='@':draw(v)
            elif k=='+':y-=float(v)
            elif k=='*':para(v,10.65,13.15,7,align=TA_LEFT)
            else:para(s)
        print(page,head,round(y,1),'LOW' if y<57 else '')
        c.showPage()
    c.save()
if __name__=='__main__':build((D/('supplement.txt' if supplement else 'manuscript.txt')).read_text(encoding='utf-8'))
