# Weighted Reservoir Sampling / WAT

Repo đồ án Nhập môn Học máy của **24TNT1 - Nhóm 8**, nghiên cứu bài **Stabilizing Linear Passive-Aggressive Online Learning with Weighted Reservoir Sampling (NeurIPS 2024)**.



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
├── experiments/                      TV3: runners cần triển khai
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
- [Phê bình lý thuyết & W1 (TV1)](docs/critical-analysis/tv1-theory.md) · [Phê bình formulation/W2 (TV2)](docs/critical-analysis/tv2-complexity.md) · [Phê bình imbalance/W3 (TV3)](docs/critical-analysis/tv3-imbalance.md) · [Poster A2 draft (TV2)](poster/README.md)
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

Chạy toàn bộ kiểm thử bằng `python -m pytest -q` (hoặc `python -m pytest -q -p no:cacheprovider`, gồm tests TV1, TV2 và TV3; hiện pass `41 passed, 4 subtests passed`). Tests không cần dữ liệu mạng hoặc tài khoản W&B. Chạy smoke test local: `python experiments/run_reproduction.py --dataset sst2 --max-samples 600 --learner pac --output results/raw/my-pac-42`.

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

### Điểm yếu thứ 3 (Weakness #3 — Tài liệu & Bằng chứng 5 seeds online)

Xem phân tích đầy đủ tại [docs/critical-analysis/tv3-imbalance.md](docs/critical-analysis/tv3-imbalance.md).

- **Lập luận lý thuyết:** Bộ đếm *survival* `s` (và trọng số mũ `exp(s)`) trong Algorithm 1 tích lũy theo độ dài chuỗi *passive* liên tiếp. Dưới luồng mất cân bằng lớp với tỷ lệ lớp thiểu số `p << 0.5`, một vector thiên lệch lớp đa số có kỳ vọng chuỗi *passive* `E[s] = (1 - p) / p` (`19` ở `95:5`, `99` ở `99:1`). Trên luồng non-i.i.d. gom cụm theo lớp (`class_clustered`), các khối thuần lớp đa số vi phạm giả định i.i.d. của Theorems 1–4, thổi phồng `mean_reservoir_survival` và khóa reservoir vào các snapshot thiên lệch lớp đa số; VZ tiếp tục xóa đặc trưng hiếm của lớp thiểu số. Đồng thời, chính sách tuning Appendix B.2 trên tập test làm phóng đại lợi thế của WAT trên một số bộ dữ liệu.
- **Số liệu đo 5 seeds (`42–46`, `completed_online`, `K=64`, `results/lab2/imbalance-online/`):**
  - `sst2` `imbalance_95_5`: `PAC` `Base` Minority Recall `27.69 ± 2.49%` vs `WAT-Standard` `16.98 ± 1.35%` vs `WAT-Std-VZ` `15.92 ± 1.51%`; `FSOL` giảm từ `23.61 ± 2.07%` xuống `15.31 ± 0.50%` (`WAT-Standard`) và `13.84 ± 0.58%` (`WAT-Std-VZ`).
  - `w8a` `imbalance_99_1`: `FSOL` `Base` Balanced Accuracy `73.09 ± 2.10%` (MinRecall `46.68 ± 4.29%`) vs `WAT-Standard` `70.25 ± 1.02%` (MinRecall `40.86 ± 2.01%`).
  - `w8a` `class_clustered`: `mean_reservoir_survival` tăng từ `12.40` lên `30.73` (`PAC`) và `26.37` lên `120.88` (`FSOL`); `WAT` chỉ đạt `53.79%–54.94%` Balanced Accuracy và `7.64%–9.92%` Minority Recall dù Raw Accuracy đạt `97.18%–97.27%`.
  - Biểu đồ tổng hợp Lab 2 (300 DPI):
    - W1: [Drift SST-2](results/lab2/drift-online/sst2/rolling_balanced_accuracy.png) · [Drift W8A](results/lab2/drift-online/w8a/rolling_balanced_accuracy.png)
    - W2: [Resident Storage](results/lab2/scaling-online-plots/resident_bytes.png) · [Aggregation Time](results/lab2/scaling-online-plots/aggregate_s.png)
    - W3: [PAC Imbalance](results/lab2/imbalance-online/plots/w3_imbalance_balanced_recall_pac.png) · [FSOL Imbalance](results/lab2/imbalance-online/plots/w3_imbalance_balanced_recall_fsol.png) · [Tuning Control](results/lab2/imbalance-online/plots/w3_tuning_policy_comparison.png)
- **Hướng phát triển (#3):** *Class-Balanced / Cost-Sensitive Survival Weighting* (chuẩn hóa đóng góp *passive* theo nghịch đảo tần suất lớp), *Minority-Aware VZ Guard*, và *Strict Validation-Only Tuning* theo Balanced Accuracy.



