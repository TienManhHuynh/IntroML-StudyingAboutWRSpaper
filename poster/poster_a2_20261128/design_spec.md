<!-- ppt-master-schema: design-spec/v1 -->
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
| Dimensions | 1587.40157480315 × 2245.03937007874 CSS px; 15120000 × 21384000 EMU |
| viewBox | `0 0 1587.40157480315 2245.03937007874` |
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
- **Hyperlinks**: Paper https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ppvpoop9; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/xm8ayfwc; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/zqzd48hg; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/fyxv3kr5; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/7mbaow9o. All 25 run URLs in notes.

## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match SVG
- **Content**: Explain each evidence/limitation and distinguish draft from submission; include full 25-run URLs.
- **Total duration**: 5 minutes
- **Notes style**: Scientific oral explanation
- **Presentation purpose**: Explain strengths and conditional theoretical limitations without unsupported Lab 2 claims.
