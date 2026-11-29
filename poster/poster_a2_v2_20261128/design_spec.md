<!-- ppt-master-schema: design-spec/v1 -->
# WAT A2 Visual V2 - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | WAT A2 Visual V2 |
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
| Design Style | Diagram-led scientific editorial |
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
| Dimensions | 1587.40157480315 × 2245.03937007874 CSS px; 15120000 × 21384000 EMU |
| viewBox | `0 0 1587.40157480315 2245.03937007874` |
| Margins | 64 px |
| Content Area | 64 to 1523 horizontally; 56 to 2193 vertically |

## III. Visual Theme

### Theme Style
- **Mode**: custom
- **Mode Behavior**: Claim, sourced evidence, two reasoned limitations, corresponding future directions, transparent readiness.
- **Visual style**: custom
- **Visual Style Behavior**: Native editable stream/reservoir diagram, old/new distribution schematic and full-scan/running-sum illustration; navy masthead, teal selected vectors, amber caveats; generous white field.
- **Theme**: Restrained scientific editorial
- **Tone**: Cẩn trọng, có điều kiện

### Color Scheme
| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | Page |
| Secondary background | #EEF5F5 | Evidence |
| Primary | #142B40 | Headings |
| Accent | #007F7B | Evidence |
| Secondary accent | #B55B28 | Pending status |
| Body text | #22384A | Body |
| Secondary text | #506776 | Notes |
| Divider | #C9D6DC | Rules |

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
| Body | 28 |
| Title | 72 |
| Subtitle | 34 |
| Section | 36 |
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
- **Hyperlinks**: https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/7mbaow9o; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ee27xbes; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/2fggi7d1; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ktsbwxb6; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ybeulev2

## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match SVG
- **Content**: Explain all diagrams, limits and exact evidence sources; include five W&B runs for mean.
- **Total duration**: 5 minutes
- **Notes style**: Scientific oral explanation
- **Presentation purpose**: Explain method and critique with limited, sourced figures.
