# Chạy W2 scaling

Cài môi trường dự án: `python -m pip install -e ".[dev,lab2]"`.
`psutil` phục vụ process RSS sampling, ngoài scientific stack nên chỉ nằm trong
extra Lab 2. W&B/HF là dependencies đã khai báo của repo.

```powershell
python -m pytest tests/test_scaling.py tests/test_wat.py -q -p no:cacheprovider
python experiments/run_scaling_analysis.py --smoke --wandb-mode disabled --output results/lab2/my-smoke
wandb login
python experiments/run_scaling_analysis.py --wandb-mode online --wandb-entity YOUR_ENTITY --output results/lab2/scaling
```

Không gửi API key vào chat. Đăng nhập cục bộ; output phải là thư mục mới.
Full sweep gồm 550 runs: 5 workloads × 2 query intervals × 5 seeds ×
(5 K × 2 WAT methods + 1 EMA). Load và measurement ở process con riêng từng run.
Trên Windows cần quyền chạy multiprocessing named pipes.

Scope: scaling workloads, không phải full reproduction; synthetic random labels
không dùng kết luận accuracy. Xem [phê bình và protocol](../critical-analysis/tv2-complexity.md).
Mỗi run JSON giữ provenance; CSV là bảng long-form từng run, chưa phải mean/error-bar.
Khi có full evidence, aggregate theo config (không gộp seed), xuất mean và sample
SD/min/max, kiểm tra đúng 5 seeds và stream hash tương ứng giữa các phương pháp.

W&B project `wrs-reproduction-group8`, tags `lab2-empirical-demo`, `weakness-scaling`.
Full run dừng nếu thiếu tracking, không âm thầm offline. Đặt Public rồi kiểm tra
URL ẩn danh trước khi dùng trên poster. Không upload dataset hoặc secrets.

Artifacts local chưa có W&B URL hoặc smoke có `reportable=false` không được đưa
thành empirical claims của bản poster nộp. Không trộn CSV smoke vào full CSV.
