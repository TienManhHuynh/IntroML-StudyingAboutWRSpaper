# TV1 — W1 v2: Concept drift / stale reservoir

## Trạng thái và giới hạn
Runner hỗ trợ synthetic Gaussian, w8a và sst2 qua loader nhóm, không sửa thuật toán
nền hoặc tracking.py. Đây là THÍ NGHIỆM NHÓM TỰ THIẾT KẾ, không phải reproduction
một bảng của paper và không phải drift tự nhiên có sẵn của w8a/sst2.
Cập nhật 03/12/2026: summary online đã đủ 90 paired runs / 450 dòng, seeds 42–46,
và khớp run-index. Theory đã cập nhật từ summary; xem tv1-theory.md mục 5.
Kiểm tra quyền public W&B, artifacts online, tuning và ghép poster vẫn cần QA.
Smoke chỉ kiểm tra kỹ thuật; không dùng thay kết quả online.

## Giả thuyết
Nghiệm có survival cao trước drift có thể mất tính phù hợp sau drift. Reservoir
không xét tuổi trực tiếp có thể giữ chúng và WAT thích nghi chậm hơn đối chứng.
Quan sát đồng thời accuracy và tỷ lệ nghiệm cũ; tương quan không tự chứng minh
quan hệ nhân quả. Không khẳng định định lý sai khi phá điều kiện i.i.d.

## Dữ liệu và drift
- Synthetic: Gaussian 20 chiều chuẩn hóa L2, nhãn theo một teacher tuyến tính.
  Teacher sau drift đối nhãn teacher cũ; giữ RNG/schedule synthetic v1.
- Real features: gọi loader gốc với seed và configs/data_sources.json pinned.
  Train partition của loader chỉ dùng làm corpus học vocabulary cho sst2.
  X_test/y_test của loader là POOL LUỒNG W1: lấy N dòng đầu đúng thứ tự seeded,
  chuẩn hóa L2, giữ CSR; không lặp mẫu. Sau khi dùng online, pool này không còn
  là final test set chưa chạm tới. Không dùng X_train để train learner trong W1.
- Lý do chọn pool này: CountVectorizer chỉ fit corpus ngoài stream, không học
  vocabulary từ các văn bản sẽ xuất hiện trong tương lai của luồng đánh giá.
- Khác Lab 1: dùng subset luồng và chuẩn hóa L2 cho W1; không đối chiếu trực tiếp
  các số này với accuracy Lab 1 hoặc paper. N mặc định 6000, smoke cố định 1200.
  Nếu pool không đủ N, báo lỗi, không tự giảm hoặc lặp dữ liệu.
- No drift: nhãn gốc. Abrupt: đảo mọi nhãn từ 50% luồng trở đi.
  Gradual: xác suất đảo nhãn tăng từ 0 lên 1 trong đoạn 50–70%; sau 70% đảo hết.
  Đảo nhãn làm đổi ngữ nghĩa lớp và cả tỷ lệ lớp ở dữ liệu lệch lớp; không tuyên
  bố tách biệt ảnh hưởng của concept drift khỏi mọi loại distribution shift.
- Cùng dataset/seed: cùng X, nhãn gốc, thứ tự giữa các scenarios và learners.
  Không đổi random seed để chọn đường cong đẹp.
- Lưu metadata nguồn/revision/SHA256, indices và flip mask trong từng trial.
  stream_sha256 băm shape, features thực tế và labels sau drift.

## Các mô hình và thông số
Base PAC/FSOL; WAT Standard/Exponential (simple averaging); EMA; Moving Average.
K=64, C_err=1, eta=1, lambda=0.5. Đây là defaults stress test, CHƯA tuning.
EMA repo đặt gamma=0.9 vào vector HIỆN TẠI, không phải 90% lịch sử.
Không reset model tại mốc drift, không flush terminal candidate.
Mỗi phương pháp có learner riêng; WAT không feedback vector ensemble vào learner.

## Phép đo
- Luôn predict BEFORE update; accuracy cửa sổ trailing 100, checkpoints mỗi 50.
- Có accuracy và balanced accuracy (mean recall của cả hai lớp) để đọc dữ liệu
  lệch lớp. Window thiếu một lớp: balanced accuracy để trống, không tự cho là 1.
- V2 mặc định recovery_metric=balanced_accuracy, threshold=0.8, sustain=100:
  cần 100 cửa sổ liên tiếp >=0.8, tất cả cửa sổ hoàn toàn sau cuối transition.
  CLI --recovery-metric accuracy dùng cách v1 nếu cần kiểm tra hồi quy.
  Recovery v1 và v2 không được gộp so sánh khi khác metric.
- recovery_samples để trống khi chưa đạt; recovery_censored=True.
  No drift: recovery_applicable=False. Xem recovery_valid_window_count để phân
  biệt trường hợp thiếu lớp. Không loại runs censored rồi chỉ lấy trung bình
  recovery của runs thành công; báo cả tỷ lệ phục hồi và thời gian quan sát.
- pre_accuracy/pre_balanced_accuracy: toàn đoạn trước drift; post_*: toàn đoạn
  sau cuối transition, không phải giá trị điểm cuối đồ thị.
- old_fraction: số nghiệm đang giữ được sinh trước bắt đầu drift / tổng số giữ.
  Không phải tỷ lệ đóng góp vào từng prediction. Reservoir rỗng: để trống.
  mean_age từ lúc vector ra đời, không phải thời điểm được offer.
  Control none dùng mốc 50% làm mốc tuổi tham chiếu, không có drift thật.
- Hook _candidate_changed chỉ thêm metadata, không đổi sampler; có test tương đương.
- Mỗi dataset có 3 cặp hình PNG 300 DPI và SVG: rolling_accuracy,
  rolling_balanced_accuracy, old_fraction. Seed mean +/-1 SD, không phải CI.
  Thiếu lớp tạo gap; số seed có giá trị có thể giảm theo window, xem CSV gốc.
  Smoke 1 seed không có uncertainty band. Hai hình tổng hợp mới dùng style chung TV3; ảnh đường cong gốc giữ nguyên.

## Chạy PowerShell trong repo
Giải nén v2 ghi đè đúng runner, tests và file protocol này. Không xóa output v1.
Thêm dependency từ pyproject nếu môi trường còn thiếu:

    .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
    .\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_drift.py" -v
    .\.venv\Scripts\python.exe experiments/run_drift_analysis.py --smoke --datasets synthetic w8a sst2 --output results/lab2/drift-smoke-02

Smoke 1 seed, 18 trials paired, 90 dòng summary; real datasets cần Internet/cache.
Mỗi trial chạy 5 phương pháp. Đổi output nếu folder đã tồn tại.

Trước full: review defaults hoặc chốt tuning validation riêng, commit code.
Không chọn tham số theo test sau drift. Full có 5 seeds 42–46, 90 paired trials,
450 dòng summary; mỗi W&B run ghi cả 5 phương pháp:

    .\.venv\Scripts\python.exe -m wandb login
    .\.venv\Scripts\python.exe experiments/run_drift_analysis.py --datasets synthetic w8a sst2 --wandb-mode online --wandb-entity TEN_ENTITY --output results/lab2/drift-full-01

Runner đọc .env để hỗ trợ W&B config, không log secrets. Cần đúng entity và public
project wrs-reproduction-group8. Tags lab2-empirical-demo, weakness-drift, dataset.
Runner không tự sửa quyền project, không fallback offline. Trạng thái completed_online đã có trong CSV nhóm; quyền truy cập public và
artifacts cần kiểm tra riêng trước khi nộp. Lỗi giữa suite dừng chạy;
CSV có thể chỉ chứa trials đã xong, không được coi là đủ coverage.

## Bàn giao
Theory: tv1-theory.md; nội dung poster và câu hỏi bảo vệ: tv1-poster-handoff.md.
Bảng/hình: results/lab2/tv1-w1-review/; tái tạo bằng
`python scripts/summarize_tv1_w1.py` (không train, không upload W&B).
Đã có mean ± SD, 90 URL và kiểm tra coverage nội bộ; còn QA public/artifacts,
poster cuối và xác nhận của nhóm. Không đánh dấu hoàn tất chỉ từ status CSV.
