> **Phạm vi 04/12:** Bản cập nhật này chỉ sửa tài liệu và tổng hợp bằng chứng. Để nguyên poster. Các bản AI/phác thảo giữ riêng chỉ để tham khảo, không phải poster chính thức hoặc phần Nguyên đã nhận làm thay cả nhóm. W1 + W3 là đề xuất chờ nhóm chốt.

# TV1 — Nội dung ghép poster và chuẩn bị vấn đáp

**Người phụ trách:** Hà Huy Nguyên. **Cập nhật:** 04/12/2026.

Đây là nội dung bàn giao của TV1 để cả nhóm cùng dùng, không phải cam kết Nguyên làm toàn bộ poster. Nội dung đã đối chiếu với main a8caf80 và paper; không chạy lại thí nghiệm. Các khối chữ dưới đây ngắn hơn 80 từ/khối (đếm theo khoảng trắng, không tính dòng nguồn). Có thể rút gọn thêm khi ghép A2.

## 1. Ba khối strengths

### S1 — Giảm tác động của nhiễu nhãn

WAT tận dụng survival sẵn có để lựa chọn nghiệm. Trên w8a/PAC với 30% nhiễu nhãn train, accuracy test sạch tăng từ **60,23 ± 11,12%** lên **96,45 ± 0,25%** qua 5 seeds. Kết quả cho thấy lợi ích ổn định trong cấu hình này; không có nghĩa survival luôn phản ánh đúng risk.

Nguồn [Lab 1]: [theory mục 1.1](tv1-theory.md#11-lựa-chọn-nghiệm-tận-dụng-thông-tin-có-sẵn-trong-luồng-học), đủ 5 URLs cạnh số liệu; `evidence-matrix.csv`, hàng `S1-PAC-noise`. Không đổi thành balanced accuracy.

### S2 — Chủ động giới hạn lịch sử lưu trữ

Reservoir lưu tối đa K nghiệm, nên bộ nhớ không tăng theo độ dài luồng khi K và D cố định. Lab 1 w8a/PAC đạt accuracy **98,11%** với K=1 và **98,23%** với K=64. Đây là kết quả với budget hữu hạn; chi phí lưu vector đặc vẫn là **O(KD)**, không phải ít RAM trong mọi trường hợp.

Nguồn [1, Algorithm 1] và [Lab 1]: [theory mục 1.2](tv1-theory.md), mean 5 seeds, Standard/simple/no VZ; `evidence-matrix.csv`, `S2-K1` và `S2-K64`. SD và cả 5 URLs nằm trong theory. Accuracy không đo bộ nhớ; không gắn số RAM suy ra thành peak RAM thực nghiệm.

### S3 — Dùng lại được với hai learner tuyến tính

WAT đã được tích hợp với PAC và FSOL. Trên w8a/FSOL với 30% nhiễu nhãn train, accuracy test sạch tăng từ **61,07 ± 15,59%** lên **96,55 ± 0,28%** qua 5 seeds. Các vector có thể gộp thành một predictor tuyến tính; chi phí aggregation vẫn phải tính riêng, chưa có bằng chứng suy luận nhanh hơn K lần.

Nguồn [1, Algorithm 1] và [Lab 1]: [theory mục 1.3](tv1-theory.md); `evidence-matrix.csv`, `S3-FSOL-noise`. Không suy rộng kết quả hai learner sang mọi mô hình online.

## 2. W1 — lý thuyết, phép thử, bằng chứng, hướng phát triển

### W1 — Survival quá khứ có thể lỗi thời

Các cận rủi ro dựa trên phân phối cố định; survival cao trong quá khứ không bảo đảm phù hợp sau drift. Khi đảo nhãn giữa luồng Gaussian, balanced accuracy sau drift của PAC là **93,59 ± 0,47%** với Base, nhưng **7,36 ± 7,39%** với WAT Standard, qua 5 seeds. Đây là giới hạn thích nghi trong stress test, không phải bác bỏ định lý i.i.d.

Nguồn [1, Sec. 3.2 và 5] và [Lab 2/W1]: `evidence-matrix.csv`, `W1-synthetic-pac-abrupt-base` và `W1-synthetic-pac-abrupt-wat-standard`. Cùng 5 paired run URLs ở mục 3 dưới đây.

### Future direction #1 — Quên có kiểm soát

Kết hợp survival với độ mới của nghiệm, hoặc thay một phần reservoir khi phát hiện drift, để giảm ảnh hưởng của thành tích đã lỗi thời. Cần kiểm tra cả luồng không drift và quy luật lặp lại để tránh quên quá nhanh. Đây là hướng đề xuất; nhóm chưa chạy thí nghiệm chứng minh cải tiến này hiệu quả.

Nguồn: suy luận từ W1; không gắn nhãn “đã cải thiện” hoặc tạo số gain giả.

## 3. Hình và run URLs đặt cạnh hình

**Hình chính khuyến nghị:** [PNG synthetic](../../results/lab2/tv1-w1-review/w1-synthetic-control-drift.png), [SVG](../../results/lab2/tv1-w1-review/w1-synthetic-control-drift.svg). Có cả no-drift để tránh chỉ đưa một tình huống bất lợi. Nếu chỗ hẹp có thể chỉ giữ panel PAC, nhưng vẫn nêu rõ learner và dẫn nguồn.

**Hình bổ sung:** [PNG real features](../../results/lab2/tv1-w1-review/w1-real-abrupt.png), [SVG](../../results/lab2/tv1-w1-review/w1-real-abrupt.svg). Dùng appendix README hoặc trao đổi tại workshop nếu poster chật. Không so trực tiếp với test accuracy Lab 1.

**Caption đề xuất:** Balanced accuracy trên toàn đoạn sau transition; ở no-drift là nửa sau luồng. Mỗi trial dài 6.000 mẫu; 5 seeds 42–46; error bars ±1 sample SD. Drift nhân tạo bằng đảo nhãn. Nguồn: W1 online, bảng tổng hợp và run URLs. Dấu ± không phải confidence interval.

Tất cả phương pháp của cùng dataset/learner/scenario/seed nằm trong **một run**. Với hình synthetic/PAC/abrupt, các URL sau dẫn đồng thời Base, WAT và đối chứng; không đếm thành 5 runs cho 5 phương pháp.

- Seed 42: [run e6arr4qu](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/e6arr4qu)
- Seed 43: [run s2rxkdnt](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/s2rxkdnt)
- Seed 44: [run zyxn8mxu](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/zyxn8mxu)
- Seed 45: [run j4t65ksa](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/j4t65ksa)
- Seed 46: [run wdlv1c07](https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/wdlv1c07)

Các nhóm khác trong hình: [90 URLs đầy đủ](../../results/lab2/tv1-w1-review/w1-run-links.csv), [90 hàng cấu hình tổng hợp với 5 URLs/hàng](../../results/lab2/tv1-w1-review/grouped.csv), [evidence matrix](../../results/lab2/tv1-w1-review/evidence-matrix.csv). Khi ghép poster, dẫn link cạnh hình tới đúng nhóm runs; QR chỉ trỏ vào project chung không thay thế mapping số liệu.

## 4. Luồng nói W1 khoảng 60–90 giây

“Ở phần trước, survival giúp nhóm giữ những nghiệm ổn định trên dữ liệu cũ. Nhưng nếu quy luật đổi thì thành tích đó có còn đáng tin không? Nhóm kiểm tra bằng cùng một luồng Gaussian, so sánh không drift với đảo nhãn đột ngột và từ từ. Mỗi phương pháp dự đoán trước khi thấy nhãn rồi mới cập nhật, chạy đủ 5 seeds.

Nhìn cột không drift, WAT hoạt động tốt. Sau đổi quy luật, PAC nền đạt khoảng 93,59% balanced accuracy còn WAT Standard chỉ khoảng 7,36%. EMA và moving average cũng được giữ trong hình để có đối chứng dùng thông tin gần đây. Như vậy, lợi ích ổn định không tự chuyển thành khả năng thích nghi.

Nhóm chưa kết luận mọi dạng drift đều làm WAT thất bại. Đây là đảo nhãn nhân tạo; để chứng minh nguyên nhân riêng là nghiệm cũ, còn phải xem lịch sử reservoir và chạy can thiệp reset hoặc decay. Hướng tiếp theo là cho survival đi cùng cơ chế quên có kiểm soát.”

## 5. Câu hỏi cần trả lời khi bảo vệ

| Câu hỏi | Câu trả lời trọng tâm |
|---|---|
| Survival là số dự đoán đúng à? | Trong validity analysis 0–1 là chuỗi đúng trước lỗi; implementation PAC/FSOL đếm bước hinge loss bằng 0. Đúng nhãn nhưng margin thiếu vẫn có thể cập nhật. |
| W1 chứng minh định lý sai? | Không. Drift phá giả định phân phối cố định. Kết quả chỉ cho thấy cần thận trọng khi dùng ngoài giả định. |
| Có chắc nghiệm cũ gây ra độ giảm? | Cơ chế phù hợp giả thuyết, nhưng bảng BA một mình chưa cô lập nhân quả. Cần checkpoints old_fraction và thử can thiệp thay reservoir. |
| Tại sao BA chứ không accuracy? | BA lấy trung bình recall hai lớp; accuracy có thể cao chỉ vì đoán lớp đông. W8A lệch lớp nên cần đọc BA. |
| 7,36% là accuracy tại mẫu cuối? | Không. Đó là BA toàn đoạn sau drift của từng seed, rồi mean qua 5 seeds. Không phải trung bình rolling windows. |
| ±7,39 có nghĩa gì? | Sample SD giữa 5 seeds, không phải standard error, CI hay sai số so với paper. |
| Không phục hồi thì mất bao lâu? | Chưa quan sát được trong thời gian còn lại; giữ censored. Không cho bằng 0 và không bỏ seed thất bại. |
| Không drift có phục hồi không? | Chỉ số này không áp dụng. `recovery_applicable=False` không phải thành công. |
| Có bao nhiêu run W1? | 90 paired runs, mỗi run có 5 phương pháp; CSV 450 hàng. |
| Exponential có tự quên theo thời gian không? | Không. `exp(survival)` tăng ưu tiên theo survival, không phải `exp(-age)` làm quên theo tuổi. |
| Hướng sửa đã chạy chưa? | Chưa. Không biến ý tưởng decay/reset thành kết quả cải tiến đã đo. |
| Tổng hợp vector có tăng accuracy theo K không? | Không có bảo đảm chung. Theorem 2 bàn trung bình risk của ứng viên, không tự bảo đảm accuracy vector trung bình tăng theo K. |
| Nguồn dữ liệu thực có drift tự nhiên? | Không. Nhóm đảo nhãn nhân tạo trên đặc trưng w8a/SST2; với lệch lớp còn đổi cả tỷ lệ lớp. |
| Tại sao không dùng smoke? | Smoke 1 seed để kiểm tra kỹ thuật. Poster dùng summary online 5 seeds và URL ứng với số liệu đó. |

## 6. Review học thuật cần làm trên poster cuối

- Chốt với nhóm hai trục W1 + W3; W2 vào README nếu giữ phương án này. Không dùng chi phí quét lại O(PKD) của một implementation làm hạn chế lý thuyết độc lập.
- Strengths cần đi cùng bằng chứng có giới hạn; phép đo accuracy không chứng minh RAM hoặc latency.
- W1 nối giả định phân phối cố định → thí nghiệm drift → metric và nguồn → hướng quên có kiểm soát.
- W3 cần direction riêng (tín hiệu lựa chọn cân bằng lớp), không lấy hai cách sửa W1 thành hai future directions của hai vấn đề độc lập.
- Kiểm tra VZ trước khi dùng Jensen; phân biệt risk của vector trung bình với trung bình risk từng vector.
- Trích dẫn IEEE dạng [1], tác giả và tên paper ở chân poster; số nhóm đo dẫn thêm run URLs cạnh hình/bảng.
- Mở từng URL được dùng ở chế độ ẩn danh, đối chiếu metric/config và tải artifacts. Đây là việc còn chờ, không đánh dấu đã duyệt.
- Đối chiếu bản `poster/poster_a2.pptx` thực tế; không ký duyệt dựa trên file handoff này.

## 7. Trạng thái bàn giao

Phần theory, protocol, hai hình W1, bảng bằng chứng và nội dung ngắn đã có trên main a8caf80. Đã rà lại luồng giải thích và các điều kiện Theorems 1–4 trong [poster-workshop.md](../poster-workshop.md). Nguyên chỉ bàn giao phần nội dung Theory/W1 và phối hợp duyệt học thuật; poster do nhóm cùng phân chia và hoàn thiện. Bản AI/phác thảo giữ riêng chỉ là tham khảo.

W1 + W3 vẫn là đề xuất. Chưa ký duyệt học thuật poster chưa được nhóm chốt, chưa xác nhận buổi nói thử, QA W&B toàn bộ hay Moodle. Xem [phân công còn lại](../milestone3-remaining-tasks.md) và [review học thuật](../reviews/academic-review-2026-12-04.md). Lịch sử kiểm tra bản tham khảo được tách riêng trong [QA chung](../reviews/milestone3-qa.md), không áp sang poster đang có trên main.
