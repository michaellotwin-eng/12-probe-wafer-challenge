"""Build paper.pdf after center.py. Set LM_DIR to the Latin Modern TTF folder."""
import csv
import os
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

for name, style in [('Roman','regular'), ('Bold','bold'), ('Italic','italic')]:
    fm.registerFont(TTFont(name, str(Path(os.environ['LM_DIR']) / ('LM-'+style+'.ttf'))))

c = Canvas('paper.pdf', pagesize=(612, 792), pageCompression=1, invariant=1)
c.setTitle('Fixed and Adaptive Sampling for Wafer Screening')
c.setAuthor('')
y = 714


def p(text, font='Roman', size=12, leading=15, gap=8, align=4, indent=0):
    global y
    style = ParagraphStyle('body', fontName=font, fontSize=size, leading=leading,
                           alignment=align, leftIndent=indent, rightIndent=indent)
    block = Paragraph(escape(text).replace('Abstract. ', '<font name="Bold">Abstract.</font>  '), style)
    y -= block.wrap(466, 800)[1]
    block.drawOn(c, 73, y)
    y -= gap


def head(title):
    global y
    y -= 9
    p(title, 'Bold', 14, 18, 9, 0)


def end(n):
    global y
    print(n, round(y))
    assert y > 51
    c.setFont('Roman', 10)
    c.drawCentredString(306, 36, str(n))
    c.showPage()
    y = 728


def table(caption, rows, widths):
    global y
    p(caption, 'Italic', 10.5, 14, 7, 0)
    assert sum(widths) == 466
    for j, row in enumerate(rows):
        if j < 2:
            c.setLineWidth(.65)
            c.line(73, y, 539, y)
        x = 73
        font = 'Bold' if not j else 'Roman'
        c.setFont(font, 10)
        for field, width in zip(row, widths):
            assert fm.stringWidth(field, font, 10) <= width-3, field
            c.drawCentredString(x+width/2, y-14, field)
            x += width
        y -= 21
    c.line(73, y, 539, y)
    y -= 14


def read(grid, file):
    with open('results/center_'+grid+'/'+file+'.csv', newline='') as f:
        return list(csv.DictReader(f))


def pct(value):
    return f'{100*float(value):.2f}'


def rates(grid, t=10):
    return {r['policy']:r for r in read(grid, 'rates') if int(r['threshold']) == t}


def plot(grid, left, title):
    width, height = 180, 134
    limit = 40 if grid=='grid' else 8
    base = y-height-24
    c.setFont('Bold', 10)
    c.drawCentredString(left+width/2, y-8, title)
    c.setFont('Roman', 9)
    for i in range(5):
        x = left+width*i/4
        yy = base+height*i/4
        c.drawCentredString(x, base-12, str(i*5))
        c.drawRightString(left-5, yy-3, str(i*limit//4))
        c.setLineWidth(.3)
        c.setStrokeGray(.78)
        c.line(left, yy, left+width, yy)
    c.setStrokeGray(0)
    c.rect(left, base, width, height)
    c.saveState()
    path = c.beginPath()
    path.rect(left, base, width, height)
    c.clipPath(path, stroke=0)
    c.setDash([1, 2])
    c.setLineWidth(.6)
    c.line(left+width/2, base, left+width/2, base+height)
    for name, dash in [('Rings', []), ('CenterBalanced', [5, 3]), ('CenterAdaptive', [1, 2]), ('Balanced', [7, 2, 1, 2])]:
        pts = [(left+width*float(r['scan'])*5, base+height*float(r['miss'])*100/limit)
               for r in read(grid, 'curve') if r['threshold']=='10' and r['policy']==name]
        c.setLineWidth(1.3)
        c.setDash(dash)
        for a, b in zip(pts, pts[1:]):
            c.line(*a, *b)
    c.restoreState()
    c.drawCentredString(left+width/2, base-26, 'Unnecessary scans (%)')
    c.saveState()
    c.translate(left-25, base+height/2)
    c.rotate(90)
    c.drawCentredString(0, 0, 'Misses (%)')
    c.restoreState()

p('Fixed and Adaptive Sampling for Wafer Screening', 'Roman', 17, 22, 18, 1)
p('Abstract. A retrospective replay compared twelve-site wafer screening policies on two WM-811K grids. Giving randomized sampling the same center probe as a fixed ring design reduced misses from 11.81% to 5.48% on the first grid and from 2.70% to 0.02% on the second at matched unnecessary scans. Adaptive follow-up added no benefit at the primary operating point. The ordering of the nonadaptive designs differed between grids.', 'Roman', 10, 12.5, 10, 4, 24)
head('1   Introduction')
p('A semiconductor wafer contains individual chips called dies. If only twelve sites can be tested, sampling near a failure might reveal a cluster. It also leaves less room to search the rest of the wafer. A useful comparison must separate the value of moving toward a failure from the value of starting at an informative location.')
p('In the original replay, a fixed pattern always included the center. Two randomized policies had no such guarantee. The extension holds the first probe constant, compares the remaining eleven sites and repeats the experiment on a second wafer outline. The original grid was revisited after its results were known.')
head('2   Methodology')
p('The WM-811K archive [1] contains 811,457 maps. Outlines were ranked by frequency of the exact valid-site mask. After the most frequent, the next eligible mask required twelve sites and sixty retained lots. All copies of maps repeated across lots were excluded. Within lots, one copy of each map was retained. A hash of the lot identifier assigned the same split across both outlines.')
p('The evaluator classified a wafer as above threshold when at least 10% of its valid dies failed. Separate analyses used 5% and 20%. These study thresholds have no production status. A miss means releasing an above-threshold wafer. An unnecessary scan means escalating a below-threshold wafer. Each rate uses its own class as the denominator.')
p('The fixed design samples the valid site nearest the normalized centroid, five sites at mid-radius and six near the rim. The balanced design samples twelve angular sectors with a random starting angle. The adaptive design follows the same first six sites, then redirects two probes for one failure or three for multiple failures toward nearby untested sites.')
end(1)

head('2.1   Shared center and calibration')
p('For each randomized plan the center replaces the first site. If already scheduled, it swaps positions with the first site. Thus a balanced plan changes by at most one location. The adaptive policy receives the changed first six results before choosing follow-ups. Every replay uses twelve distinct sites. Policies see only the outline and their own probe outcomes.')
p('The score is the number of failed probes. For each grid, policy and threshold, a validation cutoff with randomized ties targets 10% unnecessary scans. Locked rates apply this rule unchanged to test lots. Matched rates interpolate each test curve at exactly 10% for comparison. The interpolation is a retrospective diagnostic.')
p('Sixteen paired randomized starts per wafer estimate expected performance. Each start is a separate decision. Paired percentile intervals use 2,000 bootstrap samples of whole test lots with the operating point matched again in each sample. Both classes must span at least 30 lots in validation and test.')
head('3   Results')
p('The first outline contains 710 valid sites on a 32 × 29 grid. Test data include 8,152 wafers with at least 71 failures and 1,960 below the threshold across 823 lots. The center failed on 5,049 above-threshold wafers and only ten below it. These are descriptive counts from the retained populations.')
p('The second most common outline, grid B, contains 515 valid sites on a 25 × 27 grid. Of 45,710 raw wafers, 25,155 remained after duplicate exclusions. Test data cover 713 lots. The center failed on 5,519 of 5,530 wafers with at least 52 failures and on none of the 630 below that threshold.')
names = ['Rings', 'Balanced', 'Adaptive', 'CenterBalanced', 'CenterAdaptive']
labels = ['Fixed rings', 'Balanced', 'Adaptive', 'Center + balanced', 'Center + adaptive']
first, second = rates('grid'), rates('second')
table('Table 1.  Miss rates (%) at the 10% study threshold. Matched rates fix extra scans at 10%.',
      [['Policy','A locked','A matched','B locked','B matched']] +
      [[label]+[pct(grid[k][col]) for grid in (first,second) for col in ('miss','matched_miss')]
       for label,k in zip(labels,names)], [126,82,88,82,88])
p('Locked unnecessary scans for rings, unmodified randomized plans and center-first randomized plans were 9.96%, 9.71% and 9.74% on A and 8.15%, 10.81% and 10.78% on B. The matched columns compare all policies at the same scan rate.', 'Roman', 10.5, 13, 6)
end(2)
head('3.1   Paired differences')
p('On grid A the original adaptive policy missed 4.79 percentage points more than fixed rings. Giving it the same center reduced its miss rate by 6.33 points (95% interval 6.04 to 6.64). The resulting advantage over rings was 1.54 points (1.04 to 2.05). Center-balanced sampling achieved the same rate without any follow-up probes.')
p('On grid B, rings missed no above-threshold wafers in this sample. Both center-first randomized policies missed 0.021%, a difference from rings of +0.021 points (95% interval 0.000 to 0.061). The two policies improved by 2.68 points over their original versions. The near-zero miss rates leave little room to distinguish designs.')
plot('grid', 109, 'A.  710 sites')
plot('second', 350, 'B.  515 sites')
y -= 199
p('Figure 1.  Misses versus unnecessary full scans at the 10% study threshold. Solid curves show fixed rings, dashed curves show center-balanced sampling and dotted curves show center-adaptive sampling. Dash-dot curves show the original balanced design. Vertical scales differ. The vertical line marks the matched operating point.', 'Italic', 10.5, 13, 9, 0)
head('3.2   Threshold sensitivity')
p('At the 5% study threshold, the center-first policies again tied. At 20%, adaptive follow-up reduced matched misses relative to center-balanced sampling by 0.15 points on A and 2.26 points on B. Both paired intervals included zero. On B, the adaptive design led rings by 5.67 points, but that comparison also changes spatial coverage.')
end(3)
head('4   Discussion')
p('A single failed probe already guaranteed a full scan under the primary validation rules. When the first six probes all passed, the adaptive policy retained the balanced plan. Otherwise, it could change the remaining sites only after escalation was certain. This explains the identical decisions. It does not imply that later probes carry no information about the wafer.')
p('The 20% threshold changes the role of the center. On grid B, 226 of 860 below-threshold wafers had a failed center. One failure no longer settled the decision. Targeting neighbors could then help detect additional failures or leave a different region untested.')
rows = [['Grid', 'Threshold', 'Rings', 'Balanced¹', 'Adaptive¹', 'Difference [95% interval]']]
for grid, label in [('grid','A'), ('second','B')]:
    for t in (5,10,20):
        r = rates(grid, t)
        diff = next(d for d in read(grid,'paired') if int(d['threshold']) == t and
                    d['policy']=='CenterAdaptive' and d['baseline']=='CenterBalanced'
                    and d['mode']=='matched' and d['metric']=='miss')
        a, lo, hi = [pct(diff[key]) for key in ('delta','lo','hi')]
        rows.append([label, str(t)+'%']+[pct(r[k]['matched_miss']) for k in
                    ('Rings','CenterBalanced','CenterAdaptive')]+[f'{a} [{lo}, {hi}]'])
table('Table 2.  Matched miss rates (%) and adaptive minus balanced differences (points).',
      rows, [35,65,50,72,69,175])
p('¹ Both randomized designs start at the center. Intervals are pointwise. Secondary comparisons are exploratory. Zero differences at the lower thresholds reflect the decision rule.', 'Roman', 10.5, 13)
p('The center was unusually informative on these retained maps. The study cannot separate physical spatial variation from measurement conventions or data selection. It uses two outlines from one archive and recalibrates each separately. A zero observed miss rate gives no guarantee on future lots.')
head('5   Conclusion')
p('Use the center-balanced design for the first grid and retain rings on the second at the primary operating point. Neither grid supports adding local follow-up for that decision. Independent wafer data with different center behavior would be needed before adopting a common sampling policy.')
head('References')
p('[1] M.-J. Wu, J.-S. R. Jang and J.-L. Chen. Wafer Map Failure Pattern Recognition and Similarity Ranking for Large-Scale Data Sets. IEEE Transactions on Semiconductor Manufacturing 28 (2015), 1–12. doi:10.1109/TSM.2014.2364237.', 'Roman', 10.5, 13)
end(4)
c.save()
