# Poster A2

## Phiên bản thiết kế v3 — 29/11/2026

Mở `poster_a2_v3.pptx`; preview là `poster_a2_v3_preview.png`.
V3 tham khảo bốn mẫu người dùng gửi: masthead gọn, tiêu đề mục xanh nhạt,
cột hẹp cho bối cảnh/điểm mạnh và vùng rộng cho sơ đồ/kết quả; hai khối W1/W2
đặt song song phía dưới. Không sao chép logo, affiliation hoặc nội dung khoa học
của mẫu. Tham khảo thêm NIH/Penn State và nguồn font chính thức được lưu trong
`poster_a2_v3_20261129/sources/design-research.md`.

Font dùng **Be Vietnam Pro** Regular/SemiBold/Bold; đã kiểm tra glyph tiếng Việt.
TTF và giấy phép OFL trong `fonts/`. Font đã được cài cho tài khoản Windows
hiện tại; **chưa nhúng font vào PPTX**, máy khác cần cài các TTF để giữ bố cục.
`Open Sans` và `Noto Sans` là các phương án thay thế đã khảo sát, chưa áp dụng.

Kiểm tra thực tế: 1 slide A2 dọc **420×594 mm**, 75 native text runs,
6 external links và 1 trang speaker notes. Theme xác nhận Be Vietnam Pro.
Đã render từ PPTX và rà toàn trang, không thấy chữ tràn hay hình chồng nhau;
chưa kiểm tra trực tiếp PowerPoint Slide Show hoặc proof PDF A2. SVG gate có
0 lỗi chặn; còn advisory cho fractional viewBox để giữ A2 chính xác và font
không thuộc bộ Office mặc định. `check_repository.py` và `git diff --check` pass.

Nguồn tái tạo: `scripts/build_poster_v3.py`, workspace
`poster_a2_v3_20261129/`. Sơ đồ/chữ chỉnh sửa được; biểu đồ đo là PNG 300 DPI.
V1/V2 giữ nguyên. V3 vẫn là **bản nháp thiết kế**: số liệu là Lab 1, W1/W2 Lab 2
chưa đủ evidence; chi phí tổng hợp lại của implementation không thay thế một
hạn chế lý thuyết thứ hai. Không coi bản này là đã đạt điều kiện nộp workshop.

## Phiên bản trực quan v2

`poster_a2_v2.pptx` giữ nguyên v1 và tăng phần minh họa: pipeline stream → learner
→ snapshot → reservoir → predictor; phân phối trước/sau drift; quét K vectors so
với running-sum. Sơ đồ, mũi tên và chú thích là native PowerPoint objects có thể
chỉnh sửa, không phải một ảnh chụp toàn poster. Sơ đồ drift là minh họa lý thuyết,
không phải dữ liệu đã đo.

Biểu đồ duy nhất hiển thị PAC 60.23% vs PAC-WRS 96.45% ở W8A/30% nhiễu train,
mean và min/max 5 trials; năm liên kết W&B theo seed. Khổ 1 slide A2 dọc chính xác.
Preview: `poster_a2_v2_preview.png`; nguồn authoring:
`scripts/build_poster_v2.py`, workspace `poster_a2_v2_20261128/`.
V2 vẫn mang nhãn draft vì evidence Lab 2 W1/W2 chưa đầy đủ.

`poster_a2.pptx` là bản nháp thiết kế một slide, đúng **420×594 mm**, có native
PowerPoint text/layout, hai hình dữ liệu 300 DPI và speaker notes. Preview nằm
ở `poster_a2_preview.png`. Không coi đây là bản empirical demonstration đủ điều
kiện nộp: evidence W1 và W2 full online vẫn chưa hoàn tất trong checkout.

## Nội dung và nguồn

- Ba strengths từ paper, có điều kiện: không cần holdout chọn candidate;
  bounded theo T khi K,D cố định; một vector predictor sau aggregation.
- Hình Lab 1 W8A PAC noise từ `results/batch1/summary.json`: mean và min/max
  năm seeds 42–46. Năm link trên poster mở run đại diện từng mức nhiễu;
  đủ 25 URLs nằm trong speaker notes và `sources/evidence-index.csv` của workspace.
- W1: i.i.d./stale reservoir là lập luận lý thuyết; phần kiểm chứng được ghi chờ.
- W2: curve bộ nhớ là phép tính 8KD bytes, trục K tuyến tính, GB thập phân;
  không trình bày như peak RAM đo được. Nêu running-sum và điều kiện đánh đổi.
- Nhãn draft hiển thị ngay dưới header; không chèn số smoke thiếu W&B.

## Tái tạo và kiểm tra

Workspace dùng `ppt-master` v6.10.0: `poster_a2_20261128/` gồm Design Spec,
execution lock, scientific plot sources, SVG, notes và postflight report.
Người dùng giao toàn quyền thiết kế ngày 28/11/2026; quyết định được lưu ở
`analysis/delegated-design.md`, không tạo receipt xác nhận giả.

`scripts/build_poster_ppt_master.py --stage plan` chuẩn bị spec và nguồn;
`--stage svg` author SVG. Sau đó chạy validation/calibration, SVG quality gate,
split notes, finalize preview và export qua các lệnh của skill.

PPTX đã render để rà soát; kiểm tra package xác nhận 1 slide, đúng A2,
59 text runs và 6 external links. Chưa xác nhận Slide Show trực tiếp trong
Microsoft PowerPoint hoặc proof PDF A2.

Hai cảnh báo không chặn export: style declarations dư và viewBox fractional
để khớp chính xác kích thước vật lý A2. Không làm tròn canvas sang kích thước khác.

Trước bản nộp: ghép evidence Lab 2 thật và public W&B URLs theo từng issue,
chọn hai weakness nổi bật sau đối chiếu W1/W2/W3, review học thuật, QA số liệu/link
ẩn danh, proof PDF A2 và bỏ nhãn draft chỉ khi các điều kiện đó hoàn tất.
