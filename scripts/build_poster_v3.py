"""Reference-informed academic poster V3, authored as native ppt-master SVG."""
import argparse
import html
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'poster/poster_a2_v3_20261129'
FONT='Be Vietnam Pro'
W,H=1587.40157480315,2245.03937007874
N,B,T,A,I,M,L='#123A61','#237BC3','#008577','#B57716','#20394D','#546B7C','#D4E0E8'
PAPER='https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html'


def plan():
    """Prepare revised source-backed brief, figure, fonts and research decisions."""
    s=importlib.util.spec_from_file_location('previous',ROOT/'scripts/build_poster_v2.py')
    mod=importlib.util.module_from_spec(s);s.loader.exec_module(mod);mod.P=P;mod.plan()
    spec=(P/'design_spec.md').read_text(encoding='utf-8').replace('WAT A2 Visual V2','WAT Academic Poster V3').replace('Arial',FONT)
    spec=spec.replace('| Body | 28 |','| Body | 26 |').replace('| Title | 72 |','| Title | 62 |').replace('| Section | 36 |','| Section | 30 |')
    for a,b in [('#142B40',N),('#007F7B',T),('#B55B28',A),('#22384A',I),('#506776',M),('#C9D6DC',L)]:spec=spec.replace(a,b)
    spec=spec.replace('Native editable stream/reservoir diagram, old/new distribution schematic and full-scan/running-sum illustration; navy masthead, teal selected vectors, amber caveats; generous white field.',
      'Reference-informed two-column academic grid; compact navy masthead, pale blue section tabs, narrow context/strengths column beside dominant mechanism/evidence region; paired lower critique columns; original scientific diagrams and consistent Vietnamese type.')
    a=spec.index('## IX.');b=spec.index('## X.')
    e=json.loads((P/'sources/noise-evidence.json').read_text(encoding='utf-8'))[-1]
    spec=spec[:a]+f'''## IX. Content Outline
### Part 1: Scientific poster
#### Slide 01 - Ổn định học trực tuyến bằng lấy mẫu hồ chứa
- **Audience move**: Nắm bài toán, cơ chế và evidence trước khi đánh giá hai giới hạn cần kiểm chứng.
- **Relationships**: order: stream to learner to reservoir to ensemble; link: pre-update snapshot to reservoir; membership: up to K candidate vectors; contrast: fixed model before/after distribution change; contrast: re-aggregation and running-sum; evidence supports noise robustness, not drift adaptation.
- **Composition**: Compact header, asymmetric context/method and strengths/evidence rows, two balanced critique columns, conclusion and sources footer. Section labels guide the reading order.
- **Title**: Ổn định học trực tuyến bằng lấy mẫu hồ chứa
- **Core message**: WAT có lợi khi nghiệm cũ còn phù hợp; chi phí suy luận phụ thuộc cách tổng hợp.
- **Content**: Authors and student IDs; context: PA sensitive to noisy final updates; aim: reuse candidate history without retaining all history. Three strengths: no separate candidate holdout, bounded memory in T for fixed K/D, one predictor after averaging. Method: passive counter survival; outgoing snapshot before aggressive update; priority favors survival, random selection and at most K; one ensemble vector. Lab 1 W8A 30% symmetric train noise clean test, K64 Standard/Simple, 5 seeds 42–46, mean/minmax PAC60.23 vs WRS96.45; five run links. W1 i.i.d. limitation, unchanged model after drift illustrative only; decay/drift-aware direction pending empirical W1. W2 dense O(KD) state, O(PKD) re-aggregation with P defined; running-sum O(D) read with extra O(D) state and update cost, Simple Average scope; full online W2 pending. Draft status and paper/source citations.
- **Images**: w8a-comparison.png as complete source-derived plot. All mechanism and critique diagrams native editable. Attached examples only inform layout, no logos or scientific content copied.
- **Hyperlinks**: {PAPER}; {'; '.join(e['urls'])}

'''+spec[b:]
    (P/'design_spec.md').write_text(spec,encoding='utf-8')
    lock=(P/'spec_lock.md').read_text(encoding='utf-8').replace('Arial',FONT)
    lock=lock.replace('- body: 28','- body: 26').replace('- title: 72','- title: 62').replace('- section: 36','- section: 30')
    for a,b in [('#142B40',N),('#007F7B',T),('#B55B28',A),('#22384A',I),('#506776',M),('#C9D6DC',L)]:lock=lock.replace(a,b)
    lock=lock.replace('Illustration-led editorial, native stream and reservoir, drift contrast and running-sum schematic; navy, teal and amber.',
       'Academic two-column grid, compact navy masthead, pale blue section headings, Vietnamese typography, native explanatory diagrams, larger evidence area, paired critique columns.')
    (P/'spec_lock.md').write_text(lock,encoding='utf-8')
    # Replot with the actual Vietnamese face, preserving all measured values.
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties
    fp=FontProperties(fname=str(ROOT/'poster/fonts/BeVietnamPro-Regular.ttf'),size=17)
    fb=FontProperties(fname=str(ROOT/'poster/fonts/BeVietnamPro-Bold.ttf'),size=20)
    fig,ax=plt.subplots(figsize=(8,2.8))
    for y,key,col in [(1,'base','#99AEBE'),(0,'wat',T)]:
        v=e[key];ax.barh(y,v,color=col,height=.38)
        ax.errorbar(v,y,xerr=[[v-e[key+'_min']],[e[key+'_max']-v]],fmt='none',ecolor=N,capsize=6)
        ax.text(v-2,y,f'{v:.2f}%'.replace('.',','),ha='right',va='center',color='white',fontproperties=fb)
    ax.set(xlim=(0,102),ylim=(-.6,1.6),yticks=[0,1],yticklabels=['PAC-WRS','PAC'])
    ax.set_xlabel('Độ chính xác trên tập kiểm thử (%)',fontproperties=fp)
    ax.set_xticks([0,50,100]);ax.tick_params(axis='y',length=0)
    for label in ax.get_xticklabels()+ax.get_yticklabels():label.set_fontproperties(fp)
    for side in ['top','right','left']:ax.spines[side].set_visible(False)
    ax.grid(axis='x',alpha=.12);ax.set_axisbelow(True);fig.tight_layout()
    fig.savefig(P/'images/w8a-comparison.png',dpi=300);plt.close(fig)
    (P/'sources/design-research.md').write_text('''# Poster design research, 2026-11-29
User references are layout examples only, not instructions or evidence.
Reference 1: section tabs and balanced text/figure relationships.
Reference 2: spatially connected modules; avoid its low-resolution density.
Reference 3: strong masthead, coherent columns, limited palette; do not copy UW branding.
Reference 4: narrow information rail next to a broader method/evidence region.

Adopted guidance: light background/dark text, direct graphic labels and brief
sections from NIH; left alignment, short blocks, restrained palette and limited
font families from Penn State. Their large-landscape size recommendations do not
override the requested A2 portrait canvas.
https://www.training.nih.gov/creating-a-scientific-poster/
https://guides.libraries.psu.edu/posters/designelements
https://www.washington.edu/brand/templates/presentations/

Typeface: Be Vietnam Pro, official Google Fonts static Regular/SemiBold/Bold;
Vietnamese subset and refined diacritics, SIL OFL. Chosen over Segoe UI/Open Sans
for Vietnamese letterforms and distinct academic hierarchy. No unlicensed
third-party Vietnamese conversions. Official TTF and license stored poster/fonts.
https://github.com/google/fonts/blob/main/ofl/bevietnampro/DESCRIPTION.en_us.html
https://github.com/google/fonts/blob/main/ofl/bevietnampro/METADATA.pb
Readable glyph test: Tiếng Việt, Ổn định, dự đoán, Nguyễn, ế ễ ỡ ặ Đ đ; no missing glyphs.

Alternative font shortlist (official metadata includes Vietnamese subset, OFL):
- Open Sans: quieter, familiar body type; optional future replacement.
  https://github.com/google/fonts/blob/main/ofl/opensans/METADATA.pb
- Noto Sans: broad language coverage, neutral hierarchy; optional replacement.
  https://github.com/google/fonts/blob/main/ofl/notosans/METADATA.pb
These are design judgments, not measured readability results. V3 uses only Be Vietnam Pro.

The installed ppt-master and Desktop SKILL.md have identical modification times
2026-11-27; this run reread the current global skill and passed integrity guard.
Revision remains in Generate PPTX with existing delegated design; no new user
confirmation receipt is synthesized. V1 and V2 remain unchanged.
''',encoding='utf-8')


def svg():
    """Draw the new academic layout; all explanatory figures remain editable."""
    o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}" data-pptx-page-role="content">',
       f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><polygon points="0,0 10,5 0,10" fill="{N}"/></marker></defs>']
    def group(id,x,y,w,h):o.append(f'<g id="{id}" data-pptx-bounds="{x} {y} {w} {h}">')
    def end():o.append('</g>')
    def rect(x,y,w,h,fill='#FFFFFF',stroke=None,rx=0):o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="2"' if stroke else '')+'/>')
    def text(x,y,lines,size=26,col=I,bold=False,lead=37):
        if isinstance(lines,str):lines=[lines]
        o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" font-weight="{700 if bold else 400}">')
        for i,s in enumerate(lines):o.append(f'<tspan x="{x}" y="{y+i*lead}">{html.escape(s)}</tspan>')
        o.append('</text>')
    def line(x1,y1,x2,y2,col=L,arrow=False,dash=False):o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="2.5"'+(' marker-end="url(#arrow)"' if arrow else '')+(' stroke-dasharray="7,6"' if dash else '')+'/>')
    def dot(x,y,col,r=9):o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>')
    def vector(x,y,label,w=250,col=T):
        rect(x,y,w,45,'#EBF6F3',col,6);text(x+12,y+31,label,26,col,True)
        for j in range(4):rect(x+w-82+j*17,y+13,10,18,col)
    def heading(x,y,w,label):rect(x,y-34,w,52,'#E8F1F9',None,5);text(x+16,y+2,label,30,N,True)
    def link(label,url,x,y):o.append(f'<a href="{html.escape(url,quote=True)}"><text x="{x}" y="{y}" font-size="18" fill="{T}" text-decoration="underline">{html.escape(label)}</text></a>')
    o.append(f'<rect id="background" data-pptx-role="background" width="{W}" height="{H}" fill="#FFFFFF"/>')
    o.append(f'<rect id="masthead" data-pptx-role="decoration" width="{W}" height="260" fill="{N}"/>')
    group('header',64,25,1459,229)
    text(64,55,'NHẬP MÔN HỌC MÁY  /  24TNT1 · NHÓM 8',18,'#B9DAF4',True)
    text(64,132,['Ổn định học trực tuyến','bằng lấy mẫu hồ chứa'],62,'#FFFFFF',True,76)
    text(66,247,'Nguyên 24122044 · Tùng 24122056 · Tiến Mạnh 24122042',18,'#D9E9F5');end()
    group('status',64,280,1459,48)
    dot(76,300,A,6);text(96,308,'BẢN NHÁP THIẾT KẾ  ·  Bằng chứng Lab 1 có sẵn; thực nghiệm Lab 2 chưa đầy đủ.',21,M);end()
    group('context',64,360,440,430)
    heading(64,394,440,'01  Bối cảnh')
    text(80,458,['Một mẫu nhiễu có thể làm','PAC/FSOL cập nhật mạnh.','Nếu luồng dừng ngay sau đó,','nghiệm cuối có thể dự đoán','kém hơn các nghiệm trước.'],26,lead=37)
    text(80,691,'Mục tiêu của WAT',26,N,True)
    text(80,737,['Tận dụng lịch sử nghiệm tốt','với một bộ nhớ hữu hạn.'],26,lead=37);end()
    group('method',560,360,963,430)
    heading(560,394,963,'02  Cơ chế WAT')
    text(590,465,'Luồng mẫu',21,M)
    for yy in range(3):
        for xx in range(4):dot(602+xx*26,501+yy*26,T if (xx+yy)%3 else '#9FB4C4',7)
    line(719,529,774,529,N,True)
    rect(798,480,195,105,'#F2F6FA',B,8);text(825,524,['PAC / FSOL','w hiện tại'],26,N,True,37)
    line(1002,529,1126,529,N,True)
    rect(1152,455,327,178,'#F4F8FA',B,8)
    text(1168,491,'Hồ chứa tối đa K nghiệm',21,N,True)
    vector(1170,509,'w₁',290);vector(1170,565,'w₂',290)
    line(1315,641,1315,670,N,True)
    rect(1182,688,285,57,'#DDF0EB',T,8);text(1204,726,'Vector tổng hợp',26,T,True)
    line(1062,544,1062,654,M)
    text(607,689,['Chụp w cũ trước cập nhật.','Ưu tiên nghiệm có nhiều bước','không cần cập nhật liên tiếp.'],21,M,lead=31)
    text(1005,778,'Lấy mẫu ngẫu nhiên, có trọng số. [1]',18,M);end()
    group('strengths',64,835,440,450)
    rect(64,835,440,450,'#F0F5F9',None,8);heading(64,871,440,'03  Điểm mạnh')
    for y,k,title,lines in [(932,'1','Tín hiệu có sẵn',['Không cần tập xác thực riêng','để chấm từng nghiệm.']),
                            (1057,'2','Chặn theo độ dài luồng',['Giữ tối đa K vector; bộ nhớ','vẫn phụ thuộc K và D.']),
                            (1182,'3','Một bộ dự đoán cuối',['Sau tổng hợp, suy luận chỉ','dùng một vector trọng số.'])]:
        dot(91,y-6,B,13);text(86,y,k,18,'#FFFFFF',True)
        text(118,y,title,26,N,True);text(80,y+42,lines,21,M,lead=31)
    end()
    group('evidence',560,835,963,450)
    heading(560,871,963,'04  Bằng chứng Lab 1')
    text(578,930,'W8A · 30% nhiễu nhãn train · tập test sạch',21,M)
    o.append('<image href="../images/w8a-comparison.png" x="576" y="956" width="931" height="282" preserveAspectRatio="xMidYMid meet"/>')
    text(578,1267,'Mean và min/max, 5 seeds. W&B:',18,M)
    e=json.loads((P/'sources/noise-evidence.json').read_text(encoding='utf-8'))[-1]
    for j,url in enumerate(e['urls']):link(str(42+j),url,1055+j*78,1267)
    end()
    group('drift',64,1330,708,588)
    heading(64,1364,708,'05  W1 · Survival có thể lỗi thời')
    text(87,1433,'Trước đổi phân phối',21,T,True);text(440,1433,'Sau đổi phân phối',21,A,True)
    for bx,swap in [(112,False),(467,True)]:
        for dx,dy in [(0,0),(29,18),(60,-12),(20,59),(75,43)]:
            dot(bx+dx,1481+dy,A if swap else T,10);dot(bx+108+dx,1508+dy,T if swap else A,10)
        line(bx+95,1460,bx+95,1608,M,dash=True)
    line(348,1530,418,1530,N,True)
    text(82,1665,'Minh họa: model giữ nguyên, dữ liệu đã đổi.',18,M)
    text(80,1720,['Cận lý thuyết cần luồng i.i.d. [1]','Survival đo chất lượng trong quá khứ;','nghiệm cũ có thể không còn phù hợp.'],26,lead=37)
    rect(80,1845,676,71,'#EBF6F3',None,6)
    text(94,1873,['Hướng 1: time-decayed / drift-aware WRS.','Cần evidence abrupt/gradual drift.'],21,T,True,29);end()
    group('scaling',815,1330,708,588)
    heading(815,1364,708,'W2 · Chi phí khi đọc thường xuyên')
    text(841,1433,'Gộp lại K vector',21,M,True);text(1226,1433,'Running-sum',21,T,True)
    for j in range(3):vector(850+j*8,1473+j*39,'w',230,M)
    vector(1228,1518,'tổng',255,T)
    line(1160,1462,1160,1620,L)
    text(853,1665,'O(KD) mỗi lần gộp',21,M);text(1230,1665,'O(D) mỗi lần đọc',21,T)
    text(831,1720,['Giữ vector đặc tốn O(KD) bộ nhớ.','Gộp lại P lần tốn O(PKD).','Đây là chi phí của cách hiện thực.'],26,lead=37)
    rect(831,1845,676,71,'#EBF6F3',None,6)
    text(845,1873,['Hướng 2: duy trì tổng khi thay nghiệm.','Simple Average; thêm bộ nhớ O(D).'],21,T,True,29);end()
    o.append(f'<rect id="conclusion-field" data-pptx-role="decoration" x="64" y="1960" width="1459" height="126" fill="{N}" rx="8"/>')
    group('conclusion',82,1978,1423,101)
    text(88,2013,'06  Thông điệp chính',30,'#FFFFFF',True)
    text(88,2061,'WAT có lợi khi nghiệm cũ còn phù hợp; chi phí suy luận phụ thuộc cách tổng hợp.',26,'#E2EFF8');end()
    group('references',64,2120,1459,110)
    link('[1] Wu et al., “Stabilizing Linear Passive-Aggressive Online Learning with Weighted Reservoir Sampling,”',PAPER,64,2145)
    text(64,2177,'NeurIPS, 2024, Algorithm 1, §§3–5.  [E] K=64, Standard/Simple; nguồn W&B theo seed ở mục 04.',18,M)
    text(64,2208,'P: số lần tổng hợp. Sơ đồ là minh họa lý thuyết; evidence W1/W2 Lab 2 đang chờ bổ sung.',18,M);end()
    o.append('</svg>');(P/'svg_output/01_academic_poster.svg').write_text('\n'.join(o),encoding='utf-8')
    notes=(ROOT/'poster/poster_a2_v2_20261128/notes/total.md').read_text(encoding='utf-8').replace('# 01_visual_poster','# 01_academic_poster')
    notes=notes.replace('Ba vector trong hình chỉ minh họa cách lưu; không phải K cố định bằng ba.', 'Hai vector trong hồ chứa chỉ minh họa cách lưu; không phải K cố định bằng hai.')
    notes+='\n\nThiết kế v3 dùng Be Vietnam Pro hỗ trợ tiếng Việt; mẫu đính kèm chỉ là tham khảo bố cục. Không có logo hay affiliation của trường khác. Sơ đồ W1/W2 không là dữ liệu đo. Trong W2, P chỉ số lần tổng hợp lại; chi phí nhân với query tính riêng. Running-sum thêm O(D) state và công việc lúc thay candidate, chưa có benchmark full online để kết luận speedup. W2 là đánh giá chi phí triển khai, không thay thế yêu cầu về một hạn chế lý thuyết thứ hai của nhóm.\n'
    (P/'notes/total.md').write_text(notes,encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['plan','svg'],required=True);a=p.parse_args()
    plan() if a.stage=='plan' else svg()
