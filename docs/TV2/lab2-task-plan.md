# TV2 Lab 2 — Complexity, W2 và Poster

**Cập nhật tài liệu 04/12/2026:** phần tổng hợp đã có trên main a8caf80. W1 + W3 là đề xuất chờ cả nhóm review, W2 có ở README; hiện để nguyên poster, không tính phác thảo AI là bản chính thức hoặc giao Nguyên làm toàn bộ. Tùng review phần phương pháp/W2 và chủ trì ghép theo phân công chung. Xem [việc còn lại](../milestone3-remaining-tasks.md) và [luồng giải thích](../poster-workshop.md). Đã xác định reportable=False được runner gán cố định cho cả smoke/full; xem tv2-complexity.md. Public access, thực hành PowerPoint, buổi nói thử và nộp Moodle vẫn chưa được xác nhận. Snapshot 28–29/11 bên dưới là lịch sử.


Cập nhật ngày 28/11/2026. TV2 là Tùng, phụ trách phê bình formulation/complexity,
thí nghiệm W2 và chủ trì poster. Đây là kế hoạch tiếp nối Lab 1, không phải yêu
cầu chạy lại toàn bộ reproduction 16 datasets.

Nguồn phân công do người dùng cung cấp, lưu nguyên văn tại
[bản gốc Lab 2](../requirements/lab2-task-distribution-2026-11-28.txt).
Yêu cầu giảng viên về thực nghiệm và poster được người dùng bổ sung ngày 28/11,
lưu tại [Empirical Demonstration và Poster](../requirements/lab2-empirical-demonstration-poster.txt).
Poster phải là một file PPTX, đúng một slide A2 dọc; đặt lập luận lý thuyết cạnh
bằng chứng tương ứng; mọi số liệu nhóm có W&B run truy xuất được. Nếu có hơn hai
weakness đã được chứng minh cả lý thuyết lẫn thực nghiệm, chọn hai nổi bật nhất
đưa lên poster, phần còn lại vào README cùng evidence.
Các mục “đề xuất kỹ thuật” bên dưới là phân tích để thực thi, không phải nội dung
đã được nhóm chốt hoặc kết quả đã đo.

## 1. Trách nhiệm và sản phẩm bắt buộc

| Phần việc | Nội dung | Bàn giao |
|---|---|---|
| Phê bình phương pháp | Survival proxy, exp(s), VZ; complexity và khả năng tổng quát | `docs/critical-analysis/tv2-complexity.md` |
| Weakness 2 | RAM O(KD); chi phí tổng hợp ensemble khi online inference dày O(PKD) | Giả thuyết có thể kiểm nghiệm, số liệu và giới hạn kết luận |
| Future Direction 2 | Incremental Running-Sum / Sparse Reservoir | Giải thích lợi ích, đánh đổi; đối chứng Incremental-Sum trong W2 |
| W2 | WAT vs Incremental-Sum WAT vs EMA; w8a, real-sim và synthetic; K={1,4,16,64,256}; thay đổi D và tần suất suy luận; seeds 42–46 | `experiments/run_scaling_analysis.py`, `tests/test_scaling.py` |
| Evidence W2 | Peak allocation qua tracemalloc, wall-clock time; CSV và 1–2 biểu đồ | `results/lab2/scaling_summary.csv`, SVG hoặc PNG 300 DPI; public W&B tags `lab2-empirical-demo`, `weakness-scaling` |
| Poster chung | Chủ trì thiết kế, ghép evidence từ cả nhóm và sửa sau review | `poster/poster_a2.pptx`, đúng 1 slide Portrait A2, 420×594 mm |

Sparse Reservoir là hướng phát triển cần phân tích; bản phân công không yêu cầu
thêm một nhánh benchmark sparse đầy đủ vào W2. Không tự mở rộng scope sau freeze.

## 2. Phân tích phần phê bình

### Yêu cầu giảng viên bổ sung ngày 28/11

Nguồn: [Critical Analysis](../requirements/critical-analysis-2026-11-28.txt) và
[Experimental Reproduction](../requirements/experimental-reproduction-2026-11-28.txt).
Đọc cùng [Empirical Demonstration](../requirements/lab2-empirical-demonstration-poster.txt).

Critical Analysis là phê bình lý thuyết; Empirical Demonstration thiết kế thí
nghiệm kiểm chứng các hạn chế đã lập luận. Không lấy một lỗi tối ưu code riêng
của nhóm làm bằng chứng rằng định lý của paper sai. Phân biệt rõ tính chất phương
pháp, giả định mô hình tính toán và chi phí implementation hiện tại.

Toàn nhóm cần ít nhất **3 strengths, 2 limitations lý thuyết, 2 future directions**:
mỗi strength có dẫn chứng từ paper hoặc reproduction; mỗi limitation có lập luận
và phát biểu đủ rõ để thiết kế thí nghiệm; mỗi direction trả lời một limitation
cụ thể. Đây là yêu cầu chung, không bắt TV2 tự nhận thêm toàn bộ phần TV1/TV3.

TV2 phải rà survival như surrogate, exp(s), VZ và side effects; chỉ rõ điều kiện
để complexity cạnh tranh, chi phí hardware bị che và phạm vi generality ngoài
PAC/FSOL. TV1 dẫn dắt hidden assumptions và soundness Theorems 1–4; TV2 phối hợp
đối chiếu các claim với điều kiện chứng minh khi viết phần poster chung.

Trước authoring poster, lập bảng evidence theo cấu trúc:
`claim → giả định/lập luận → thí nghiệm/chỉ số → kết quả thật → W&B URL → giới hạn`.
Không trình bày giả thuyết W1/W2 như hạn chế đã được thực nghiệm chứng minh khi
chưa có runs. Nếu hơn hai weakness có cả lý thuyết và evidence, chọn hai đáng
chú ý nhất cho poster, chuyển các weakness đã chứng minh còn lại vào README.

Quy tắc reproduction tiếp tục áp dụng cho W2:

- Core tự hiện thực từ mô tả paper; code tác giả chỉ đọc/chạy/so sánh, không copy.
- Python >=3.9; docstrings purpose/parameters/returns; seeds cố định, config và
  môi trường đủ tái chạy. Thư viện phụ trợ được tái sử dụng có ghi nguồn trong README;
  gói ngoài scientific stack phải giải thích lý do.
- Dữ liệu thật tải/reconstruct bằng code từ HF/Kaggle, ưu tiên nguồn public sẵn có;
  synthetic ghi đủ generator/seed/config để tái tạo.
- Mọi experiment được tracking cùng một public W&B project; tags Lab 2 tách Lab 1.
  README ánh xạ experiment → script/notebook → run URLs → kết quả một dòng.
- Khi có số tham chiếu phù hợp, đặt số nhóm cạnh số paper và relative deviation;
  giải thích khác biệt môi trường/config/randomness/hardware. Không bịa số paper
  cho benchmark W2 mới, không gọi baseline Incremental-Sum là số liệu paper.
- Khi so code tác giả, giữ provenance riêng và xác định điểm diverge; không biến
  việc so code thành core copy. Commit history và artifacts phải phản ánh công việc thật.

- Survival proxy: đếm Passive khi hinge loss bằng 0, không chỉ đúng nhãn. Survival
  là tín hiệu chất lượng chịu ảnh hưởng của stream, margin và ngẫu nhiên; không
  đồng nhất trực tiếp với test accuracy. Phối hợp TV1 để không lặp phần drift W1.
- exp(s): ưu tiên mạnh candidate sống lâu, vẫn là sampling; cần số học log-space.
  Không khẳng định Exponential luôn tốt hơn hoặc kém hơn Standard.
- VZ: đa số nghiêm ngặt theo số candidate có zero tại tọa độ; có thể giữ sparsity
  nhưng không bảo đảm cải thiện accuracy. Không phải majority voting nhãn.
- Complexity: dense reservoir giữ tối đa K vector D chiều nên O(KD). Nêu cả
  bộ nhớ tạm, active learner và state bổ sung, không chỉ kích thước reservoir.
- Generality: phân biệt PA learners, modified WAT cho non-PA và giả định lý thuyết;
  không mở rộng bảo đảm i.i.d. sang mọi stream.

## 3. Giả thuyết W2 và thiết kế đo đề xuất

H1: với dtype và D cố định, dung lượng dense reservoir tăng gần tuyến tính theo
số candidate thực tế m<=K. Phải bảo đảm có đủ candidate để fill K, hoặc báo rõ m.

H2: implementation hiện tại tổng hợp lại O(mD) mỗi lần `get_weights()`/predict.
Khi số lần tổng hợp P tăng, phần này có thể trở thành bottleneck.
Đây là chi phí của cách hiện thực và lịch gọi API, không phải cận bắt buộc của mọi WAT.

H3: running-sum giảm quét lại reservoir khi predict, nhưng dời chi phí sang lúc
thêm/thay candidate và cần O(D) state bổ sung. Sparse reservoir chỉ tiết kiệm
khi đủ thưa và có thể mất lợi thế sau averaging; đây là hướng cần đánh giá.

### Quy ước phải chốt trước full run

- P là tổng số lần yêu cầu suy luận/tổng hợp trong một run. Ghi thêm
  `predict_every` hoặc tỷ lệ yêu cầu để mô tả tần suất; không dùng hai nghĩa lẫn nhau.
- Phân biệt tổng hợp O(PKD) với dot-product O(PBD) cho batch B mẫu dense.
  Dùng cùng workload inference cho các phương pháp; không chỉ đo aggregate rồi
  gọi đó là toàn bộ latency suy luận.
- D trên w8a/real-sim vốn cố định. D sweep đề xuất làm chính trên synthetic;
  nếu padding/projection/feature selection dữ liệu thật phải lưu phép biến đổi.
- Chốt learner, WS/AS/VZ, EMA gamma, chiều synthetic, độ dài stream, lịch predict,
  số lặp timing và budget trước full run. Bản phân công chưa ấn định các giá trị này.
- Dùng cùng dữ liệu, stream, base hyperparameters và RNG reservoir cho cặp WAT /
  Incremental-Sum; thay đúng cơ chế aggregation. Ghi config, seed, commit,
  môi trường, thiết bị, dtype và metadata dữ liệu.

### Chỉ số và cách tránh đo sai

- Ghi peak tracemalloc theo yêu cầu, gọi đúng tên “peak traced allocations”.
  Không mặc định nó bao phủ mọi native allocation hoặc đồng nghĩa process RAM.
- Đề xuất ghi thêm peak process RSS và bytes của các vector resident. Không
  đánh đồng dung lượng state với peak RAM của tiến trình; baseline/delta RSS cần
  mô tả rõ. Chạy từng cấu hình trong process riêng nếu cần so sánh peak công bằng.
- Tách train/update, ensemble aggregation, dot-product/inference và end-to-end
  wall-clock; loại tải dữ liệu, vẽ hình, W&B khỏi đoạn timing thuật toán.
- Benchmark bản gốc phải gọi API giống cách dùng thực tế; không lén cache riêng
  cho baseline. Bản tối ưu phải tính cả chi phí duy trì running-sum khi update.
- Với Weighted Average exponential, chạy tổng có thể bị overflow/drift: cần
  chuẩn hóa ổn định và kiểm tra sai số so với aggregate gốc.
- Với VZ, running-sum đơn thuần chưa đủ: cần duy trì zero counts và áp dụng mask
  trên bản copy. Ensemble empty, all-zero weights và terminal candidate phải
  giữ cùng quy ước với WAT hiện tại.

## 4. Kiểm thử và tiêu chí hoàn thành W2

- [ ] Tests xác nhận ensemble bản gốc và running-sum khớp trong tolerance qua
  insert/reject/replace, Standard/Exponential, Simple/Weighted và VZ theo phạm vi
  đã chọn; không alias hoặc mutate snapshot/base.
- [ ] Cùng seed/stream cho cùng lựa chọn reservoir; predict không tiêu thụ RNG.
- [ ] Tests cho empty/all-zero/terminal; giá trị đo hữu hạn và schema đầy đủ.
  Không dùng ngưỡng thời gian mong manh làm unit test; hiệu năng là benchmark.
- [ ] Smoke 1 seed chạy thông, kiểm tra timing và allocation trước 5 seeds.
- [ ] Full W2 seeds 42–46, dữ liệu và config truy xuất được, không trộn smoke với full.
- [ ] CSV tổng hợp kèm số trials, độ phân tán, trạng thái fail/skip và giới hạn RAM.
- [ ] 1–2 plots có đơn vị, legend/error bars rõ; dùng style chung khi TV3 bàn giao.
- [ ] W&B online public đúng project `wrs-reproduction-group8`, đủ hai tags W2;
  bàn giao run URLs cho TV3 lập `results/lab2/run-index.csv`.
- [ ] Nội dung critique và future direction đi theo kết quả, không ép ra speedup.

## 5. Poster và phối hợp nhóm

TV1 bàn giao theory/3 strengths/W1/Future Direction 1 và duyệt toàn bộ học thuật,
ký hiệu, citation IEEE. TV3 bàn giao W3, tracking tags, plot style, kiểm tra số liệu
và public URLs; cập nhật README, checklist, run-index và chạy QA code toàn nhóm.
TV2 tổ chức bố cục, ghép nội dung và sửa poster sau review, không tự kết luận hộ
W1/W3 khi chưa có evidence.

Poster có Header, 3 Strengths, 2 trục weakness/future direction được nhóm chọn
sau khi so W1/W2/W3; trục còn lại vào README. Không mặc định W2 chắc chắn được
chọn vì TV2 là poster lead. Mỗi khối text bàn giao khoảng <=60–80 từ; biểu đồ SVG
hoặc PNG 300 DPI, link/mã W&B hoặc QR dưới từng biểu đồ, IEEE ở chân poster.
Không dùng hình chụp/copy từ paper.

Trước nộp: đúng 1 slide A2 dọc; xuất PDF A2 để kiểm tra ở 100%, không mờ/tràn lề/
overlap; TV3 đối chiếu từng số và mở từng link ẩn danh; pytest/check_repository
pass và merge sạch. Nộp Moodle thuộc bước bàn giao riêng, không coi file trong
repo là đã nộp. Cả nhóm luyện 5 phút; Tùng cần giải thích W1 và Theorems 1–4.

## 6. Lịch theo bản phân công

| Ngày 2026 | Mốc TV2 |
|---|---|
| 27/11, 22:00 | Chốt dàn ý, nhận tracking/style từ TV3; khung script W2 |
| 28/11, 22:00 | Script + tests; smoke 1 seed; khung poster A2 |
| 29/11, 20:00 | Họp hard freeze, chọn 2 trục thuyết phục nhất |
| 29/11, 23:00 | Đủ 5 seeds, CSV/plots/URLs public; không mở thí nghiệm mới |
| 30/11, 22:00 | Poster hoàn chỉnh khoảng 95%, TV1 review, TV3 QA |
| 01/12 | QA cuối, sửa poster; nộp trước deadline ít nhất 3 tiếng; luyện bảo vệ |

01/12 là mốc nộp trong bản phân công này; giờ nộp và deadline chính thức phải
đối chiếu Moodle, không suy từ kế hoạch FeCAM hay tài liệu học kỳ cũ.

## 7. Snapshot checkout ngày 28/11/2026 và bước tiếp theo

- Đã có `src/wat/reservoir.py`, `wat.py` và tests WAT từ Lab 1.
- `get_weights()` hiện gọi aggregate lại; chưa có running-sum trong wrapper.
- Chưa thấy `experiments/run_scaling_analysis.py`, `tests/test_scaling.py`,
  `docs/critical-analysis/tv2-complexity.md` hoặc `poster/poster_a2.pptx` khi kiểm kê.
- Chưa thấy `scripts/plot_lab2_style.py`; tracking.py chưa có tham số tags.
- `slides/summary.pptx` có thay đổi chưa commit. Không ghi đè hoặc gộp vào commit
  tài liệu TV2 nếu chưa được yêu cầu.
- Đây là kiểm kê file, không phải xác nhận Lab 2 đã/chưa chạy ở máy hoặc nhánh khác.

Người dùng đã yêu cầu thực hiện nhiệm vụ TV2 và làm poster ngày 28/11/2026;
không còn giới hạn chỉ phân tích/lưu kế hoạch. Yêu cầu đích là
`poster/poster_a2.pptx`, dùng skill `ppt master` theo chỉ định người dùng.

Skill `ppt-master` v6.10.0 đã được người dùng chỉ nguồn trên Desktop và cài dùng
chung tại `C:/Users/Tung/.codex/skills/ppt-master` ngày 28/11/2026. Kiểm tra
`scripts/attribution_guard.py` của bản nguồn và bản cài đều exit 0. Dùng
`C:/Users/Tung/.codex/skills/ppt-master/SKILL.md` cho authoring poster theo yêu cầu;
đọc route và các gate của skill trước khi tạo poster. Các dependencies tùy chọn
chưa được cài thêm hàng loạt; kiểm tra theo route khi sử dụng.
Tiến độ thực thi 28/11: đã có `src/wat/incremental.py` (Simple Average,
Standard/Exponential sampling, VZ), runner `experiments/run_scaling_analysis.py`,
`tests/test_scaling.py`, `scripts/summarize_scaling.py`, critique
`docs/critical-analysis/tv2-complexity.md` và hướng dẫn `docs/TV2/w2-running.md`.
Toàn suite pass 57 tests và 4 subtests sau khi bổ sung dependencies vào
`tmp/lab2-deps` (thư mục bị ignore, không đổi site-packages chung).
Smoke 10 configurations thành công tại `results/lab2/smoke-w2-verified`, plots
development tại `results/lab2/smoke-w2-plots`. Không dùng làm evidence nộp.
Lượt smoke đầu ở `results/lab2/smoke-w2` thất bại do sandbox named pipes,
được giữ nguyên failed record; lần verified chạy ngoài sandbox đã thành công.
Full 550 runs chưa chạy: W&B chưa có credential khi kiểm tra boolean; cần
`wandb login` cục bộ, không gửi API key vào chat. Dependencies optional đã cài
vào thư mục tạm nhưng chưa thay lockfile môi trường thực nghiệm.
Chưa có evidence Lab 2 W1/W3 trong checkout. Không tự nhận hai weakness đã được
chứng minh bằng thực nghiệm. Workspace poster đã init/import nguồn qua ppt-master:
`poster/poster_a2_20261128`.

Người dùng đã giao quyền thiết kế bằng “hãy thiết kế đi” ngày 28/11. Đã dùng
ppt-master xuất `poster/poster_a2.pptx`: 1 slide, đúng 420×594 mm, tiếng Việt,
native editable text/layout, scientific plots 300 DPI, 25 W&B URLs Lab 1 trong
notes. Đã render và rà soát; preview `poster/poster_a2_preview.png`.
Spec/lock và postflight report trong workspace; quality gate không có lỗi chặn,
còn hai advisory về style redundancy và fractional canvas cho A2 chính xác.
Đây là **bản nháp thiết kế**, có nhãn rõ trên poster: W1 chưa bàn giao evidence,
W2 full online chưa chạy. Không dùng số smoke local làm kết quả nộp.
Xem `poster/README.md` trước cập nhật. Chưa QA trực tiếp PowerPoint/PDF A2.

Theo yêu cầu trực quan hóa, đã làm `poster/poster_a2_v2.pptx` riêng: ba sơ đồ
native editable với chú thích, một biểu đồ hai số accuracy Lab 1 có nguồn,
giữ A2 và nhãn draft. Source/workspace/preview được ghi trong `poster/README.md`.

Ngày 29/11, đã làm `poster/poster_a2_v3.pptx` theo bốn mẫu poster người dùng gửi,
tham khảo hướng dẫn NIH/Penn State và khảo sát font hỗ trợ tiếng Việt từ nguồn
Google Fonts chính thức. Chọn Be Vietnam Pro; lưu TTF/OFL trong `poster/fonts/`,
cài cho tài khoản Windows hiện tại nhưng chưa nhúng font vào PPTX. V3 dùng lưới
bất đối xứng cho bối cảnh/phương pháp và điểm mạnh/evidence, hai khối W1/W2 phía
dưới; giữ nguyên V1/V2. Workspace `poster/poster_a2_v3_20261129` lưu spec/lock,
nguồn nghiên cứu thiết kế, SVG, notes và postflight. Package xác nhận 1 slide
420×594 mm, 75 native text runs, 6 links và notes. Đã render PPTX và rà toàn trang;
SVG gate 0 lỗi chặn; check_repository và diff check pass. Preview:
`poster/poster_a2_v3_preview.png`. Chưa QA trực tiếp PowerPoint hoặc proof PDF A2.
Không chạy thêm thực nghiệm trong lần sửa thiết kế này. V3 vẫn có nhãn draft:
W1/W2 Lab 2 chưa đủ evidence. W2 chi phí implementation không được tính thay
cho yêu cầu hạn chế lý thuyết thứ hai; nhóm vẫn cần chọn trục cuối theo W1/W2/W3.

Lần tiếp theo: đọc lại trạng thái skill và checkout; chốt workload/matrix W2;
hiện thực bản đối chứng đúng semantics; tests và smoke trước full run; tạo poster
với evidence thật theo yêu cầu đã lưu. Cập nhật tiến độ thực tế khi có kết quả.
