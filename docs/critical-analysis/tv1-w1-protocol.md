# TV1 — W1 starter: Concept drift / stale reservoir

## Trạng thái
Bản khởi đầu cho W1, không phải toàn bộ bàn giao TV1. Chỉ triển khai Gaussian;
chưa có w8a/sst2, chưa thay file tv1-theory.md, chưa chứng minh weakness trên
5 seeds công khai. Không sửa PAC/FSOL/WAT/reservoir hoặc tracking.py của nhóm.
Thử nghiệm cục bộ không thay bằng chứng W&B bắt buộc của môn.

## Giả thuyết
Sau drift, nghiệm có survival cao trong quá khứ có thể không còn phù hợp.
WAT có thể giữ nhiều nghiệm như vậy và phục hồi chậm hơn Base/EMA/Moving Avg.
Cần xem đồng thời chất lượng dự đoán và tỷ lệ nghiệm cũ; tương quan này tự nó
chưa chứng minh hoàn toàn quan hệ nhân quả. Không tuyên bố định lý sai khi phá i.i.d.

## Protocol đã đặt trước
- Gaussian 20 chiều, chuẩn hóa L2 từng mẫu. Nhãn A = sign(x @ teacher).
  Quy luật B đối nhãn A. Đây là stress test nhân tạo mạnh, không phải drift tự nhiên.
- No drift: A suốt luồng; Abrupt: đổi ở 50%; Gradual: xác suất lấy B
  tăng tuyến tính từ 0 lên 1 trong đoạn 50–70%.
- Cùng seed/scenario: mọi phương pháp nhận chính xác cùng X/y.
  Cùng seed: các kịch bản dùng cùng X, cùng nhãn A.
- Base PAC/FSOL; WAT Standard/Exponential (simple averaging); EMA;
  Moving Avg. K=64, C_err=1, eta=1, lambda=0.5.
  Đây là defaults chạy thử, chưa phải cấu hình đã tuning hoặc cấu hình Lab 1.
- EMA của repo: gamma=0.9 đặt trọng số vào vector HIỆN TẠI.
  Không được hiểu nhầm gamma=0.9 là 90% lịch sử.
- Dự đoán trước cập nhật. Không reset ở drift, không flush terminal candidate.
- Accuracy cửa sổ 100, checkpoint mỗi 50 mẫu.
- pre_accuracy: toàn đoạn A trước drift; post_accuracy: toàn đoạn B sau transition.
  early_post_accuracy: tối đa 500 mẫu đầu sau transition.
- Recovery: số mẫu từ cuối transition đến khi accuracy cửa sổ >=0.8
  trong 100 cửa sổ liên tiếp; cửa sổ phải hoàn toàn sau transition.
  Không đạt thì để trống recovery_samples, recovery_censored=True.
  No drift: recovery_applicable=False. Không lấy trung bình recovery bằng cách
  chỉ giữ những runs phục hồi thành công và bỏ các runs bị censor.
- Tỷ lệ nghiệm cũ: fraction của các nghiệm đang được GIỮ có thời điểm
  sinh vector < mốc bắt đầu drift. Nghiệm sinh trong gradual transition
  được phân loại riêng về thời gian theo quy tắc này, không coi tất cả là A/B.
  Mean age tính từ lúc vector được tạo, không phải lúc được offer vào reservoir.
  Control no-drift vẫn có mốc 50% để tham chiếu tuổi, không phải sự kiện drift thật.
- Quan sát chỉ đọc qua hook _candidate_changed; tests kiểm tra không đổi sampler.
  Tỷ lệ theo số lượng không đồng nghĩa tỷ lệ ảnh hưởng lên từng dự đoán.
- Biểu đồ: seed mean +/- 1 SD (không phải confidence interval);
  local 1-seed không có uncertainty band.

## Chạy Windows PowerShell từ thư mục repo
Dùng Python trong .venv; nếu chưa có môi trường, theo README repo.
Không cần W&B hoặc tải dataset cho smoke:

    .\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_drift.py" -v
    .\.venv\Scripts\python.exe experiments/run_drift_analysis.py --smoke --output results/lab2/drift-smoke-01

Thư mục output phải chưa tồn tại, lần chạy lại đổi hậu tố -02.
Smoke: 1.200 mẫu, seed 42, 2 learners × 3 kịch bản × 5 phương pháp.
Kết quả chính: drift_summary.csv, drift_curves.csv, drift_accuracy.svg/png (300 DPI);
mỗi trial có config, checkpoints, metrics. environment.json ghi commit, dirty,
versions và checksum source. Giữ nguyên cả folder khi chuyển kết quả cho nhóm.

Sau khi xem lại protocol, commit code trước lượt chạy chính thức.
Synthetic 6.000 mẫu, 5 seeds 42–46 (30 W&B runs paired, 150 dòng summary):

    .\.venv\Scripts\python.exe -m wandb login
    .\.venv\Scripts\python.exe experiments/run_drift_analysis.py --wandb-mode online --wandb-entity TEN_ENTITY --output results/lab2/drift-synthetic-01

Lệnh online tạo runs trong wrs-reproduction-group8, tags lab2-empirical-demo,
weakness-drift, synthetic. Cần đúng entity và project có chế độ public (runner
không tự sửa quyền chia sẻ). Không tự fallback offline khi lỗi. Đường online
chưa được xác minh trong phiên phát triển vì chưa có tài khoản W&B của nhóm.

## Các việc còn lại theo phân công
1. Viết tv1-theory.md: strengths có nguồn, assumptions, Thm 1–4, W1, future direction.
2. Chốt/tuning trên luồng validation riêng, không chọn tham số theo test sau drift.
3. Bổ sung w8a/sst2 dùng loader nhóm; định nghĩa drift nhân tạo, lưu provenance.
4. Chạy đủ 5 seeds và kiểm tra links W&B public.
5. Đồng bộ style với scripts/plot_lab2_style.py khi Mạnh cung cấp.
6. Bàn giao hình + text 60–80 từ + URLs, không chỉ gửi CSV.
