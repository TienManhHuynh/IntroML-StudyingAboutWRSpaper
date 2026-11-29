<!-- ppt-master-schema: design-spec/v1 -->
# WAT Academic Poster V3 - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | WAT Academic Poster V3 |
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
- **Visual Style Behavior**: Reference-informed two-column academic grid; compact navy masthead, pale blue section tabs, narrow context/strengths column beside dominant mechanism/evidence region; paired lower critique columns; original scientific diagrams and consistent Vietnamese type.
- **Theme**: Restrained scientific editorial
- **Tone**: Cẩn trọng, có điều kiện

### Color Scheme
| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | Page |
| Secondary background | #EEF5F5 | Evidence |
| Primary | #123A61 | Headings |
| Accent | #008577 | Evidence |
| Secondary accent | #B57716 | Pending status |
| Body text | #20394D | Body |
| Secondary text | #546B7C | Notes |
| Divider | #D4E0E8 | Rules |

## IV. Typography System
### Font Plan
| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | Bold humanist sans | Be Vietnam Pro | Be Vietnam Pro | sans-serif |
| Body | Plain sans | Be Vietnam Pro | Be Vietnam Pro | sans-serif |
- **Title stack**: Be Vietnam Pro
- **Body stack**: Be Vietnam Pro
### Font Size Hierarchy
| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 26 |
| Title | 62 |
| Subtitle | 34 |
| Section | 30 |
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
### Part 1: Scientific poster
#### Slide 01 - Ổn định học trực tuyến bằng lấy mẫu hồ chứa
- **Audience move**: Nắm bài toán, cơ chế và evidence trước khi đánh giá hai giới hạn cần kiểm chứng.
- **Relationships**: order: stream to learner to reservoir to ensemble; link: pre-update snapshot to reservoir; membership: up to K candidate vectors; contrast: fixed model before/after distribution change; contrast: re-aggregation and running-sum; evidence supports noise robustness, not drift adaptation.
- **Composition**: Compact header, asymmetric context/method and strengths/evidence rows, two balanced critique columns, conclusion and sources footer. Section labels guide the reading order.
- **Title**: Ổn định học trực tuyến bằng lấy mẫu hồ chứa
- **Core message**: WAT có lợi khi nghiệm cũ còn phù hợp; chi phí suy luận phụ thuộc cách tổng hợp.
- **Content**: Authors and student IDs; context: PA sensitive to noisy final updates; aim: reuse candidate history without retaining all history. Three strengths: no separate candidate holdout, bounded memory in T for fixed K/D, one predictor after averaging. Method: passive counter survival; outgoing snapshot before aggressive update; priority favors survival, random selection and at most K; one ensemble vector. Lab 1 W8A 30% symmetric train noise clean test, K64 Standard/Simple, 5 seeds 42–46, mean/minmax PAC60.23 vs WRS96.45; five run links. W1 i.i.d. limitation, unchanged model after drift illustrative only; decay/drift-aware direction pending empirical W1. W2 dense O(KD) state, O(PKD) re-aggregation with P defined; running-sum O(D) read with extra O(D) state and update cost, Simple Average scope; full online W2 pending. Draft status and paper/source citations.
- **Images**: w8a-comparison.png as complete source-derived plot. All mechanism and critique diagrams native editable. Attached examples only inform layout, no logos or scientific content copied.
- **Hyperlinks**: https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/7mbaow9o; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ee27xbes; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/2fggi7d1; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ktsbwxb6; https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ybeulev2

## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match SVG
- **Content**: Explain all diagrams, limits and exact evidence sources; include five W&B runs for mean.
- **Total duration**: 5 minutes
- **Notes style**: Scientific oral explanation
- **Presentation purpose**: Explain method and critique with limited, sourced figures.
