"""Render the paper and stand-alone figures after verify.py."""
import os,csv,sys
from pathlib import Path
import numpy as np
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
import pypdfium2 as pdf

fonts=Path(os.getenv('TNR_DIR','C:/Windows/Fonts'))
for alias,filename,mac,fallback in [('T','times.ttf','Times New Roman.ttf','Times-Roman'),('B','timesbd.ttf','Times New Roman Bold.ttf','Times-Bold')]:
    f=next((fonts/n for n in [filename,mac] if (fonts/n).exists()),None)
    if f: fm.registerFont(TTFont(alias,str(f)))
    else:
        print('Missing Times New Roman. Using',fallback,file=sys.stderr)
        fm.registerFont(fm.Font(alias,fallback,'WinAnsiEncoding'))
root=Path('results/grid12')
def read(name,b=12):
    with Path(f'results/grid{b}/{name}.csv').open() as f: return list(csv.DictReader(f))
def select(name,t,b=12):
    return [r for r in read(name,b) if int(r['threshold'])==t]
rates=select('rates',10)
assert np.allclose([float(r['matched_miss']) for r in rates],[.070256,.11812,.11812],atol=.000002)
file='The-12-Probe-Wafer-Challenge.pdf'
c=Canvas(file,pagesize=(612,792),invariant=1)
c.setTitle('The 12-Probe Wafer Challenge')
c.setAuthor('Michael Lotwin')
ink='#182835'
muted='#405562'
rule='#BDCCD1'
blue='#25558B'
rust='#AF431F'
green='#00685B'
def txt(x,y,t,size=12,font='T',color=ink,align='left'):
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,792-y,str(t))
def line(x,y,u,v,color=rule,w=.6,dash=()):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(w)
    c.setDash(dash)
    c.line(x,792-y,u,792-v)
    c.setDash([])
def page(n,title):
    global y
    txt(58,38,'MICHAEL LOTWIN     /     SEMICONDUCTOR ENGINEERING',9,'B',muted)
    txt(554,38,'DECEMBER 2026',9,'B',muted,'right')
    line(58,47,554,47)
    txt(58,760,'The 12-Probe Wafer Challenge',10,'T',muted)
    txt(554,760,str(n),10,'B',muted,'right')
    line(58,745,554,745)
    txt(58,82,title,20,'B')
    y=110
def para(t,size=12,step=15.5):
    global y
    for s in simpleSplit(t,'T',size,496):
        txt(58,y,s,size)
        y+=step
    y+=7
def heading(t):
    global y
    y+=6
    txt(58,y,t,14,'B',green)
    y+=21
def end():
    print('last baseline',y-22)
    assert y-22<740
    c.showPage()
def table(xs,rows):
    global y
    line(58,y-13,554,y-13,muted)
    for i,row in enumerate(rows):
        for j,(x,s) in enumerate(zip(xs,row)):
            txt(x,y,s,10.6 if i==0 else 11.5,'B' if i==0 else 'T',ink,'right' if j else 'left')
        line(58,y+6,554,y+6)
        y+=21
    y+=6

page(1,'The 12-Probe Wafer Challenge')
txt(58,106,'Can adaptive sampling improve the decision to inspect an entire wafer?',15)
txt(58,131,'Michael Lotwin',12,'B')
y=164
heading('Abstract')
para('A wafer may contain hundreds of individual chips, or dies. If an engineer can test only 12 before deciding whether to inspect the rest, should a failed test redirect the remaining probes? This study replayed three sampling plans on 10,112 previously unseen wafer maps from 823 manufacturing lots. Each map had 710 valid sites. The primary study classified a wafer as bad if at least 10% of its sites failed. At a matched 10% rate of unnecessary scans, fixed sampling missed 7.03% of bad wafers. Both randomized plans missed 11.81%. The adaptive plan missed 4.79 percentage points more than the fixed plan (95% paired interval, 4.21 to 5.40). The choice of initial sites mattered more than local follow-up under this decision rule.')
heading('1. Introduction')
para('Before a wafer is cut into individual chips, a probe can make electrical contact with a die to test whether it works. Recording the result at each position creates a wafer map. A complete map reveals where failures occurred, but a screening decision must be made with only a fraction of that information.')
para('Consider two wafers with the same number of failed dies. On one, most failures lie next to one another. On the other, they are scattered. If a probe lands inside the cluster, testing its neighbors may find several more failures. Those tests also leave distant parts of the wafer unexamined. Whether the extra local evidence helps depends on the decision the engineer still needs to make.')
para('Wu, Jang and Chen introduced a large collection of wafer maps for studying failure patterns [1]. Here, each archived map serves as a record of outcomes that can be revealed one site at a time. The question is whether a sampling plan can identify wafers that warrant a full scan. The analysis does not attempt to diagnose what caused a pattern.')
heading('1.1 Decision and error costs')
para('Release ends the simulated inspection. Escalation requests a full scan. A miss occurs when a bad wafer is released. An unnecessary scan occurs when a wafer below the study threshold is escalated. A policy could avoid every miss by scanning everything, so the comparison holds the unnecessary-scan rate constant. Neither action represents a production authorization.')
end()
page(2,'2. Materials and methods')
heading('2.1 Wafer maps and independent lots')
para('The WM-811K file [2] contained 811,457 maps and 46,293 distinct lot names. A lot groups wafers processed together. No lot name was missing, and each lot and wafer-index pair was unique. Each cell was background (0), a passing die (1), or a failed die (2). The count of nonzero cells agreed with the recorded die count on every wafer. The study used the most common exact outline among 15,967 outlines, a 32 × 29 grid with 710 valid sites.')
para('Hashing each shape and its ordered cell values identified 696,599 distinct maps. Of 66,959 records on the chosen outline, 23,673 belonged to exact matches spanning lots. Excluding all such records and three additional within-lot repeats left 43,283 unique maps. This exclusion changes the population. Its effect was checked separately.')
para('A deterministic hash assigned entire lots to development (21,751 wafers), validation (11,420) or testing (10,112). Development data were used to check sample support. No lot or identical map crossed partitions. The primary threshold was 71 failed dies. The 5% and 20% checks required at least 36 and 142 failures, respectively. No pattern annotation determined quality.')
heading('2.2 Three policies with the same test budget')
para('Fixed rings. One probe visited the center. Five sites lay near 52% of the radius and six near 90%, with positions rounded to valid dies. This plan was identical for every wafer.')
para('Balanced random. The policy sorted valid sites by angle, chose a random starting offset and formed 12 sectors with nearly equal die counts. It sampled one site per sector, visiting alternate sectors first so the first six probes covered the wafer.')
para('Adaptive. The policy shared the balanced plan’s first six sites. With no failures it retained all remaining sites. With one failure it redirected the final two probes. With two or more it redirected three. Follow-ups rotated among failed anchors and visited the nearest untested die. No second-stage result could change the plan again.')
heading('2.3 Calibration and uncertainty')
para('Only the evaluator saw the full map. All policies ranked wafers by observed failure count. For each policy, validation data set a cutoff and a probability of escalating at equality to target 10% unnecessary scans. Rules were saved before test scoring. Randomized policies shared 16 draws per wafer, each limited to 12 tests. The analysis averaged their decisions and integrated tie probabilities exactly.')
para('A paired bootstrap resampled all 823 test lots with replacement 2,000 times. Each replicate kept every wafer and draw from each selected lot together. Percentile intervals condition on the validation rules and random draws. The same procedure was repeated at budgets of 6 and 24 with half the probes reserved for each stage.')
end()
page(3,'3. Results')
para('Of the 10,112 held-out wafers, 8,152 met the primary failure threshold and 1,960 fell below it. Fixed rings had the lowest validation miss rate. With the validation rules held fixed, adaptive sampling avoided about five unnecessary scans but missed about 393 additional bad wafers relative to rings.')
heading('Table 1. Decisions with validation rules held fixed')
table([58,245,339,449,554],[['Policy','Misses','Miss rate','Extra scans','Scan rate']]+[[r['policy'],f"{float(r['expected_misses']):,.1f}",f"{float(r['miss']):.2%}",f"{float(r['expected_extra_scans']):,.1f}",f"{float(r['scan']):.2%}"] for r in rates])
para('Counts are expectations. The denominator for misses is the number of bad wafers. The denominator for unnecessary scans is the number below the threshold.',10.5,13)
def chart(top):
    styles=[('Rings',blue,()),('Balanced',rust,(5,3)),('Adaptive',green,(1.8,1.8))]
    for j,(name,col,dash) in enumerate(styles):
        x=158+j*108
        line(x,top,x+23,top,col,1.8,dash)
        txt(x+29,top+3,name,10,'B',col)
    for threshold,x,limit in [(10,91,20),(20,347,100)]:
        txt(x,top+23,f'{threshold}% failed-die threshold',11.5,'B')
        X=lambda a:x+198*a/limit
        Y=lambda a:top+161-1.26*a
        for i in range(0,101,20):
            line(x,Y(i),x+198,Y(i))
            txt(x-5,Y(i)+3,i,9,'T',muted,'right')
        for i in range(0,limit+1,limit//4): txt(X(i),top+174,i,9,'T',muted,'center')
        line(X(10),Y(0),X(10),Y(100),muted,.8,(3,2))
        for name,col,dash in styles:
            def points(f):
                return [(100*float(r['scan']),100*float(r['miss'])) for r in select(f,threshold) if r['policy']==name]
            q=points('curve')
            for (a,b),(d,e) in zip(q,q[1:]):
                if a>=limit: break
                if d>limit:
                    e=b+(e-b)*(limit-a)/(d-a)
                    d=limit
                line(X(a),Y(b),X(d),Y(e),col,1.9 if name=='Balanced' else 1.35,dash)
            a,b=points('rates')[0]
            c.setFillColor(HexColor(col))
            c.circle(X(a),792-Y(b),3.2 if name=='Balanced' else 2,fill=1,stroke=0)
        txt(x+99,top+189,'Unnecessary scans (%)',10,'T',ink,'center')
        c.saveState()
        c.translate(x-24,792-top-98)
        c.rotate(90)
        c.setFont('T',10)
        c.drawCentredString(0,0,'Missed bad wafers (%)')
        c.restoreState()
chart(311)
y=522
para('Figure 1. Changing the required number of hits trades misses for extra scans. Lower and farther left is better. Dots mark the frozen rules. Dashed vertical guides mark 10% unnecessary scans. The left panel expands the first 20% of the horizontal range. The two randomized curves overlap near the primary target.',10.5,13)
heading('3.1 Comparing policies at exactly the same scan rate')
para('To separate sampling performance from small differences in actual scan rates, the evaluator interpolated each test curve at 10% unnecessary scans. This comparison did not alter the frozen decisions. Each bootstrap replicate repeated the interpolation. The resulting miss rates were 7.03% for rings and 11.81% for each randomized plan.')
para('The tie has a simple explanation. One failure already guaranteed escalation. If the first six probes all passed, both randomized plans visited exactly the same remaining sites. If a probe failed, the decision was already settled. Adaptive sampling redirected probes on 65.6% of bad-wafer draws without changing a single primary decision.')
end()
page(4,'3.2 When follow-up changes a decision')
para('At the secondary 20% threshold, 1,155 test wafers had at least 142 failed dies. The two randomized rules escalated with four or more hits and released with two or fewer. With three hits they escalated probabilistically. The examples below avoid ties. Each pair shares the first nine sites. Only probes 10–12 differ.')
for j,(color,label) in enumerate([('#DAE3E8','Pass'),('#DB805A','Fail'),(ink,'Probed pass'),('#932E14','Probed fail')]):
    x=118+94*j
    c.setFillColor(HexColor(color))
    c.rect(x,792-189,9,9,fill=1,stroke=0)
    txt(x+14,189,label,10)
for ix,key in enumerate(['helps','hurts']):
    q=np.load(root/(key+'.npz'))
    x=58+ix*254
    txt(x,216,['A. Follow-up helps','B. Follow-up hurts'][ix],13,'B')
    txt(x,234,f"Row {q['row']}   /   {q['lot']}   /   draw {q['draw']}   /   {q['x'].sum()} failures",10,'T',muted)
    for j,path in enumerate(q['paths']):
        pitch=3.93
        x0=x+122*j+2
        txt(x0+57,255,['Balanced','Adaptive'][j],11,'B',ink,'center')
        for i,(rr,cc) in enumerate(np.argwhere(q['mask'])):
            xx=x0+cc*pitch
            yy=262+rr*pitch
            hit=q['x'][i]
            probe=i in path
            col=('#932E14' if hit else ink) if probe else ('#DB805A' if hit else '#DAE3E8')
            c.setFillColor(HexColor(col))
            c.rect(xx,792-yy-pitch,pitch-.14,pitch-.14,stroke=0,fill=1)
            if probe:
                step=list(path).index(i)+1
                txt(xx+1.9,yy+3.02,step,3.35 if step>9 else 3.65,'B','#FFFFFF','center')
        call='Escalate' if q['prob'][j] else 'Release'
        txt(x0+57,405,f"{q['scores'][j]} hits / {call}",10.5,'B',green if call=='Escalate' else rust,'center')
line(306,209,306,414)
y=432
para('Figure 2. Numbers mark probe order. Dark cells are observed by the policy. Pale cells are visible only to the evaluator. The examples are the first unambiguous reversal in each direction, using zero-based source rows and draw indices. A high-resolution copy accompanies the paper.',10.5,13)
para('In A, probes 3 and 4 failed. Probes 11 and 12 then found two neighboring failures. In B, probes 4 and 6 failed, but every local follow-up passed. The balanced plan caught failures at probes 10 and 12 instead. Among 18,480 paired draws on bad wafers, 409 unambiguous reversals favored adaptation and 192 favored balanced sampling. These draws include repeated wafers.')
heading('Table 2. Miss rates at 10% unnecessary scans')
rows=[['Budget','Threshold','Rings','Balanced','Adaptive','Difference in points (95% CI)']]
for b,t in [(6,10),(12,5),(12,10),(12,20),(24,10)]:
    d,=[z for z in select('paired',t,b) if z['mode']=='matched' and z['baseline']=='Rings' and z['metric']=='miss']
    delta,lo,hi=[100*float(d[k]) for k in ['delta','lo','hi']]
    rows.append([str(b),str(t)+'%']+[f"{float(z['matched_miss']):.2%}" for z in select('rates',t,b)]+[f'{delta:+.2f}  [{lo:+.2f}, {hi:+.2f}]'])
table([58,165,225,302,374,554],rows)
para('Differences subtract rings from adaptive before rounding. Positive values indicate more misses with adaptation. The 5% and 10% thresholds classify only 13 test wafers differently.',10.5,13)
end()
page(5,'4. Discussion')
heading('4.1 A location effect on one wafer grid')
para('On wafers above the primary threshold, the center site failed 61.9% of the time. The average over all valid sites was 16.8%. On wafers below the threshold, the center site failed only 0.51% of the time. That contrast suggested a direct check. Would the fixed plan still perform well if it kept both rings but replaced the center probe?')
para('Replacing the center with a uniformly selected unused site and recalibrating raised the miss rate from 7.03% to 15.60% at 9.81% unnecessary scans. Rotating the rings in five-degree increments while retaining the center gave miss rates from 5.37% to 8.32%. These exploratory tests suggest that the fixed design benefited from its center position. The maps alone cannot explain the physical origin of that difference.')
heading('4.2 Limits of the evidence')
para('Only 97 held-out maps had pattern annotations. Evaluator-defined geometric groups therefore used full-map failure locations after scoring. Among 132 edge-heavy bad wafers, rings missed 4.34% and adaptive sampling missed 10.87%. Among 6,170 diffuse bad wafers, the corresponding rates were 7.44% and 11.68%. No bad wafer met the compact-cluster definition. The repository gives the geometry rules and support counts.')
para('This grid represents about 8.3% of the original records. Excluding repeated maps changes the prevalence of failures. When one representative of each distinct map was kept instead, the matched difference was still 4.64 points. Of 1,960 below-threshold wafers in the primary test set, 1,917 had at most seven failed dies. A population concentrated near the cutoff could be much harder to screen.')
heading('5. Conclusion')
para('For 12 probes on this grid, fixed rings are the better choice under the primary rule. At the 20% threshold, adaptive sampling reduced misses by 1.44 percentage points relative to balanced sampling (95% interval, 0.72 to 2.16), but its advantage over rings remained uncertain. A useful next experiment would give both plans the same center probe and test them on a second grid. The present replay establishes neither production safety nor test-time savings.')
heading('References and reproducibility')
para('[1] M.-J. Wu, J.-S. R. Jang and J.-L. Chen. “Wafer Map Failure Pattern Recognition and Similarity Ranking for Large-Scale Data Sets.” IEEE Transactions on Semiconductor Manufacturing 28(1), 1–12 (2015). DOI 10.1109/TSM.2014.2364237.',10.5,13)
para('[2] WM-811K, LSWMD.pkl. Hugging Face mirror, lslattery/wafer-defect-detection. The repository includes the file hash, study protocol, Python scripts and reference tables.',10.5,13)
txt(58,y,'github.com/michaellotwin-eng/12-probe-wafer-challenge',10.5,'B',green)
c.linkURL('https://github.com/michaellotwin-eng/12-probe-wafer-challenge',(58,792-y-3,340,792-y+11))
y+=22
end()
c.save()
doc=pdf.PdfDocument(file)
for i,name,clip in [(2,'tradeoff',(50,291,563,508)),(3,'replays',(52,174,560,416)),(0,'abstract',(48,57,564,313))]:
    scale=5 if i==3 else 3
    im=doc[i].render(scale=scale).to_pil().copy()
    im.crop(tuple(n*scale for n in clip)).save(name+'.png',optimize=True)
