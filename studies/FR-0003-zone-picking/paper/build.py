"""Build paper.pdf from paper.tex and the accompanying measurements.
Requires Python 3.10+, ReportLab and Tectonic. Run in a writable copy.
"""
import csv
from pathlib import Path
import shutil
import subprocess
import tempfile
from tables import write_tables, singles, effect
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "results"
labels = {"medium":"M", "medium-longbatch":"M250", "medium-fewzones":"M10",
          "medium-fewerzones":"M3", "large":"L", "large-longbatch":"L250",
          "large-fewzones":"L10", "large-fewerzones":"L3"}

def components(mode):
    with (DATA / (mode + ".csv")).open(encoding="utf-8", newline="") as src:
        pairs = list(csv.DictReader(src))
    for name in dict.fromkeys(r["class"] for r in pairs):
        group = [r for r in pairs if r["class"] == name]
        assert len(group) == 5
        def total(field):
            return sum(int(r[field]) for r in group)
        r, f = ("reference", "candidate") if mode == "single" else ("route_cost_ref", "cost_f1")
        q = total("items_f1") / total("items_ref")
        c = total(f) / total(r)
        yield labels[name], 100*(1-q), 100*(q-c), 100*(1-c/q)

def paired_plot(path):
    """Point estimates and simultaneous intervals for the exchange comparison."""
    series = singles()
    c = Canvas(str(path), pagesize=(470, 167), invariant=True)
    ink, gray, grid, teal, amber = map(HexColor,
        ["#152f41", "#4b6071", "#ced8de", "#00756b", "#af5000"])
    def text(x, y, s, color=ink, size=9, bold=False):
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.setFillColor(color)
        c.drawString(x, y, s)
    obs = {(label,n):effect(g["skip_stop_f1_exchange_repack"],g["f1_original"])
           for (label,n),g in series.items()}
    text(0,155,"Distance per unit relative to Stop with order exchange",bold=True)
    text(325,155,"5 inputs",amber,bold=True)
    text(391,155,"12 inputs",teal,bold=True)
    low = min(row[3] for row in obs.values())
    high = max(row[4] for row in obs.values())
    extent = max(2, int(max(-low, high)//2+1)*2)
    x = lambda value: 246+198*value/extent
    for tick in range(-extent,extent+1,2):
        c.setLineWidth(1 if tick==0 else .5)
        c.setStrokeColor(gray if tick==0 else grid)
        c.line(x(tick),29,x(tick),146)
        c.setFillColor(gray)
        c.setFont("Helvetica",8)
        c.drawCentredString(x(tick),18,f"{tick}%")
    for j,label in enumerate(("M","M250","M10","M3")):
        y = 132-29*j
        text(0,y-3,label,bold=True)
        for n,dy,color in ((5,5,amber),(12,-5,teal)):
            delta,_,_,lo,hi,_ = obs[label,n]
            c.setStrokeColor(color)
            c.setFillColor(color)
            c.setLineWidth(1.3)
            c.line(x(lo),y+dy,x(hi),y+dy)
            for value in (lo,hi):
                c.line(x(value),y+dy-2.5,x(value),y+dy+2.5)
            if n==5:
                c.circle(x(delta),y+dy,2.4,stroke=0,fill=1)
            else:
                c.rect(x(delta)-2.4,y+dy-2.4,4.8,4.8,stroke=0,fill=1)
    text(42,2,"Shorter with exchange control",gray,8)
    text(382,2,"Shorter with F1",gray,8)
    c.save()


def example(path):
    """Same stock and stops, two choices of copy. Axes are schematic."""
    c = Canvas(str(path), pagesize=(470,143), invariant=True)
    ink, gray, line, teal, amber = map(HexColor,
        ["#152f41","#4b6071","#ced8de","#00756b","#b6600a"])
    def label(x,y,s,color=ink,bold=False,size=9):
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica",size)
        c.drawString(x,y,s)
    c.setLineCap(1)
    c.setLineJoin(1)
    for i,offset in enumerate([0,245]):
        x=offset+15
        label(offset+1,130,["A    Near the conveyor","B    On the planned trip"][i],bold=True,size=10)
        c.setStrokeColor(line)
        c.setLineWidth(0.7)
        for aisle in range(1,10):
            c.line(x+15*aisle,26,x+15*aisle,112)
        c.line(x-6,26,x+144,26)
        c.setStrokeColor(teal)
        c.setLineWidth(2.5)
        c.line(x,26,x+120,26)
        c.line(x+120,26,x+120,106)
        if i==0:
            c.setStrokeColor(amber)
            c.line(x+15,26,x+15,42)
        for xx,y,color in [(x,26,ink),(x+120,106,ink),
                           (x+15,42,amber if i==0 else line),
                           (x+120,98,teal if i==1 else line)]:
            c.setStrokeColorRGB(1,1,1)
            c.setLineWidth(1)
            c.setFillColor(color)
            c.circle(xx,y,3.8,stroke=1,fill=1)
        label(x+127,104,"Stop (8, 20)",gray)
        if i==0:
            label(x+22,46,"Pick (1, 4)",amber,True)
        else:
            label(x+127,90,"Pick (8, 18)",teal,True)
        label(x-12,9,"Conveyor",gray)
        label(x+76,9,["64 units  (+8)","56 units  (+0)"][i],ink,True)
    c.save()

def figure(path):
    c = Canvas(str(path), pagesize=(470,237), invariant=True)
    ink, gray, line, teal, sand = map(HexColor, ["#152f41","#4b6071","#ced8de","#00756b","#eaaa49"])
    def text(x,y,s,size=9,color=ink,bold=False,right=False):
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica",size)
        (c.drawRightString if right else c.drawString)(x,y,s)
    for x,label,col in [(1,"Fewer picks",sand),(97,"Less distance per pick",teal)]:
        c.setFillColor(col)
        c.rect(x,224,10,8,stroke=0,fill=1)
        text(x+15,224,label,9)
    text(371,224,"Total",9,ink,True,True)
    text(464,224,"Per pick",9,ink,True,True)
    origin,scale=84,13.2
    for tick in (0,5,10,15):
        x=origin+scale*tick
        c.setLineWidth(0.5)
        c.setStrokeColor(line)
        c.line(x,7,x,203)
        text(x+6,208,f"{tick}%",8,gray,right=True)
    y=191
    for mode,title in (("single","Single"),("multi","Multi")):
        text(1,y,title,9,ink,True)
        for label,items,rate,per in components(mode):
            text(72,y,label,9,gray,right=True)
            for x,width,col in [(0,items,sand),(items,rate,teal)]:
                c.setFillColor(col)
                if width>0:
                    c.rect(origin+x*scale,y-0.8,width*scale,7.8,stroke=0,fill=1)
            text(371,y,f"{items+rate:.2f}%",9,ink,right=True)
            text(464,y,f"{per:.2f}%",9,ink,True,True)
            y-=13.5
        if mode=="single":
            c.setStrokeColor(line)
            c.line(0,y+6,466,y+6)
            y-=8
    c.save()

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp)
        write_tables(target)
        figure(target / "components.pdf")
        example(target / "example.pdf")
        paired_plot(target / "paired.pdf")
        shutil.copyfile(HERE / "paper.tex",target / "paper.tex")
        subprocess.run(["tectonic","--keep-logs","paper.tex"],check=True,cwd=target)
        for line in (target / "paper.log").read_text(encoding="utf-8",errors="replace").splitlines():
            if any(k in line for k in ("Overfull","Missing character","undefined references")):
                print(line)
        shutil.copyfile(target / "paper.pdf", HERE / "paper.pdf")

