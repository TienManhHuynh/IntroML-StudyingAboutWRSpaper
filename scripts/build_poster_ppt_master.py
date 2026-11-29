"""Author the delegated one-page A2 poster sources for ppt-master.

Run --stage plan, then ppt-master validation/calibration, then --stage svg.
The PPTX is compiled by ppt-master, not by this script. Lab 2 remains pending.
"""
import argparse
import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT/'poster/poster_a2_20261128'
W, H = 1587.40157480315, 2245.03937007874
VB = f'0 0 {W} {H}'
NAVY, TEAL, AMBER = '#142B40', '#007F7B', '#B55B28'
INK, MUTED, LINE = '#22384A', '#506776', '#C9D6DC'
RUN = 'https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/'
PAPER = 'https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html'


def plan():
    """Save complete design/lock, chart provenance and scientific plot assets."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    for name in ('images','sources','notes','svg_output','validation'):
        (PROJECT/name).mkdir(parents=True,exist_ok=True)
    rows=json.loads((ROOT/'results/batch1/summary.json').read_text(encoding='utf-8'))
    noise=sorted([r for r in rows if r['suite']=='noise' and r['dataset']=='w8a' and r['learner']=='pac'],
                 key=lambda r:float(r['variant'].split('-')[1]))
    evidence=[{'noise':float(r['variant'].split('-')[1]),
               'base':r['baseline']['final_accuracy']['mean']*100,
               'wat':r['method']['final_accuracy']['mean']*100,
               'base_min':r['baseline']['final_accuracy']['min']*100,
               'base_max':r['baseline']['final_accuracy']['max']*100,
               'wat_min':r['method']['final_accuracy']['min']*100,
               'wat_max':r['method']['final_accuracy']['max']*100,
               'urls':r['wandb_urls']} for r in noise]
    (PROJECT/'sources/noise-evidence.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
    with (PROJECT/'sources/evidence-index.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.writer(f);wr.writerow(['noise_rate','run_url'])
        for r in evidence:
            for url in r['urls']:wr.writerow([r['noise'],url])
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':15,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(figsize=(8,3.2))
    xx=[r['noise']*100 for r in evidence]
    for key,color,label in [('base','#8293A2','PAC'),('wat',TEAL,'PAC-WRS')]:
        yy=[r[key] for r in evidence]
        ax.errorbar(xx,yy,yerr=[[r[key]-r[key+'_min'] for r in evidence],
                               [r[key+'_max']-r[key] for r in evidence]],
                    color=color,marker='o',linewidth=2.7,label=label,capsize=3)
        ax.annotate(f'{yy[-1]:.2f}%',(xx[-1],yy[-1]),xytext=(-5,10),textcoords='offset points',ha='right',color=color,weight='bold')
    ax.set(xlim=(-1,31),ylim=(50,104),xlabel='Train label noise (%)',ylabel='Test accuracy (%)')
    ax.set_xticks([0,5,10,20,30]);ax.legend(loc='lower left',frameon=False,ncol=2)
    ax.grid(axis='y',alpha=.16);fig.tight_layout()
    fig.savefig(PROJECT/'images/lab1-noise.png',dpi=300);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,2.9))
    kk=np.array([1,4,16,64,256])
    for d,col in [(20958,TEAL),(1000000,AMBER)]:
        yy=8*kk*d/1e9
        ax.plot(kk,yy,marker='o',color=col,linewidth=2.7,label=f'D = {d:,}')
    ax.set(xlabel='Reservoir capacity K (linear scale)',ylabel='Vector storage (GB)')
    ax.set_xticks([0,64,128,192,256]);ax.legend(loc='upper left',frameon=False)
    ax.set_ylim(bottom=0);ax.grid(axis='y',alpha=.16);fig.tight_layout()
    fig.savefig(PROJECT/'images/theory-memory.png',dpi=300);plt.close(fig)
    design=f'''<!-- ppt-master-schema: design-spec/v1 -->
# WAT A2 Poster - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | WAT A2 Poster |
| Canvas Format | Custom A2 Portrait 420×594 mm; exact physical size overrides integer CSS pixel preference |
| Page Count | 1 |
| Primary Language | vi-VN |
| Target Audience | Giảng viên Poster Workshop và sinh viên ML |
| Communication Intent | Giải thích strengths và phê bình WAT bằng lập luận gắn evidence có nguồn |
| Desired Audience Outcome | Phân biệt evidence Lab 1 với giả thuyết và benchmark Lab 2 đang chờ |
| Core Message / Ask / Action | WAT ổn định dự đoán nhưng có giới hạn phân phối và chi phí triển khai |
| Delivery Context | Poster A2 dọc, bảo vệ trực tiếp 5 phút |
| Artifact Afterlife | PPTX nộp sau khi thay evidence Lab 2 và QA; bản hiện tại là draft |
| Reading Mode | text |
| Content Strategy | Tóm lược paper và nguồn repo; không dùng số smoke thiếu W&B |
| Design Style | Editorial scientific, horizontal issue bands |
| AI Image Acquisition Path | not applicable |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Speaker Notes | enabled — sources and oral explanation |
| Custom Animations | disabled — print poster |
| Narration Audio | disabled — print poster |
| Created Date | 2026-11-28 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | A2 Portrait |
| Dimensions | {W} × {H} CSS px; 15120000 × 21384000 EMU |
| viewBox | `{VB}` |
| Margins | 64 px |
| Content Area | 64 to 1523 horizontally; 56 to 2193 vertically |

## III. Visual Theme

### Theme Style
- **Mode**: custom
- **Mode Behavior**: Claim, sourced evidence, two reasoned limitations, corresponding future directions, transparent readiness.
- **Visual style**: custom
- **Visual Style Behavior**: White field and navy masthead, teal evidence, amber uncertainty, wide horizontal bands with thin rules, native editable typography.
- **Theme**: Restrained scientific editorial
- **Tone**: Cẩn trọng, có điều kiện

### Color Scheme
| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | Page |
| Secondary background | #EEF5F5 | Evidence |
| Primary | {NAVY} | Headings |
| Accent | {TEAL} | Evidence |
| Secondary accent | {AMBER} | Pending status |
| Body text | {INK} | Body |
| Secondary text | {MUTED} | Notes |
| Divider | {LINE} | Rules |

## IV. Typography System
### Font Plan
| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | Bold humanist sans | Arial | Arial | sans-serif |
| Body | Plain sans | Arial | Arial | sans-serif |
- **Title stack**: Arial
- **Body stack**: Arial
### Font Size Hierarchy
| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 27 |
| Title | 72 |
| Subtitle | 34 |
| Section | 38 |
| Annotation | 22 |
| Footnote | 18 |
| Kicker | 20 |
| Formula | 32 |
| Display | 60 |

## V. Layout Principles
### Deck-wide Direction
- **Hierarchy direction**: Title then strengths, evidence, W1 and W2, limitations and sources.
- **Composition tendency**: Wide editorial bands with two balanced reading regions per issue.
- **Cross-page continuity**: One page.
- **Spacing posture**: Dense scientific poster with consistent paragraph spacing.
- **Spacing anchors**: page margin 64, block gap 24, column gutter 42, corner radius 0, body leading 38.

## VI. Icon Usage Specification
- **Primary bundled library**: none
| Icon Path | Suitable Scenarios |
| --- | --- |

## VIII. Image Resource List
| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lab1-noise.png | 2400x960 | 2.5 | Lab 1 evidence | Chart | Complete plot beside interpretation | no-crop | user | Existing | Derived from sources/noise-evidence.json by scientific plotting | embedded | evidence |
| theory-memory.png | 2100x870 | 2.414 | Analytical memory growth | Chart | Complete plot beside cost explanation | no-crop | user | Existing | Derived from 8KD bytes float64; not a measured benchmark | embedded | evidence |

## IX. Content Outline
### Part 1: Critical analysis and evidence
#### Slide 01 - WAT ổn định dự đoán và giới hạn triển khai
- **Audience move**: Hiểu cơ chế sang đánh giá ưu điểm và giới hạn, không nhầm bản nháp với Lab 2 hoàn tất.
- **Relationships**: Three strengths support WAT; stationary distribution limitation links to drift-aware selection; dense aggregation cost links to running-sum; Lab 1 evidence supports robustness to symmetric noise only.
- **Composition**: Masthead, three strengths in prose, empirical band, two issue bands and sources.
- **Title**: WAT: ổn định dự đoán, giới hạn triển khai
- **Core message**: Hiệu quả của reservoir phụ thuộc phân phối dữ liệu và chế độ vận hành.
- **Content**: Title and team; three strengths: no candidate-validation set, bounded memory in T, single predictor; mechanism loss/survival; Lab 1 W8A noise chart with mean five seeds; W1 stationary assumption/stale reservoir and future drift-aware weights with W1 pending; W2 8KD bytes and O(PKD) re-aggregation, theoretical memory plot, running-sum O(D) per query with extra state; full W2 5 seeds pending; draft status and citations.
- **Images**: lab1-noise.png and theory-memory.png shown complete. Memory chart is an analytical calculation, never labeled measured evidence.
- **Hyperlinks**: Paper {PAPER}; W&B sources represented in noise-evidence.json, first run per noise level visible and all runs in notes.

## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match SVG
- **Content**: Explain each evidence/limitation and distinguish draft from submission; include full 25-run URLs.
- **Total duration**: 5 minutes
- **Notes style**: Scientific oral explanation
- **Presentation purpose**: Explain strengths and conditional theoretical limitations without unsupported Lab 2 claims.
'''
    (PROJECT/'design_spec.md').write_text(design,encoding='utf-8')
    lock=f'''<!-- ppt-master-schema: spec-lock/v1 -->
# Execution Lock

## canvas
- viewBox: {VB}
- format: A2 Portrait

## communication
- primary_language: vi-VN
- audience: Giảng viên Poster Workshop
- objective: Đánh giá strengths và hai giới hạn WAT với evidence có nguồn và trạng thái rõ ràng.
- core_message: Reservoir ổn định dự đoán nhưng phụ thuộc phân phối và chi phí vận hành.
- consumption_mode: text

## mode
- mode: custom
- mode_behavior: Strengths, evidence, two limitations and matched future directions, transparent draft status.

## visual_style
- visual_style: custom
- visual_style_behavior: White editorial bands, navy masthead, teal evidence, amber uncertainty, native editable text.

## colors
- background: #FFFFFF
- secondary_bg: #EEF5F5
- primary: {NAVY}
- accent: {TEAL}
- secondary_accent: {AMBER}
- body: {INK}
- secondary_text: {MUTED}
- divider: {LINE}

## typography
- font_family: Arial
- title_family: Arial
- body_family: Arial
- body: 27
- title: 72
- subtitle: 34
- section: 38
- annotation: 22
- footnote: 18
- kicker: 20
- formula: 32
- display: 60

## icons
- library: none
- inventory: none

## page_rhythm
- P01: dense

## pptx_structure
- mode: flat

## images
- noise: images/lab1-noise.png | source=user | crop=no-crop
- memory: images/theory-memory.png | source=user | crop=no-crop

## forbidden
- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`
- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters
'''
    (PROJECT/'spec_lock.md').write_text(lock,encoding='utf-8')
    (PROJECT/'analysis/delegated-design.md').write_text('''# Delegated design decision
User on 2026-11-28: “hãy thiết kế đi”, following the request to delegate design.
Stage 1: Vietnamese, one exact 420×594 mm portrait A2, workshop 5 minutes, free design.
Three Stage-2 directions considered:
1. Editorial bands: continuous argument with evidence and paired theoretical issues.
2. Two-column journal: compact text plus figure column, less direct issue/evidence pairing.
3. Dark technical plate: high contrast but expensive to print and visually dense.
Selected 1 for source transparency, reading at A2 and editability.
Arial; navy/teal/amber; original scientific plots from repo data; notes enabled;
no animation/audio, continuous execution, brief spec, no refinement gate.
Physical A2 requires fractional CSS pixel viewBox, a user-size override of integer-pixel authoring preference.
No synthetic confirmation receipt is written. Lab 2 evidence remains pending;
poster is labeled a design draft, not a ready-to-submit empirical demonstration.
''',encoding='utf-8')


def svg():
    """Author complete editable typography and prepared figure placements, plus grounded notes."""
    out=[]
    def rect(x,y,w,h,fill):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')
    def text(x,y,lines,size=27,color=INK,bold=False,leading=38):
        if isinstance(lines,str):lines=[lines]
        out.append(f'<text x="{x}" y="{y}" font-family="Arial" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">')
        for i,line in enumerate(lines):
            out.append(f'<tspan x="{x}" y="{y+i*leading}">{html.escape(line)}</tspan>')
        out.append('</text>')
    def rule(y):out.append(f'<line x1="64" y1="{y}" x2="1523" y2="{y}" stroke="{LINE}" stroke-width="2"/>')
    def image(name,x,y,w,h):
        out.append(f'<image href="../images/{name}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/>')
    def link(label,url,x,y):
        out.append(f'<a href="{html.escape(url,quote=True)}"><text x="{x}" y="{y}" font-family="Arial" font-size="18" fill="{TEAL}" text-decoration="underline">{html.escape(label)}</text></a>')
    rect(0,0,W,H,'#FFFFFF');rect(0,0,W,358,NAVY)
    text(64,59,'NEURIPS 2024 / PHÊ BÌNH & THỰC NGHIỆM',20,'#77D7CB',True)
    text(64,149,['WAT: ổn định dự đoán,','giới hạn triển khai'],72,'#FFFFFF',True,84)
    text(66,281,'Weighted Reservoir Sampling cho học trực tuyến Passive–Aggressive',27,'#DAE7ED')
    text(66,327,'NHÓM 8 · Nguyên 24122044 · Tùng 24122056 · Tiến Mạnh 24122042',20,'#DAE7ED')
    rect(0,358,W,52,'#FCF0E4')
    text(64,392,'BẢN NHÁP THIẾT KẾ · Evidence Lab 1 có sẵn; Lab 2 chưa đủ điều kiện nộp.',22,AMBER,True)
    text(64,469,'Ba điểm mạnh có căn cứ',38,NAVY,True)
    for x,num,title,lines in [
        (64,'01','Không cần holdout chọn nghiệm',['Survival lấy ngay từ stream;','không chấm từng candidate','trên validation riêng. [1, §3]']),
        (566,'02','Bộ nhớ chặn theo độ dài T',['Giữ tối đa K vector thay vì','toàn bộ lịch sử. Chi phí vẫn','tăng theo K và D. [1, Alg. 1]']),
        (1068,'03','Một vector khi suy luận',['Averaging thành một predictor;','sau tổng hợp, dot-product','dense tốn O(D). [1, §3]'])]:
        text(x,514,num,22,TEAL,True);text(x,554,title,27,NAVY,True)
        text(x,600,lines,27,INK,False,37)
    rule(705)
    text(64,764,'Bằng chứng đã có: bền hơn trước nhiễu nhãn',38,NAVY,True)
    text(64,806,'LAB 1 · W8A · PAC-WRS K=64, Standard / Simple · mean 5 seeds (42–46)',22,MUTED)
    image('lab1-noise.png',54,832,960,384)
    text(1060,893,'96,45%',60,TEAL,True)
    text(1060,938,['PAC-WRS ở 30% noise','PAC baseline: 60,23%'],27,INK,False,38)
    text(1060,1046,['Nhiễu train đối xứng;','test giữ sạch. Kết quả này','chưa kiểm chứng drift.'],27,MUTED,False,38)
    evidence=json.loads((PROJECT/'sources/noise-evidence.json').read_text(encoding='utf-8'))
    text(64,1243,'[E] Nguồn W&B theo mức nhiễu (mỗi nhãn mở một run; đủ 25 URLs trong notes):',18,MUTED)
    for i,r in enumerate(evidence):link(f"{r['noise']*100:g}% noise",r['urls'][0],64+i*210,1274)
    rule(1308)
    text(64,1369,'W1  Phân phối thay đổi, survival có thể lỗi thời',38,NAVY,True)
    text(64,1419,['GIỚI HẠN LÝ THUYẾT [1, §3.2; §5]'],20,AMBER,True)
    text(64,1463,['Cận tổng quát hóa cần luồng i.i.d.','Một nghiệm sống lâu trong quá khứ','không bảo đảm phù hợp sau drift.','Không suy ra định lý đã sai.'],27,INK,False,38)
    text(835,1419,'KIỂM CHỨNG CẦN BỔ SUNG',20,AMBER,True)
    text(835,1463,['Abrupt / gradual drift; đo mức giảm','và thời gian hồi phục của accuracy.','Đối chứng: Base, WAT, EMA / Moving.','Evidence W1 chưa được bàn giao.'],27,INK,False,38)
    rect(64,1633,1459,67,'#EEF5F5')
    text(84,1675,'HƯỚNG 1  Time-decayed / drift-aware WRS: giảm ảnh hưởng nghiệm đã lỗi thời.',27,TEAL,True)
    rule(1733)
    text(64,1792,'W2  Bounded theo T chưa đủ để triển khai rẻ',38,NAVY,True)
    text(64,1842,'PHÂN TÍCH CHI PHÍ',20,AMBER,True)
    text(64,1885,['Dense float64: resident = 8KD bytes.','P lần tổng hợp lại tốn O(PKD),','cộng chi phí nhân với dữ liệu query.','Đây là chi phí cách hiện thực,','không phải cận dưới mọi WAT.'],27,INK,False,38)
    image('theory-memory.png',827,1815,700,290)
    text(835,2124,'Tính từ 8KD; GB thập phân. Không phải peak RAM đo.',18,MUTED)
    # Keep the second issue compact; directions and readiness live in the footer strip.
    rect(64,2149,1459,62,'#EEF5F5')
    text(84,2187,'HƯỚNG 2  Running-sum: đọc O(D), thêm state O(D); W2 full và W&B còn chờ.',22,TEAL,True)
    out.insert(0,f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="{VB}" data-pptx-page-role="content">')
    out.append('</svg>')
    # Leave space for print-safe footer: move last regions up during final composition below.
    svgtext='\n'.join(out)
    # Recover footer space by tightening the evidence band, without shrinking text.
    import re
    svgtext=svgtext.replace('height="384"','height="320"')
    def shift_y(match):
        key,value=match.group(1),float(match.group(2))
        return f'{key}="{value-70 if value >= 1243 else value:g}"'
    svgtext=re.sub(r'(y|y1|y2)="([0-9.]+)"',shift_y,svgtext)
    source_lines=[
        '[1] S. Wu, F. Lu, E. Raff, J. Holt, “Stabilizing Linear Passive-Aggressive Online Learning',
        'with Weighted Reservoir Sampling,” NeurIPS, 2024, §§3–5.  [E] W&B Lab 1: các liên kết theo noise ở trên.']
    footer=''.join(f'<text x="64" y="{2170+i*26}" font-family="Arial" font-size="18" fill="{MUTED}">{html.escape(line)}</text>' for i,line in enumerate(source_lines))
    svgtext=svgtext.replace('</svg>',footer+'</svg>')
    # Logical editable groups; page framing stays separate and static.
    import xml.etree.ElementTree as ET
    ns='http://www.w3.org/2000/svg'
    ET.register_namespace('',ns)
    root=ET.fromstring(svgtext)
    root.set('font-family','Arial')
    zones=[('masthead',64,30,1459,326),('status',64,365,1459,44),
           ('strengths',64,435,1459,255),('evidence',54,730,1485,492),
           ('issue-drift',64,1260,1459,370),('issue-scaling',64,1680,1463,460),
           ('references',64,2150,1459,75)]
    grouped={name:ET.Element(f'{{{ns}}}g',{'id':name,'data-pptx-bounds':f'{x} {y} {w} {h}'}) for name,x,y,w,h in zones}
    for index,child in enumerate(list(root)):
        if child.tag==f'{{{ns}}}rect':
            child.set('id',f'field-{index}')
            child.set('data-pptx-role','background' if index==0 else 'decoration')
            continue
        if child.tag==f'{{{ns}}}line':
            child.set('id',f'rule-{index}');child.set('data-pptx-role','decoration');continue
        element=child if child.tag!=f'{{{ns}}}a' else list(child)[0]
        y=float(element.get('y','0'))
        name=('masthead' if y<358 else 'status' if y<410 else 'strengths' if y<705
              else 'evidence' if y<1238 else 'issue-drift' if y<1663
              else 'issue-scaling' if y<2150 else 'references')
        root.remove(child);grouped[name].append(child)
    for name,*_ in zones:root.append(grouped[name])
    # Paper citation is clickable without changing its visible wording.
    footer_group=grouped['references']
    if footer_group.tag==f'{{{ns}}}g':
        node=list(footer_group)[0];footer_group.remove(node)
        anchor=ET.SubElement(footer_group,f'{{{ns}}}a',{'href':PAPER});anchor.append(node)
    svgtext=ET.tostring(root,encoding='unicode')
    specpath=PROJECT/'design_spec.md'
    spec=specpath.read_text(encoding='utf-8')
    spec=spec.replace('W&B sources represented in noise-evidence.json, first run per noise level visible and all runs in notes.',
                      '; '.join(r['urls'][0] for r in evidence)+'. All 25 run URLs in notes.')
    specpath.write_text(spec,encoding='utf-8')
    (PROJECT/'svg_output/01_poster.svg').write_text(svgtext,encoding='utf-8')
    notes='''# 01_poster
WAT giữ nhiều candidate để giảm phụ thuộc nghiệm cuối. Ba điểm mạnh có căn cứ
là lựa chọn candidate bằng survival không cần validation riêng, bộ nhớ bị chặn
theo độ dài stream khi K và D cố định, và khả năng gộp về một linear predictor.
Không đồng nhất điều này với việc tuning không dùng test, bộ nhớ nhỏ ở mọi D,
hoặc accuracy luôn tăng. Paper của Wu, Lu, Raff và Holt, NeurIPS 2024, Algorithm 1,
Sections 3, 3.2 và 5 là nguồn cho cơ chế, cận và giới hạn phân phối.

Biểu đồ Lab 1 lấy đúng mean của năm seeds 42–46 từ results/batch1/summary.json.
PAC-WRS đạt 96.4521 phần trăm ở 30 phần trăm nhiễu nhãn train đối xứng; baseline
60.2340 phần trăm. Tập test sạch, K=64 Standard/Simple. Kết quả không chứng minh
khả năng thích nghi concept drift. Các số liệu này thuộc Lab 1, không phải W1 mới.

W1 là lập luận về giới hạn i.i.d. và tính lỗi thời của survival, không khẳng định
định lý sai. Cần thực nghiệm abrupt/gradual drift và thời gian phục hồi. Hướng
giải quyết là decay hoặc phát hiện drift. Evidence W1 chưa có trong checkout.

W2 phân biệt resident bytes với peak process RAM. Đường cong bộ nhớ là phép tính
8KD bytes, không phải benchmark, không gồm learner, metadata hoặc mảng tạm.
Re-aggregation O(PKD) là giới hạn cách dùng implementation hiện tại. Running-sum
đổi chi phí query xuống O(D) bằng O(D) accumulator và công việc lúc insert/replace.
Full W2 cần seeds 42–46, K=1,4,16,64,256 và D/P sweep; không dùng số smoke local
thiếu W&B lên bản nộp. Bản hiện tại là draft, chưa đủ hai weaknesses có evidence.

Nguồn paper: '''+PAPER+'\n\nW&B evidence đầy đủ (25 runs):\n'+ '\n'.join(u for r in evidence for u in r['urls'])
    (PROJECT/'notes/total.md').write_text(notes,encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--stage',choices=['plan','svg'],required=True)
    a=p.parse_args();plan() if a.stage=='plan' else svg()
