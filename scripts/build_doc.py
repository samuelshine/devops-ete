# Renders terminal transcripts and browser shots into screenshots/, then builds the Word doc.
# usage: python3 scripts/build_doc.py <work-dir with tx/ and shots/>
import os, re, sys
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

W = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SHOTS = os.path.join(ROOT, 'screenshots')
URL = {
 '1a-app-v1': 'localhost:8110/', '1a-app-v2': 'localhost:8110/', '1b-app-redis': 'localhost:8110/',
 '1b-helm-v1': 'localhost:8111/', '1b-helm-v2': 'localhost:8111/', '2a-before': 'localhost:8111/', '2a-after': 'localhost:8111/',
 'gh-actions': 'github.com/samuelshine/devops-ete/actions', 'gh-run': 'github.com/samuelshine/devops-ete/actions/runs/49206155168',
 'dockerhub-tags': 'hub.docker.com/r/samuelshine/cats-vs-dogs/tags', 'jenkins-job': 'localhost:8120/job/cats-vs-dogs/',
 'jenkins-b2': 'localhost:8120/job/cats-vs-dogs/2/', 'prom-targets': 'localhost:9095/targets?search=cats-dogs-prod',
 'prom-rules-ok': 'localhost:9095/alerts?search=CatsVsDogs', 'grafana-final': 'localhost:3005/d/cats-vs-dogs',
 'grafana-spike': 'localhost:3005/d/cats-vs-dogs', 'grafana-down': 'localhost:3005/d/cats-vs-dogs',
 'prom-cpu-firing': 'localhost:9095/alerts?search=CatsVsDogs&state=firing', 'prom-down-firing': 'localhost:9095/alerts?search=CatsVsDogsDown',
 'q3-gh-repo-q3': 'github.com/samuelshine/devops-ete-q3', 'q3-pr-merged-end': 'github.com/samuelshine/devops-ete-q3/pull/1',
 'q3-gh-actions-q3': 'github.com/samuelshine/devops-ete-q3/actions', 'q3-gh-run-q3': 'github.com/samuelshine/devops-ete-q3/actions/runs/49209928011',
 'q3-dockerhub-q3': 'hub.docker.com/r/samuelshine/name-my-pet/tags', 'q3-app-q3': 'localhost:8130/', 'q3-app-q3-dbdown': 'localhost:8130/',
 'am-spike': 'localhost:9097/#/alerts', 'am-down': 'localhost:9097/#/alerts', 'inbox-spike': 'localhost:8113/', 'inbox-final': 'localhost:8113/',
}
reg = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 26, index=0)
bold = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 26, index=1)
tf = ImageFont.truetype('/System/Library/Fonts/SFNS.ttf', 24)
CW = reg.getlength('M'); LH = 36; PAD = 28; BAR = 56; MAXC = 124
BG = (30, 31, 36); FG = (220, 223, 228); GREEN = (126, 211, 135); BLUE = (122, 176, 255); RED = (255, 123, 114)
PROMPT = 'samuel@macbook devops-ete % '

def frame(w, h, title, bg=BG, dark=True):
    img = Image.new('RGB', (w, h), (236, 236, 236)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=bg)
    d.rounded_rectangle([0, 0, w - 1, BAR + 18], 18, fill=(52, 54, 60) if dark else (232, 232, 232))
    d.rectangle([0, BAR, w - 1, BAR + 18], fill=bg)
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        d.ellipse([24 + i * 34, BAR // 2 - 10, 44 + i * 34, BAR // 2 + 10], fill=c)
    tw = d.textlength(title, font=tf); d.text(((w - tw) / 2, BAR // 2 - 14), title, font=tf, fill=(200, 200, 205) if dark else (70, 70, 70))
    return img, d

def terminal(name, out):
    raw = open(os.path.join(W, 'tx', name + '.txt')).read().rstrip('\n').split('\n')
    lines = []
    for l in raw:
        l = l.rstrip().replace('\t', '    ').replace('ℹ', 'i')
        while len(l) > MAXC: lines.append(l[:MAXC]); l = '  ' + l[MAXC:]
        lines.append(l)
    cols = max(60, max(len(l) for l in lines))
    folder = 'devops-ete-q3' if name.startswith('q3-') else 'devops-ete'
    img, d = frame(int(PAD * 2 + cols * CW), BAR + PAD * 2 + LH * len(lines), f'samuel — {folder} — zsh')
    y = BAR + PAD
    for l in lines:
        m = re.match(r'^samuel@macbook (\S+) % ', l)
        if m:
            d.text((PAD, y), 'samuel@macbook', font=bold, fill=GREEN)
            d.text((PAD + CW * 14, y), f' {m.group(1)} %', font=bold, fill=BLUE)
            d.text((PAD + CW * (17 + len(m.group(1))), y), l[m.end() - 1:], font=bold, fill=FG)
        else:
            col = FG
            if re.search(r'(✔|successfully|Succeeded|SUCCESS|deployed|Running|Complete| yes$|metrics: ok|200 )', l): col = GREEN
            if re.search(r'(✖|FATAL|Error|ERROR|FAILED|failed|CrashLoopBackOff|rejected|Terminating| no$|not ok)', l): col = RED
            d.text((PAD, y), l, font=reg, fill=col)
        y += LH
    img.save(out)

def browser(name, out):
    shot = Image.open(os.path.join(W, 'shots', name + '.png')).convert('RGB')
    url = URL[name]
    w, h = shot.size; top = BAR + 44
    img, d = frame(w, h + top, '', bg=(255, 255, 255), dark=False)
    d.rectangle([0, BAR, w, top], fill=(242, 242, 242))
    d.rounded_rectangle([140, BAR + 4, w - 140, top - 8], 10, fill=(255, 255, 255), outline=(210, 210, 210))
    d.text((160, BAR + 8), ('https://' if url.startswith(('github', 'hub.')) else 'http://') + url, font=tf, fill=(60, 60, 60))
    img.paste(shot, (0, top)); img.save(out)


# ---------- content ----------
# ('p', text) | ('note', text) | ('shot', key, caption) | ('q', number, title)
from content import CONTENT, INTRO, OBSERVED

os.makedirs(SHOTS, exist_ok=True)
for f in os.listdir(SHOTS): os.remove(os.path.join(SHOTS, f))
rendered = {}
for item in CONTENT:
    if item[0] != 'shot': continue
    key = item[1]; name = key.lstrip('@')
    out = os.path.join(SHOTS, f'{len(rendered) + 1:02d}-{name}.png')
    (browser if key.startswith('@') else terminal)(name, out); rendered[key] = out
for it in CONTENT:
    if it[0] == 'shot': assert len(it[2].split()) <= 12, it[2]

doc = Document(os.path.join(ROOT, '..', 'lab-5', 'DevOps-Lab-5-Documentation.docx'))
body = doc.element.body
for el in list(body):
    if not el.tag.endswith('sectPr'): body.remove(el)
for sec in doc.sections:
    for part in (sec.footer, sec.header, sec.first_page_footer):
        for el in part._element.iter(qn('w:t')):
            if el.text and 'Lab 5' in el.text: el.text = el.text.replace('Lab 5', 'ETE')

def p(text, style=None, bold=False, italic=False, size=None, after=6, color=None):
    para = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    r = para.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = RGBColor.from_string(color)
    para.paragraph_format.space_after = Pt(after); return para

def table(rows, widths):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    b = OxmlElement('w:tblBorders')
    for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{s}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:color'), 'BFBFBF'); b.append(e)
    t._tbl.tblPr.append(b)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j); c.text = ''; r = c.paragraphs[0].add_run(v); r.bold = i == 0; r.font.size = Pt(10); c.width = Inches(widths[j])
            if i == 0:
                s = OxmlElement('w:shd'); s.set(qn('w:val'), 'clear'); s.set(qn('w:fill'), 'DEEAF6'); c._tc.get_or_add_tcPr().append(s)
    doc.add_paragraph()

p('DevOps End Term Examination', style='Title')
p('Cats vs Dogs on Kubernetes (Q1, Q2) and Name My Pet with Docker Compose (Q3)', size=13)
table([['Field', 'Details'], ['Name', 'Samuel Shine'], ['Roll Number', '2547149'], ['Subject', 'DevOps'],
       ['Programme', 'MCA, Christ University'], ['Date', '14 December 2026'],
       ['GitHub (Q1, Q2)', 'https://github.com/samuelshine/devops-ete'], ['Docker Hub (Q1, Q2)', 'https://hub.docker.com/r/samuelshine/cats-vs-dogs'],
       ['GitHub (Q3)', 'https://github.com/samuelshine/devops-ete-q3'], ['Docker Hub (Q3)', 'https://hub.docker.com/r/samuelshine/name-my-pet']], [1.6, 4.6])
p('Setup', style='Heading1')
for t in INTRO: p(t)

def flush_obs(q):
    if q not in OBSERVED: return
    p('Observed behaviour', style='Heading2')
    for t in OBSERVED[q]:
        assert len(t.split()) <= 12 and t.count('. ') == 0, t
        para = doc.add_paragraph(); para.add_run('•  ' + t)
        pf = para.paragraph_format; pf.space_after = Pt(2); pf.left_indent = Inches(0.3); pf.first_line_indent = Inches(-0.18)

label = None; count = 0; current = None
for it in CONTENT:
    if it[0] == 'h1':
        flush_obs(current); current = it[1]; p(it[1], style='Heading1')
    elif it[0] == 'q':
        label = it[1]; count = 0; p(f'{it[1]}  {it[2]}', style='Heading2')
    elif it[0] == 'p': p(it[1])
    elif it[0] == 'note':
        para = p('', after=8); r = para.add_run('Note: '); r.bold = True; r.font.color.rgb = RGBColor.from_string('7A3CFF')
        para.add_run(it[1])
    elif it[0] == 'shot':
        path = rendered[it[1]]; count += 1
        cap = p('', after=3); r = cap.add_run(f'Screenshot {label}-{chr(64 + count)}. '); r.bold = True
        cap.add_run(it[2]); cap.paragraph_format.keep_with_next = True
        w, h = Image.open(path).size; width = 6.2
        if h / w * width > 8.0: width = 8.0 * w / h
        para = doc.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.add_run().add_picture(path, width=Inches(width)); para.paragraph_format.space_after = Pt(12)

flush_obs(current)
out = os.path.join(ROOT, 'DevOps_ETE_Samuel_Shine.docx'); doc.save(out); print(out, len(rendered), 'screenshots')
