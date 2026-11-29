"""Visual revision of the ppt-master poster; native diagrams, one compact evidence plot."""
import argparse
import html
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'poster/poster_a2_v2_20261128'
V1=ROOT/'poster/poster_a2_20261128'
W,H=1587.40157480315,2245.03937007874
N,T,A,I,M,L='#142B40','#007F7B','#B55B28','#22384A','#506776','#C9D6DC'
PAPER='https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html'


def plan():
    """Prepare the revised content contract, scientific asset and provenance."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for name in ['analysis','validation','sources','images','icons','templates','notes','svg_output','svg_final','exports']:
        (P/name).mkdir(parents=True,exist_ok=True)
    for src in (V1/'sources').glob('*'):
        if src.is_file():shutil.copyfile(src,P/'sources'/src.name)
    evidence=json.loads((V1/'sources/noise-evidence.json').read_text(encoding='utf-8'))[-1]
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':17,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False})
    fig,ax=plt.subplots(figsize=(8,2.8))
    for y,key,col,label in [(1,'base','#9AAAB6','PAC'),(0,'wat',T,'PAC-WRS')]:
        value=evidence[key]
        ax.barh(y,value,color=col,height=.4)
        ax.errorbar(value,y,xerr=[[value-evidence[key+'_min']],[evidence[key+'_max']-value]],fmt='none',ecolor=N,capsize=6)
        ax.text(value-2,y,f'{value:.2f}%',ha='right',va='center',color='white',fontweight='bold',fontsize=20)
    ax.set(xlim=(0,102),ylim=(-.65,1.65),yticks=[0,1],yticklabels=['PAC-WRS','PAC'],xlabel='Test accuracy (%)')
    ax.set_xticks([0,50,100]);ax.tick_params(axis='y',length=0);ax.grid(axis='x',alpha=.12)
    ax.set_axisbelow(True);fig.tight_layout();fig.savefig(P/'images/w8a-comparison.png',dpi=300);plt.close(fig)
    spec=(V1/'design_spec.md').read_text(encoding='utf-8')
    spec=spec.replace('WAT A2 Poster','WAT A2 Visual V2').replace('| Body | 27 |','| Body | 28 |')
    spec=spec.replace('| Section | 38 |','| Section | 36 |').replace('| Display | 60 |','| Display | 60 |')
    spec=spec.replace('Editorial scientific, horizontal issue bands','Diagram-led scientific editorial')
    spec=spec.replace('White field and navy masthead, teal evidence, amber uncertainty, wide horizontal bands with thin rules, native editable typography.',
                      'Native editable stream/reservoir diagram, old/new distribution schematic and full-scan/running-sum illustration; navy masthead, teal selected vectors, amber caveats; generous white field.')
    start=spec.index('## VIII.')
    spec=spec[:start]+f'''## VIII. Image Resource List
| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w8a-comparison.png | 2400x840 | 2.857 | Compact measured evidence | Chart | Full horizontal comparison beside qualifier | no-crop | user | Existing | Derived from sources/noise-evidence.json, 30% noise, mean and min/max of five trials | embedded | evidence |

## IX. Content Outline
### Part 1: Visual argument
#### Slide 01 - WAT chọn nghiệm bền và giới hạn triển khai
- **Audience move**: Hiểu cơ chế bằng hình trước, rồi phân biệt bằng chứng noise với hai hạn chế chưa có empirical demonstration.
- **Relationships**: order: stream to learner to reservoir to one predictor; link: snapshot before update to reservoir; membership: up to K snapshots in reservoir; contrast: old distribution versus shifted distribution with unchanged model; contrast: full reservoir scanning versus running sum, with a shift of cost to updates.
- **Composition**: Navy header; large editable mechanism illustration; compact Lab 1 evidence; illustrated W1 and W2 with matching directions; short citations.
- **Title**: WAT: chọn nghiệm bền, hiểu giới hạn triển khai
- **Core message**: Reservoir stabilizes prediction but survival can become stale and aggregation has deployment costs.
- **Content**: Three evidenced strengths from paper: no separate candidate holdout, at most K snapshots for fixed dimension, one linear predictor after aggregation. Survivor snapshots offered before base update, probability favors longer survival. Lab 1 W8A PAC vs WRS K=64 standard/simple at 30% symmetric train noise, clean test, mean 5 seeds 42–46 and min/max; 60.23% vs 96.45%. W1 i.i.d. limitation and stale reservoir diagram, explicitly conceptual not measured; direction drift-aware/time decay, evidence W1 pending. W2 resident O(KD), repeated aggregation O(PKD), running-sum O(D) read with O(D) extra state and work at updates; Simple Average scope; full online W2 pending. Draft label; paper citations and W&B traceability.
- **Images**: w8a-comparison.png completely shown, no crop. Remaining illustrations are qualitative editable native objects, not sampled data.
- **Hyperlinks**: {PAPER}; {'; '.join(evidence['urls'])}

## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match SVG
- **Content**: Explain all diagrams, limits and exact evidence sources; include five W&B runs for mean.
- **Total duration**: 5 minutes
- **Notes style**: Scientific oral explanation
- **Presentation purpose**: Explain method and critique with limited, sourced figures.
'''
    (P/'design_spec.md').write_text(spec,encoding='utf-8')
    lock=(V1/'spec_lock.md').read_text(encoding='utf-8')
    lock=lock.replace('- body: 27','- body: 28').replace('- section: 38','- section: 36')
    lock=lock.replace('White editorial bands, navy masthead, teal evidence, amber uncertainty, native editable text.',
                      'Illustration-led editorial, native stream and reservoir, drift contrast and running-sum schematic; navy, teal and amber.')
    a=lock.index('## images');b=lock.index('## forbidden')
    lock=lock[:a]+'''## images
- evidence: images/w8a-comparison.png | source=user | crop=no-crop

'''+lock[b:]
    (P/'spec_lock.md').write_text(lock,encoding='utf-8')
    (P/'analysis/revision.md').write_text('User requests visual V2 with fewer figures. Same one-page A2 brief and delegated design. Keep V1 intact. Draw qualitative mechanism/drift/cost illustrations as editable native shapes. Only two displayed empirical endpoints, one measured chart, mean/minmax and five traceable runs. Other visuals are explanatory, not empirical data.',encoding='utf-8')


def svg():
    """Author native qualitative diagrams, annotations, measured figure and notes."""
    o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Arial" data-pptx-page-role="content">',
       f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><polygon points="0,0 10,5 0,10" fill="{N}"/></marker></defs>']
    def group(id,x,y,w,h):o.append(f'<g id="{id}" data-pptx-bounds="{x} {y} {w} {h}">')
    def end():o.append('</g>')
    def rect(x,y,w,h,fill='#FFFFFF',stroke=None,rx=0):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="2"' if stroke else '')+'/>')
    def text(x,y,lines,size=28,color=I,bold=False,leading=39):
        if isinstance(lines,str):lines=[lines]
        o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">')
        for i,line in enumerate(lines):o.append(f'<tspan x="{x}" y="{y+i*leading}">{html.escape(line)}</tspan>')
        o.append('</text>')
    def line(x1,y1,x2,y2,color=L,width=2,arrow=False,dash=False):
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"'+(' marker-end="url(#arrow)"' if arrow else '')+(' stroke-dasharray="8,7"' if dash else '')+'/>')
    def dot(x,y,color,r=10):o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
    def vector(x,y,label,fill,stroke=T,w=240):
        rect(x,y,w,48,fill,stroke,8);text(x+16,y+33,label,28,stroke,True)
        for j in range(4):rect(x+w-90+j*18,y+15,11,18,stroke)
    def rule(y):o.append(f'<line id="divider-{y}" data-pptx-role="decoration" x1="64" y1="{y}" x2="1523" y2="{y}" stroke="{L}" stroke-width="2"/>')
    def link(label,url,x,y):o.append(f'<a href="{html.escape(url,quote=True)}"><text x="{x}" y="{y}" font-size="18" fill="{T}" text-decoration="underline">{html.escape(label)}</text></a>')
    o.append(f'<rect id="background" data-pptx-role="background" width="{W}" height="{H}" fill="#FFFFFF"/>')
    o.append(f'<rect id="masthead-field" data-pptx-role="decoration" width="{W}" height="302" fill="{N}"/>')
    group('header',64,28,1459,267)
    text(64,56,'NHÓM 8 / NEURIPS 2024 / CRITICAL ANALYSIS',20,'#77D7CB',True)
    text(64,145,['WAT: chọn nghiệm bền,','hiểu giới hạn triển khai'],72,'#FFFFFF',True,82)
    text(67,278,'Nguyên 24122044 · Tùng 24122056 · Tiến Mạnh 24122042',20,'#DAE7ED');end()
    group('draft',64,318,1459,38)
    text(64,344,'BẢN NHÁP · Lab 1 có bằng chứng; W1/W2 Lab 2 còn chờ kiểm chứng đầy đủ.',22,A,True);end()
    rule(379)
    group('mechanism',64,402,1459,433)
    text(64,439,'Một luồng học. Một reservoir. Một vector dự đoán.',36,N,True)
    text(81,500,'Dữ liệu đến từng mẫu',22,M)
    for row in range(3):
        for col in range(5):dot(90+col*34,547+row*35,T if (row+col)%3 else '#9CAFB9',9)
    line(262,582,338,582,N,3,True)
    rect(360,527,242,127,'#EEF5F5',T,12)
    text(395,577,['PAC / FSOL','w hiện tại'],28,N,True,42)
    line(607,582,748,582,N,3,True)
    text(623,539,'Snapshot',22,T,True)
    rect(778,490,330,228,'#F4F8FA',N,12)
    text(797,526,'Reservoir: tối đa K',28,N,True)
    vector(800,548,'w₁','#E0F2EE',w=280)
    vector(800,605,'w₂','#EDF3F6',M,w=280)
    vector(800,662,'w₃','#E0F2EE',w=280)
    line(1120,582,1217,582,N,3,True)
    rect(1246,528,226,130,'#DDF0EC',T,12)
    text(1281,577,['w_WRS','đã tổng hợp'],28,T,True,42)
    # Leaders label the actual snapshot edge and reservoir content.
    line(683,596,683,724,M,2)
    text(438,759,'Lưu nghiệm cũ trước cập nhật',22,M)
    line(950,718,950,743,M,2)
    text(856,774,'Survival dài: ưu tiên lấy mẫu',22,T)
    text(81,819,'Không holdout chọn nghiệm',22,N,True)
    text(625,819,'Bộ nhớ chặn theo T',22,N,True)
    text(1130,819,'Một predictor cuối',22,N,True);end()
    rule(861)
    group('evidence',64,882,1459,387)
    text(64,923,'Bằng chứng Lab 1: giữ accuracy khi nhãn train nhiễu',36,N,True)
    text(64,968,'W8A · 30% noise · test sạch · K=64 · Standard / Simple',22,M)
    o.append('<image href="../images/w8a-comparison.png" x="64" y="990" width="920" height="260" preserveAspectRatio="xMidYMid meet"/>')
    text(1050,1032,'5 seeds, mean + min/max',22,T,True)
    text(1050,1084,['Bằng chứng về noise,','chưa phải bằng chứng','thích nghi concept drift.'],28,I,False,39)
    e=json.loads((V1/'sources/noise-evidence.json').read_text(encoding='utf-8'))[-1]
    text(1050,1212,'W&B [E]:',18,M)
    for j,url in enumerate(e['urls']):link(str(42+j),url,1150+j*65,1212)
    end();rule(1296)
    group('drift',64,1320,1459,414)
    text(64,1362,'W1  Khi phân phối đổi, nghiệm cũ có thể lỗi thời',36,N,True)
    text(81,1420,'TRƯỚC DRIFT',20,T,True);text(443,1420,'SAU DRIFT',20,A,True)
    # Qualitative point distributions, not data from a measured run.
    for xbase,swap in [(110,False),(480,True)]:
        for dx,dy in [(0,0),(35,16),(62,-7),(26,55),(80,40)]:
            dot(xbase+dx,1470+dy,A if swap else T,11)
            dot(xbase+125+dx,1500+dy,T if swap else A,11)
        line(xbase+115,1445,xbase+115,1575,M,2,dash=True)
    line(356,1510,420,1510,N,3,True)
    text(85,1618,'Cùng model, môi trường đã khác.',22,M)
    text(835,1434,['Cận lý thuyết cần luồng i.i.d. [1]','Survival phản ánh lịch sử, không','bảo đảm chất lượng sau drift.'],28,I,False,39)
    text(835,1581,['Hướng 1: time-decay / drift-aware WRS.','W1 abrupt/gradual: chưa có evidence.'],22,T,True,34)
    text(81,1688,'Hình minh họa lập luận; vị trí điểm không phải dữ liệu thực nghiệm.',18,M);end()
    rule(1756)
    group('scaling',64,1780,1459,344)
    text(64,1823,'W2  Tổng hợp thường xuyên làm lộ chi phí reservoir',36,N,True)
    text(81,1880,'QUÉT LẠI RESERVOIR',20,M,True)
    for k in range(3):vector(92+k*8,1910+k*37,'w','#F3F6F8',M,w=218)
    line(337,1980,400,1980,N,3,True)
    rect(420,1933,145,90,'#EEF5F5',T,8);text(441,1987,'gộp',28,T,True)
    text(88,2090,'O(KD) / lần đọc',22,M)
    text(647,1880,'RUNNING-SUM',20,T,True)
    vector(665,1938,'sum','#E0F2EE',T,w=240)
    text(647,2053,['Duy trì tổng khi thay nghiệm.','Đọc O(D), thêm state O(D).'],22,T,False,34)
    text(1031,1888,['RAM resident: O(KD).','P lần quét: O(PKD).'],28,I,True,43)
    text(1031,2015,['P: số lần tổng hợp.','Chi phí code; không phải','cận dưới mọi WAT.','W2 full online còn chờ.'],22,M,False,32)
    end();rule(2140)
    group('sources',64,2160,1459,70)
    link('[1] Wu et al., NeurIPS 2024, Algorithm 1, §§3–5.',PAPER,64,2185)
    text(64,2217,'[E] Mean 5 trials (42–46), W&B links ở trên. Sơ đồ là minh họa; không suy ra định lý sai.',18,M);end()
    o.append('</svg>')
    (P/'svg_output/01_visual_poster.svg').write_text('\n'.join(o),encoding='utf-8')
    notes='''# 01_visual_poster
Sơ đồ đầu trang cho thấy WAT nhận mẫu từ stream, dùng PAC hoặc FSOL và xét
lưu snapshot trước bước cập nhật Aggressive. Reservoir giữ tối đa K nghiệm,
ưu tiên sampling candidate có survival dài hơn, không chọn chắc chắn nghiệm
sống lâu nhất. Survival tăng khi hinge loss bằng không, nghĩa là đúng và đủ
margin. Ba vector trong hình chỉ minh họa cách lưu; không phải K cố định bằng ba.
Ba điểm mạnh có căn cứ từ Algorithm 1 và Section 3 là không cần holdout riêng
để chấm candidate, bộ nhớ chặn theo T khi K/D cố định và một predictor sau gộp.

Biểu đồ duy nhất dùng Lab 1 W8A PAC ở 30% nhiễu train đối xứng, test sạch,
Standard/Simple, K=64. Mean năm seeds 42–46 cho PAC 60.23% và WRS 96.45%; error
bars min/max của năm trials. Nó hỗ trợ lập luận noise robustness trong cấu hình
này, không chứng minh thích nghi drift hoặc luôn tăng accuracy trên mọi dataset.

W1 minh họa hai tập điểm với model cũ giữ nguyên; đây là sơ đồ lập luận chứ không
phải dữ liệu W1 đo được. Risk bounds giả định i.i.d.; candidate sống lâu trong
quá khứ có thể không phù hợp môi trường mới. Không phải phản ví dụ cho định lý
trong giả định của nó. Hướng tương ứng là time-decayed hoặc drift-aware WRS.
Thực nghiệm abrupt/gradual drift chưa được bàn giao trong repo.

W2 minh họa gộp lại nhiều vector so với duy trì tổng tại insert/replace. Dense
reservoir O(KD) không có nghĩa rẻ ở mọi D. P là số lần tổng hợp, nên O(PKD) là
chi phí aggregate lại trong implementation hiện tại, ngoài dot-products. Đọc
running-sum O(D) cần thêm state O(D) và công việc lúc cập nhật. Bản code đối chứng
hiện hỗ trợ Simple Average, không quảng cáo Weighted Average chưa hỗ trợ. W2
full online còn chờ, không dùng smoke thiếu W&B làm evidence nộp. Bản poster
này là nháp thiết kế, chưa đạt hai weakness được chứng minh cả lý thuyết và thực nghiệm.

Paper: '''+PAPER+'\n\nNăm W&B runs cho kết quả mean:\n'+'\n'.join(e['urls'])
    (P/'notes/total.md').write_text(notes,encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--stage',choices=['plan','svg'],required=True)
    a=p.parse_args();plan() if a.stage=='plan' else svg()
