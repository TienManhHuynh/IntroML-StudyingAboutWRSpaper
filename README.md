> **Phạm vi 04/12:** Bản cập nhật này chỉ sửa tài liệu và tổng hợp bằng chứng. Để nguyên poster. Các bản AI/phác thảo giữ riêng chỉ để tham khảo, không phải poster chính thức hoặc phần Nguyên đã nhận làm thay cả nhóm. W1 + W3 là đề xuất chờ nhóm chốt.

# Weighted Reservoir Sampling / WAT

Repo đồ án Nhập môn Học máy của **24TNT1 - Nhóm 8**, nghiên cứu bài **Stabilizing Linear Passive-Aggressive Online Learning with Weighted Reservoir Sampling (NeurIPS 2024)**.



**Cập nhật tài liệu 04/12/2026:** Phần tổng hợp đã lên main tại a8caf80. W1 + W3 là đề xuất nội dung, W2 có đủ bằng chứng ở README. Poster do nhóm cùng làm và review, hiện để nguyên. Đã rà lại luồng giải thích, điều kiện định lý và ROP; đã xác định runner W2 gán reportable=False cố định cho cả smoke và full. Lịch sử QA 03/12 ghi 37/40 link của bản tham khảo được mở khi chưa đăng nhập, chưa phải QA tất cả link trên README. Xem [phân công còn lại](docs/milestone3-remaining-tasks.md), [review học thuật](docs/reviews/academic-review-2026-12-04.md) và [QA milestone](docs/reviews/milestone3-qa.md).

## Cấu trúc repo

```text
IntroML-StudyingAboutWRSpaper/
├── README.md
├── .gitignore
├── .gitattributes
├── .env.example                      Cấu hình W&B đề xuất
├── pyproject.toml
│
├── papers/
│   ├── wrs-neurips2024.pdf
│   ├── CITATION.bib
│   └── NOTICE.md
│
├── docs/
│   ├── project-checklist.md
│   ├── task-plan.md
│   ├── tv3-tasks.md
│   ├── full-scope.md                 Ma trận tham chiếu 16 bộ Table 1
│   ├── experiment-protocol.md        Dữ liệu, tuning, seeds, metrics
│   ├── implementation-contract.md    Giao diện tích hợp TV1 / TV2 / TV3
│   ├── tracking.md                   W&B và quy tắc lưu bằng chứng
│   ├── reviews/
│   └── requirements/
│
├── configs/
├── src/
│   ├── models/                       TV1: PAC / FSOL
│   ├── wat/                          TV2: reservoir / WAT
│   ├── data/                         TV3: downloader và preprocessing
│   └── evaluation/                   TV3: metrics và thống kê
├── experiments/                      TV3: runners Lab 1 / Lab 2
├── scripts/
├── tests/
├── results/
├── figures/
└── slides/
```


## Mở nhanh

- [Paper gốc](papers/wrs-neurips2024.pdf) · [BibTeX](papers/CITATION.bib) · [Trích dẫn và nguồn](papers/NOTICE.md)
- [Yêu cầu môn](docs/requirements/project_description.txt) · [PDF phân công và slide contract](docs/requirements/course-project.pdf)
- [Checklist nộp bài](docs/project-checklist.md) · [Outline slide](slides/README.md)
- [Phân công nhóm](docs/task-plan.md) · [Giao diện tích hợp](docs/implementation-contract.md) · [TV3 cần làm gì](docs/tv3-tasks.md)
- [Phương pháp và WAT (TV2)](src/wat/README.md) · [Tài liệu TV2](docs/TV2/tv2-method.md) · [Slide TV2](slides/tv2.pptx)
- [Chạy code TV3 và thiết lập W&B](docs/tv3-running.md) · [Tiến độ TV3](docs/tv3-progress.md) · [Slide TV3 hoàn chỉnh](slides/tv3_experiments.pptx)
- [Kế hoạch 16 bộ & phạm vi](docs/full-scope.md) · [Protocol thực nghiệm](docs/experiment-protocol.md) · [W&B và bằng chứng](docs/tracking.md)
- [Phê bình lý thuyết & W1 (TV1)](docs/critical-analysis/tv1-theory.md) · [Phê bình formulation/W2 (TV2)](docs/critical-analysis/tv2-complexity.md) · [Phê bình imbalance/W3 (TV3)](docs/critical-analysis/tv3-imbalance.md) · [Poster trong repo — bản nháp cũ](poster/README.md)
- [Hướng dẫn đóng góp](CONTRIBUTING.md) · [Review TV1 / TV2](docs/reviews/tv1-tv2-2026-11-14.md)

Nguồn bài: [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html) · [Repo tác giả](https://github.com/FutureComputing4AI/Weighted-Reservoir-Sampling-Augmented-Training).

## Thành viên và trạng thái

| Thành viên | Vai trò | Trạng thái |
|---|---|---|
| Nguyên / TV1 | Background, theory, PAC / FSOL; Lab 2 Theory & W1 | Lab 1 xong (`PAC`, `FSOL`, `slides/TV1.pptx`); Lab 2 đã có [tv1-theory.md](docs/critical-analysis/tv1-theory.md), `experiments/run_drift_analysis.py`, `tests/test_drift.py` và hoàn tất **90 runs W&B online** (`450` dòng `results/lab2/drift-online/`); chờ duyệt học thuật Poster cuối |
| Tùng / TV2 | WRS / WAT; Lab 2 Complexity, W2 & Poster Lead | Lab 1 xong (`src/wat/`, `slides/tv2.pptx`, ghép `slides/summary.pptx`); Lab 2 đã có `src/wat/incremental.py`, [tv2-complexity.md](docs/critical-analysis/tv2-complexity.md), `experiments/run_scaling_analysis.py`, `tests/test_scaling.py`, hoàn tất **550 runs W&B online** (`results/lab2/scaling-online/`, `scaling-online-plots/`) và 3 bản nháp Poster A2 (`poster/poster_a2_v3.pptx`); chờ ghép evidence thật & chốt poster cuối |
| TienManhHuynh / TV3 | Data, metrics, runners, W&B; Lab 2 Infra, W3, README & QA | Lab 1 xong (8/16 bộ, **1.275 runs W&B online**, `slides/tv3_experiments.pptx`); Lab 2 đã xong hạ tầng (`tracking.py` tags, `metrics.py`, `scripts/plot_lab2_style.py`), script & test W3 (`run_imbalance_analysis.py`, `tests/test_imbalance.py`), [tv3-imbalance.md](docs/critical-analysis/tv3-imbalance.md), hoàn tất **160 runs W&B online** (`400+80` dòng `results/lab2/imbalance-online/`) và cập nhật `results/lab2/run-index.csv` (**1.480** dòng `completed_online`); chờ QA Poster cuối |



## Chuẩn bị môi trường (Python >=3.9)

Windows PowerShell, tại gốc repo:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
python scripts/check_repository.py
python scripts/plan_experiments.py
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
cp .env.example .env
python scripts/check_repository.py
python scripts/plan_experiments.py
```

Hai script trên chỉ kiểm tra tài liệu/cấu hình và sinh **kế hoạch tham chiếu**, không tải data, train hoặc log W&B. Muốn xuất manifest: `python scripts/plan_experiments.py --output results/plans/full_scope.jsonl`; lệnh từ chối ghi đè. Việc chạy thực nghiệm thực tế Đợt 1 (4.440 lượt tuning và 1.275 runs W&B online) được thực hiện qua `experiments/run_tuning.py`, `experiments/run_reproduction.py`, `experiments/run_ablations.py`, `experiments/run_noise_analysis.py`, `scripts/run_batch1.py` và tổng hợp bằng `scripts/aggregate_batch1.py`.

Chạy toàn bộ kiểm thử bằng `python -m pytest -q` (hoặc `python -m pytest -q -p no:cacheprovider`, gồm tests TV1, TV2 và TV3; số test đạt phụ thuộc phiên bản hiện tại, xem QA cập nhật). Tests không cần dữ liệu mạng hoặc tài khoản W&B. Chạy smoke test local: `python experiments/run_reproduction.py --dataset sst2 --max-samples 600 --learner pac --output results/raw/my-pac-42`.

### Stack thư viện, lý do sử dụng & tái sử dụng mã nguồn

- **Thuật toán cốt lõi tự hiện thực 100% từ mô tả bài báo**: `PAC` / `PA-II`, `FSOL` (`src/models/`), `WeightedReservoir` / `WAT` (`src/wat/`), các baseline đối chứng `Top-K` / `MovingAverage` / `ExponentialAverage` (`experiments/run_ablations.py`) và thước đo `accuracy` / `sparsity` / `ROP` (`src/evaluation/metrics.py`).
- **Tái sử dụng trong scientific stack chuẩn (`numpy`, `scipy`, `scikit-learn`)**:
  - `numpy` và `scipy.sparse` (`csr_matrix`, `issparse`): lưu trữ ma trận thưa và tính tích vô hướng trong `src/models/_linear.py`, `src/data/loader.py`, `scripts/prepare_datasets.py`.
  - `scipy.stats.wilcoxon`: kiểm định ghép cặp Wilcoxon signed-rank trong `src/evaluation/statistics.py` và `scripts/aggregate_batch1.py`.
  - `sklearn` (`CountVectorizer` fit chỉ trên train cho `sst2`, `train_test_split`, `load_svmlight_file`, `fetch_20newsgroups`, `make_classification`): vector hóa, đọc/tải và chia dữ liệu chuẩn hóa trong `src/data/loader.py`, `scripts/prepare_datasets.py`, `experiments/*.py`.
- **Các gói ngoài scientific stack (`pyproject.toml`) và lý do sử dụng**:
  - `matplotlib`: vẽ biểu đồ đường cong, min/max error bars và đồ thị tổng hợp (`experiments/summarize_results.py`, `scripts/aggregate_batch1.py`).
  - `wandb`: theo dõi từng lượt chạy và đồng bộ 1.275 runs công khai lên Weights & Biases theo yêu cầu tracking của môn (`src/evaluation/tracking.py`).
  - `huggingface_hub` và `pyarrow`: tải tự động có ghim commit SHA/SHA256 các bộ dữ liệu từ Hugging Face và đọc file Parquet cho `stanfordnlp/sst2` (`src/data/loader.py`).
  - `python-dotenv`: nạp biến cấu hình `WANDB_PROJECT`/`WANDB_ENTITY` từ `.env` cục bộ, tránh ghi cứng thông tin tài khoản vào mã nguồn (`experiments/*.py`, `scripts/run_batch1.py`).
  - `psutil` (`[dev,lab2]` trong `pyproject.toml`): lấy mẫu RSS tiến trình mỗi 5 ms trong benchmark W2 (`experiments/run_scaling_analysis.py`) để phân biệt bộ nhớ tiến trình với `tracemalloc`.

Mỗi run đều ghi `environment.json` (phiên bản thư viện thật và commit SHA); danh sách gói phát triển tham chiếu nằm trong [requirements-tv3-dev.lock.txt](requirements-tv3-dev.lock.txt).

## Dataset và input/output

`configs/datasets.json` lưu **16 dataset Table 1**. `configs/data_sources.json` đã pin nguồn Hugging Face + SHA256 cho **8/16 bộ Đợt 1**: `sst2` (`stanfordnlp/sst2`, `text_parquet`) và 7 bộ chuẩn hóa chính xác `(N, D, sparsity)` Table 1 (`dexter`, `dorothea`, `pcmac`, `newsgroups-binary-cs`, `news20`, `w8a`, `real-sim`) tại [`TienManh2307/wrs-paper-datasets`](https://huggingface.co/datasets/TienManh2307/wrs-paper-datasets) (qua `scripts/prepare_datasets.py`, định dạng `sparse_npz`). 8 bộ lớn còn lại (`webspam`, `rcv1`, `mnist8-4-9`, `url`, `kdd2010-algebra`, `avazu-app`, `avazu-site`, `criteo`) và Appendix C/E được giữ nguyên trạng thái `planned` do giới hạn RAM trống `8.55 GB` và thời gian trước hạn nộp. Không commit raw data; Kaggle backend chưa triển khai.

Protocol: random 70/30, một pass, 5 trials (`seeds 42–46`), K=[1,4,16,64], các biến thể weighting/averaging/zeroing và khoảng 200 checkpoint cộng đầu/cuối. Chi tiết tuning/ROP trong [protocol](docs/experiment-protocol.md).

Input: features dense/sparse, nhãn -1/+1 và config/seed. Loader kiểm tra shape/labels/NaN/Inf và fit text vocabulary trên train. Output từng run: config, environment, checkpoint/final metrics, timings, split/noise masks và run status. Toàn bộ **1.275 runs** Đợt 1 đã đồng bộ public tại [W&B Project](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8) (xem được ẩn danh không cần đăng nhập) và lập chỉ mục trong [run-index.csv](results/batch1/run-index.csv).

## Bảng ánh xạ thí nghiệm & W&B (Đợt 1 — 8 datasets, 1.275 runs online)

| Experiment | Script / Notebook | Public W&B Run (mẫu đại diện) | Kết quả ngắn gọn (1 dòng) |
|---|---|---|---|
| Tuning PAC & FSOL (App. B.2) | `experiments/run_tuning.py` | Local grid → đầu vào các run W&B bên dưới (`results/tuning/`) | Chọn được tham số tối ưu 8/8 bộ Đợt 1 (`sst2` PAC `C_err=0.1`, FSOL `eta=0.25, lambda=0.1`) |
| Main PAC / FSOL vs WRS (`8 datasets × 9 variants × 5 seeds`) | `experiments/run_reproduction.py`, `scripts/run_batch1.py --suite main` | [FSOL SST-2 K=64](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/a52skr4u) · [PAC SST-2 K=64](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/fyluqj2o) · [FSOL News20](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/todr3o2s) | FSOL-WRS (K=64) thắng ROP ở 6/8 bộ; PAC-WRS thắng 3/8 do `ceil(2.5%)` chọn baseline ít dao động |
| Ablations (Top-K, Moving Avg, EMA & Runtime) | `experiments/run_ablations.py`, `scripts/run_batch1.py --suite ablations` | [Top-K SST-2](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/o5ayrgkq) · [Moving News20](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/19h8uhu9) · [EMA News20](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/z7y6ri8j) | Trên `news20` (`D=1.35M`), Moving Avg chậm hơn `2.36x–4.26x` và EMA chậm hơn `4.96x–9.00x` so với WRS |
| Kiểm chứng chính sách tuning `top_acc - 0.025` | `scripts/run_batch1.py --suite deviation_band` | [PAC Real-Sim band](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ps5joe9j) · [PAC SST-2 band](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/39ouhtyd) | Khi đổi sang biên 2.5% điểm như `analyzer.ipynb`, PAC-WRS tăng lên thắng 4/8 ROP và 5/8 Accuracy |
| Label noise bổ sung (`0%, 5%, 10%, 20%, 30%`) | `experiments/run_noise_analysis.py`, `scripts/run_batch1.py --suite noise` | [W8A PAC 30% noise](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/7mbaow9o) · [SST-2 FSOL 30% noise](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/by7grnde) | Tại 30% nhiễu trên `w8a`, WRS giữ `96.45%–96.55%` accuracy trong khi baseline tụt còn `60.23%–61.07%` |
| Tổng hợp, Wilcoxon & đối chiếu code tác giả | `scripts/aggregate_batch1.py`, `experiments/compare_reference.py` | Liên kết qua [run-index.csv](results/batch1/run-index.csv) & [reference_comparison.csv](results/batch1/reference_comparison.csv) | Định vị 4 điểm rẽ nhánh với repo tác giả (`top_acc - 0.025`, bias thiếu `+1` ở `||x||^2`, `loss > 1e-4`, `sign(0)=0`) |
| EMBER / Non-PA (Appendix C/E) & 8 bộ lớn | Chưa triển khai runner cho App. C/E | Trạng thái `planned` trong [coverage.csv](results/coverage.csv) | Hoãn do giới hạn RAM |

---

## Lab 2 — Critical Analysis & Empirical Demonstration (Tách riêng khỏi Lab 1)

> **Lưu ý minh bạch:** Toàn bộ **800 runs online** Lab 2 (`90` W1 + `550` W2 + `160` W3, tag `lab2-empirical-demo`) đã đồng bộ public tại [W&B Project](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8) và được lập chỉ mục trong [results/lab2/run-index.csv](results/lab2/run-index.csv) (**1.480 dòng `completed_online`**), tách biệt hoàn toàn với 1.275 runs reproduction của Lab 1.

### Bảng ánh xạ thí nghiệm & W&B (Lab 2 — 800 runs online, seeds 42–46)

| Experiment | Script | Public W&B Run (mẫu đại diện) | Kết quả ngắn gọn (1 dòng, 5 seeds) |
|---|---|---|---|
| W1 — Concept Drift (`90` runs: `synthetic`, `w8a`, `sst2` × `none`/`abrupt`/`gradual` × 5 seeds) | `experiments/run_drift_analysis.py` | [Synthetic PAC abrupt](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/e6arr4qu) · [W8A PAC abrupt](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/6lbbz1nl) · [SST-2 PAC abrupt](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/jho02pjp) | Sau abrupt drift: `synthetic` PAC Base `93.59%` vs WAT-Std `7.36%`; `w8a` `64.32%` vs `26.72%`; `sst2` `53.03%` vs `29.25%` (`post_balanced_acc`) |
| W2 — Memory & Aggregation Scaling (`550` runs: `w8a`, `real-sim`, `synthetic` × `K={1..256}`) | `experiments/run_scaling_analysis.py`, `scripts/summarize_scaling.py` | [Real-Sim K=256 WAT](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/vkcevb75) · [Real-Sim K=256 IncSum](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/b958l6cm) · [Synth D=16k K=256 WAT](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/r853ywzg) | `real-sim` (`D=20,958, K=256, every=1`): resident `40.93 MiB`; WAT aggregate `14,020.6 ms` vs Incremental-Sum `45.7 ms` vs EMA `18.5 ms` |
| W3 — Class Imbalance (`80` runs: `95:5`, `99:1`, `class_clustered` trên `w8a`, `sst2`) | `experiments/run_imbalance_analysis.py` | [W8A PAC clustered](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/8i1tyrbk) · [W8A FSOL 99:1](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/k2477065) · [SST-2 PAC 95:5](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/r1if04rm) | `w8a` `class_clustered`: WAT giữ raw acc `97.2%` nhưng Minority Recall sụt còn `7.64%–9.92%` (`Base ~98.5%`); `sst2` `95:5`: WAT-Std giảm `-10.71 pp` Minority Recall |
| W3 — Tuning Policy Control (`80` runs: `Validation-only` vs App. B.2) | `experiments/run_imbalance_analysis.py --suite tuning_control` | [SST-2 PAC val-only](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/46z28m09) · [SST-2 PAC band 2.5%](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/bhxxw6b2) · [W8A FSOL band](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/s99mn2t9) | `sst2`: luật `top_acc - 0.025` chọn Base yếu hơn, thổi phồng `Δ(WAT−Base)` từ `+0.91..+1.14 pp` lên `+2.62..+2.82 pp`; `w8a` FSOL: `+2.23 pp` raw acc nhưng `-9.07 pp` Minority Recall |

### Trục bổ sung ngoài poster — W2: tài nguyên và chế độ suy luận

Nhóm đang cân nhắc đề xuất **W1 (drift) + W3 (lớp hiếm)**; chưa xác nhận lựa chọn cuối hoặc giao Nguyên hoàn thiện poster một mình. W2 được trình bày ở đây để giữ đầy đủ trục còn lại; W2 vẫn mang mã W2, “trục thứ ba” chỉ là vị trí ngoài poster.

**Lập luận:** giữ dense reservoir có bộ nhớ O(KD), dù giới hạn theo chiều dài stream T. Aggregate lại P lần gây chi phí O(PKD) ở implementation hiện tại. Chi phí này có thể giảm bằng running-sum nên không phải cận bắt buộc của mọi WAT. Running-sum vẫn lưu resident O(KD), thêm O(D) state và công việc ở insert/replace.

**Nguồn đo:** 550 records `completed_online`, 110 nhóm đủ seeds 42–46. Cả 550 vẫn có `reportable=False`. Đã kiểm tra code: runner gán False cố định cho cả smoke và full, nên cờ này không phải kết quả một phép kiểm định chất lượng. Review giữ nguyên raw; public access/config và dữ liệu nguồn vẫn cần duyệt độc lập. Xem giải thích trong [W2](docs/critical-analysis/tv2-complexity.md). Timing có bật tracemalloc, RSS lấy mẫu 5ms, không gọi traced allocations là RAM tiến trình.

Synthetic D=16384, K=256, 1024 train samples, query batch 16, predict_every=1: resident của cả WAT và Incremental-Sum là **32 MiB**, Incremental thêm **0,25 MiB** state sum/zero counts. Aggregate time: **10,344 ± 0,078 s** so với **0,039 ± 0,004 s**; wall time cả run: **10,888 ± 0,089 s** so với **0,648 ± 0,074 s** (mean ± sample SD, 5 seeds). Đây là hiệu năng của workload đã đo, không phải speedup đảm bảo chung.

- **wat**, cả 5 runs: [s42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/r853ywzg) · [s43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/6if3a2kh) · [s44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/hf2mjq5f) · [s45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/hni4xd56) · [s46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/eew59k95).
- **incremental**, cả 5 runs: [s42](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/3zjgu3jp) · [s43](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/pmrhiqgs) · [s44](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ffh5b5ig) · [s45](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/j6yemmct) · [s46](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/elrd5toe).

- [Phân tích W2, bảng 5 seeds và giới hạn đo](docs/critical-analysis/tv2-complexity.md).
- [Bảng đầy đủ 110 nhóm, SD và run URLs](results/lab2/milestone3-review/w2-grouped.csv).
- [Resident storage PNG](results/lab2/milestone3-review/w2-resident_bytes.png), [SVG](results/lab2/milestone3-review/w2-resident_bytes.svg).
- [Aggregation time PNG](results/lab2/milestone3-review/w2-aggregate_s.png), [SVG](results/lab2/milestone3-review/w2-aggregate_s.svg).
- **Hướng phát triển:** running-sum đã có đối chứng implementation cho Simple Average; sparse reservoir là đề xuất chưa benchmark. Không dùng nó thay cho hướng giải quyết W1/W3.

### Các nguồn ghép poster và bảo vệ

- [Theory/W1 cập nhật](docs/critical-analysis/tv1-theory.md), [nội dung TV1 bàn giao](docs/critical-analysis/tv1-poster-handoff.md).
- [W3: lập luận, kết quả và các điều kiện review](docs/critical-analysis/tv3-imbalance.md), [bảng W3 tái tính](results/lab2/milestone3-review/w3-grouped.csv), [biểu đồ recall](results/lab2/milestone3-review/w3-minority-recall.png).
- [Bảng bằng chứng chung](results/lab2/milestone3-review/evidence-matrix.csv): claim → lý thuyết → thí nghiệm → metric/số liệu → 5 URLs → hướng phát triển → giới hạn.
- [Phân công phần còn lại](docs/milestone3-remaining-tasks.md), [luồng giải thích và câu hỏi chéo vai](docs/poster-workshop.md), [review học thuật](docs/reviews/academic-review-2026-12-04.md). Poster hiện để nguyên, không coi phác thảo AI là bản nhóm đã chốt.
- [QA và các gate còn mở](docs/reviews/milestone3-qa.md). Có đủ run trong CSV chưa đồng nghĩa đã xong review và nộp Moodle.

### Tái tạo các bảng/hình tổng hợp (không train)

```powershell
.\.venv\Scripts\python.exe scripts/summarize_tv1_w1.py
.\.venv\Scripts\python.exe scripts/summarize_milestone3.py
```

Hai script đọc kết quả online đã có, không gửi W&B. Không chạy lại `run_*` chỉ để cập nhật docs. Giữ Lab 1 và Lab 2 riêng vì protocol và metric khác nhau.
