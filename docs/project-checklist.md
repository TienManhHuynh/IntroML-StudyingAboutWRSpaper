> **Phạm vi cập nhật:** Chỉ đưa tài liệu và bằng chứng tổng hợp lên repo. Poster W1+W3 và PDF mới được giữ riêng để review, chưa cập nhật lên GitHub. Các kiểm tra poster được nhắc dưới đây áp dụng cho bản giữ riêng; poster trong repo vẫn là bản nháp cũ.

# Yêu cầu và checklist

## Nguồn và quyết định

Yêu cầu môn lấy từ [project_description.txt](requirements/project_description.txt). Bản nguồn giữ nguyên. Khung kế hoạch tham chiếu đặt 16 bộ Table 1; sau khi đo phần cứng thực tế (`8.55 GB` RAM trống), nhóm chốt thực thi theo chuẩn **Core scope mở rộng (Đợt 1 / Batch 1)**: hoàn tất **8/16 bộ Table 1** + **Label Noise** (4 bộ) + **Deviation Band** (tổng **1.275 runs W&B online**), đồng thời giữ 8 bộ rất lớn ở trạng thái `planned` và giải trình minh bạch trong deck/README.

## Reading + Reproduction: yêu cầu môn

- [x] Paper được đăng ký/chấp nhận trên Moodle.
- [x] Một public repo toàn học kỳ, có code/docs/notebooks nếu dùng và commit history.
- [x] Phạm vi thực thi (**Core scope mở rộng: 8/16 bộ Table 1 + Label Noise + Deviation Band**) và lý do hoãn 8 bộ lớn (RAM trống `8.55 GB`) được nêu minh bạch trong deck (`slides/tv3_experiments.pptx`, Slides 22 & 30) và README.
- [x] Phương pháp tự hiện thực (`PAC`, `FSOL`, `WAT`, `Top-K`, `Moving Avg`, `EMA`); phần tái sử dụng có nguồn.
- [x] Đã chạy đối chiếu code tác giả công khai và khoanh vùng 4 điểm pipeline divergence (`top_acc - 0.025`, bias thiếu `+1`, `loss > 1e-4`, `sign(0)=0`).
- [x] Python >=3.9, dependencies được ghi (`pyproject.toml`, `requirements-tv3-dev.lock.txt`), phần ngoài scientific stack có lý do.
- [x] Seed cố định (`42–46`), docstrings quan trọng, hướng dẫn setup/chạy end-to-end.
- [x] Tải và reconstruct dữ liệu tự động từ HF (`stanfordnlp/sst2` và `TienManh2307/wrs-paper-datasets` cho 8/16 bộ Đợt 1 kèm commit SHA & SHA256).
- [x] Một W&B project public (`wrs-reproduction-group8`), **1.275 runs** Đợt 1 đồng bộ online công khai.
- [x] README có bảng experiment -> script -> public W&B run -> nhận xét ngắn gọn.
- [x] Paper/reference vs reproduction (`results/batch1/reference_comparison.csv`), relative deviation và giải thích nguyên nhân 4 điểm divergence.
- [x] Một PPTX 20-40 slides kể cả appendix, dưới 20 MB (`slides/summary.pptx` đã được TV2 ghép từ phần TV1/TV2/TV3 và commit tại `002b505`/`325a199`, dung lượng 11,029,930 bytes < 20 MB).
- [x] Phần TV3 (`slides/tv3_experiments.pptx`): mỗi slide có notes <=500 từ (`107–161` từ), giải thích lập luận (cần kiểm đồng bộ TV1 & TV2 khi ghép deck).
- [x] Phần TV3: slide trực quan (3 native charts + 6 native tables); không đoạn văn dài/raw source code.
- [x] Phần TV3: hình tự vẽ/tái dựng (`figures/batch1_*.svg/png`, native PPTX charts), citation IEEE ở chân slide, không References slide riêng (cần TV2 bổ sung citation khi ghép).
- [x] TV1 & TV2 đã chuẩn bị motivation, predecessors, novelty, notation, pipeline, components, theory/complexity (`slides/TV1.pptx`, `slides/tv2.pptx`).
- [x] PPTX gộp (`slides/summary.pptx`, ~11.0 MB < 20 MB) đã commit trên `main` (`002b505`, `325a199`); cần xác nhận bản nộp trên Moodle.

## Contract nội bộ và phản hồi ghi trong phân công

- [x] Training và inference pipeline rõ input/output (`docs/implementation-contract.md`, `src/wat/`).
- [x] Theme 16:9 thống nhất và ranh giới slide đã ghép vào `slides/summary.pptx`; tiếp tục kiểm tra lại khi thuyết trình/lưu trữ.
- [x] Hoàn tất code/thực nghiệm/slide TV3 Đợt 1 (18/11/2026).
- [x] Label noise bổ sung (200 runs trên 4 bộ) đi kèm bảng chính, không dùng để che giấu 8 bộ `planned`.

## Milestone 3 / Lab 2: Critical Analysis & Empirical Demonstration (Cập nhật 01/12/2026)

- [x] **Hạ tầng chung TV3:** `src/evaluation/tracking.py` hỗ trợ `tags` Lab 2 và `artifact_files`; `src/evaluation/metrics.py` bổ sung `class_recall`, `balanced_accuracy`, `minority_recall`; tạo `scripts/plot_lab2_style.py` đồng bộ font/bảng màu Poster V3; tạo `scripts/build_lab2_run_index.py` & `results/lab2/run-index.csv`.
- [x] **Phê bình lý thuyết (nhóm):** Đã có `docs/critical-analysis/tv1-theory.md` (TV1), `docs/critical-analysis/tv2-complexity.md` (TV2) và `docs/critical-analysis/tv3-imbalance.md` (TV3) — đáp ứng tối thiểu 3 strengths, 3 weaknesses lý thuyết, 3 future directions gắn với từng limitation.
- [x] **Code & Unit Tests Lab 2:** `tests/test_drift.py` (TV1), `tests/test_scaling.py` (TV2), `tests/test_imbalance.py` (TV3) toàn bộ pass offline.
- [x] **Thí nghiệm W3 (5 seeds online):** Đã chạy đủ seeds `42–46` trên `w8a` & `sst2` (`pac`, `fsol`) tại `results/lab2/imbalance-online/` (`400` dòng imbalance + `80` dòng tuning_control, `completed_online`) kèm biểu đồ SVG/PNG 300 DPI.
- [x] **QA rà soát code W1/W2 (TV3):** Đã kiểm tra `experiments/run_drift_analysis.py` và `experiments/run_scaling_analysis.py`: đều cố định seeds `42–46`, ghim project `wrs-reproduction-group8`, đúng tags Lab 2 (`lab2-empirical-demo` + `weakness-drift`/`weakness-scaling`) và không fallback offline ngầm khi chạy full online. *(Ghi nhận: biểu đồ riêng của W1/W2 hiện chưa gọi `scripts/plot_lab2_style.py`)*.
- [x] **Sync W&B Online (W1, W2, W3 — Cập nhật 03/12/2026):** Đã chạy online đủ **800 / 800 runs** (`90` W1 `drift-online` + `550` W2 `scaling-online` + `160` W3 `imbalance-online`) lên public W&B project `wrs-reproduction-group8`; chạy xong `scripts/summarize_scaling.py` (`scaling-online-plots/`) và cập nhật `results/lab2/run-index.csv` (**1.480** dòng `completed_online`, đủ URLs).
- [x] **Bản tổng hợp để review 03/12:** theory W1, W2/W3, README, evidence matrix, hình đồng bộ, poster W1+W3, proof PDF A2 và script workshop đã tạo; xem [QA](reviews/milestone3-qa.md).
- [x] **Kiểm tra tự động bản review:** 74 tests và 4 subtests đạt; package/layout/native charts/tables đạt; PDF 1 trang A2, fonts embedded. Không coi tests là xác nhận mọi kết quả thực nghiệm.
- [x] **W&B một phần:** đã mở và đọc Summary 37/40 run URLs trên poster khi chưa đăng nhập; có [bảng từng link](../results/lab2/milestone3-review/poster-link-qa.csv).
- [ ] **Nhóm xác nhận lựa chọn cuối:** Mạnh review W1+W3, độ chặt lý thuyết, số liệu và hướng phát triển.
- [ ] **QA W&B hoàn tất:** kiểm tra 3 link W3 còn lại, toàn bộ link trực tiếp trong README, config/artifacts và cờ reportable=False W2.
- [ ] **PowerPoint thực tế:** kiểm tra font/sơ đồ/chart/notes/links trên máy nộp. PPTX chưa nhúng font; PDF proof đã nhúng.
- [ ] **Tích hợp main và CI:** chép/merge gói sau khi so diff, chạy checks tại máy người dùng, commit/push và xem CI.
- [ ] **Nộp Moodle:** upload đúng một poster PPTX, kèm repo theo yêu cầu; tải lại và mở xác nhận.
- [ ] **Luyện workshop:** tập luồng khoảng 5 phút và hỏi chéo vai theo [script chung](poster-workshop.md), theo dõi hướng dẫn in/treo A2.
