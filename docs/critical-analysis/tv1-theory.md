# TV1 — Phê bình lý thuyết và giả thuyết W1

**Người phụ trách:** Hà Huy Nguyên — 24TNT1, Nhóm 8  
**Paper:** *Stabilizing Linear Passive-Aggressive Online Learning with Weighted Reservoir Sampling*, NeurIPS 2024.  
**Trạng thái:** Bản phân tích phục vụ Critical Analysis. Đã có thí nghiệm chạy thử (smoke) một seed; chưa có kết quả W1 đủ 5 seeds trên W&B. Không coi các quan sát smoke là bằng chứng hoàn tất Empirical Demonstration.

## 1. Ba điểm mạnh của phương pháp

### 1.1. Lựa chọn nghiệm tận dụng thông tin có sẵn trong luồng học

WAT dùng thời gian tồn tại (survival time) của một phiên bản trọng số làm tín hiệu để lấy mẫu. Khi thuật toán nền xử lý một mẫu mà không cần cập nhật, bộ đếm survival tăng. Vì tín hiệu này xuất hiện ngay trong quá trình học, WAT không cần chấm từng nghiệm trên một tập xác thực riêng để quyết định nghiệm nào được đưa vào reservoir. [1, Section 3, Algorithm 1]

Lợi ích là giảm nhu cầu giữ một tập dữ liệu riêng và đánh giá nhiều phiên bản trên tập đó. Tuy nhiên, điều này chỉ nói về cơ chế lựa chọn ứng viên. Nó không có nghĩa các siêu tham số của toàn bộ hệ thống không cần validation, và cũng không bảo đảm survival luôn phản ánh đúng chất lượng trên dữ liệu mới.

### 1.2. Giới hạn số nghiệm lưu lại thay vì giữ toàn bộ lịch sử

Reservoir giữ tối đa K phiên bản trọng số. Khi K và số chiều D được cố định, dung lượng lưu các nghiệm không tăng theo chiều dài luồng dữ liệu. Đây là lợi ích so với việc giữ tất cả phiên bản đã xuất hiện để lựa chọn hoặc tổ hợp về sau. [1, Algorithm 1, Section 5]

Cần phân biệt “giới hạn theo chiều dài luồng” với “dùng ít RAM trong mọi tình huống”. Nếu lưu vector đặc, phần trọng số trong reservoir vẫn cần bộ nhớ O(KD). Khi D hoặc K lớn, chi phí này có thể đáng kể. Phân tích và kiểm chứng chi phí tài nguyên thuộc trục W2 của TV2.

### 1.3. Có thể gộp nhiều nghiệm thành một bộ phân loại tuyến tính

Với simple averaging hoặc weighted averaging, các vector được giữ có thể gộp thành một vector trọng số. Sau khi tổng hợp, mô hình dự đoán bằng một tích vô hướng với vector này, thay vì yêu cầu K bộ phân loại bỏ phiếu riêng trên từng mẫu. [1, Algorithm 1]

Lợi ích này gắn với cấu trúc tuyến tính của mô hình. Việc tổng hợp vector vẫn có chi phí; nếu thực hiện lại mỗi lần yêu cầu suy luận, chi phí đó cần được tính riêng. Ngoài ra, có thể lấy trung bình trọng số không đồng nghĩa accuracy của tổ hợp luôn cao hơn từng mô hình thành phần.

Ba điểm mạnh trên có căn cứ từ mô tả phương pháp. Bản này chưa dùng số liệu Lab 1 làm bằng chứng bổ sung cho strengths; khi bổ sung, mỗi số liệu phải đi kèm cấu hình và W&B run URL tương ứng.

## 2. Giả định và giới hạn của các định lý

### 2.1. Quy ước để đọc các kết quả lý thuyết

- **Rủi ro (risk):** mất mát kỳ vọng trên một mẫu mới. Với mất mát 0–1, đây là xác suất phân loại sai; với hinge loss, đây là hinge loss kỳ vọng, không trực tiếp bằng 1 trừ accuracy.
- **i.i.d.:** các mẫu độc lập và có cùng phân phối. Giả định này cho phép liên hệ quan sát trong luồng với rủi ro trên mẫu mới từ cùng phân phối.
- **Survival trong validity analysis:** số dự đoán đúng liên tiếp trước lỗi đầu tiên khi xét loss 0–1.
- **Survival khi chạy PAC/FSOL trong WAT:** số bước liên tiếp có hinge loss bằng 0. Dự đoán đúng nhưng thiếu margin vẫn có thể dẫn đến cập nhật và kết thúc chuỗi passive.

Sự khác biệt giữa hai cách tính survival cần được nêu khi chuyển từ lập luận lý thuyết sang cách hiện thực. Không mặc định hai đại lượng có cùng giá trị trên mọi luồng. [1, Sections 2–3.2]

### 2.2. Định lý 1 — Chọn nghiệm sống lâu nhất

**Giả định và đối tượng.** Phân tích xét luồng i.i.d., mất mát 0–1 và các nghiệm trong reservoir. Tác giả dùng r_m là cận dưới rủi ro như được định nghĩa trong định lý, và ε là mức chênh lệch rủi ro quan tâm.

**Ý nghĩa.** Định lý đưa ra cận trên cho xác suất nghiệm sống lâu nhất có rủi ro cao hơn nghiệm tốt nhất trong reservoir quá ε. Nó giải thích tại sao survival có thể là tín hiệu hữu ích khi không biết trực tiếp rủi ro thật của các ứng viên.

**Giới hạn.** Đây là bảo đảm xác suất có điều kiện, không phải khẳng định nghiệm sống lâu nhất luôn tốt nhất. Nó cũng so sánh trong tập nghiệm đang xét, không bảo đảm reservoir đã chứa nghiệm tối ưu toàn cục. Các đại lượng liên quan đến rủi ro thật không tự trở thành phép đo quan sát được trong runner. [1, Section 3.2, Theorem 1, Appendix A]

### 2.3. Định lý 2 — Thêm một nghiệm có giúp nhóm tốt hơn?

**Giả định và đối tượng.** Các nghiệm được sắp theo survival giảm dần. Ngoài bối cảnh validity analysis, reservoir được phân thành nhóm tốt có rủi ro trong [r_m, r_m + ε] và nhóm kém trong (r_m + ε, r_m + 3ε]; nhóm kém có ít nhất B nghiệm.

**Ý nghĩa.** Khi chuyển từ B nghiệm sống lâu nhất sang B+1 nghiệm, định lý cho cận dưới xác suất trung bình rủi ro của nhóm không tăng.

**Giới hạn.** Trung bình rủi ro các ứng viên khác với rủi ro của vector trọng số trung bình. Với loss lồi, bất đẳng thức Jensen liên hệ hai đại lượng này, nhưng không tự chứng minh rủi ro của tổ hợp B+1 luôn thấp hơn tổ hợp B. Do đó không dùng định lý để khẳng định tăng K luôn làm accuracy tăng. [1, Section 3.2, Theorem 2]

### 2.4. Định lý 3 — Cận rủi ro của mô hình tổ hợp

**Giả định và đối tượng.** Phần learning bounds xét i.i.d., thời điểm dừng T cố định và loss lồi, bị chặn trên bởi C. Cận còn phụ thuộc số nghiệm trong reservoir, survival tối thiểu và mất mát tích lũy có trọng số theo định nghĩa trong chứng minh.

**Ý nghĩa.** Tác giả liên hệ rủi ro của tổ hợp với các đại lượng của quá trình học, dưới một mức xác suất bảo đảm. Cận này không phải giá trị accuracy đã đo được.

**Điểm cần xem xét.** Hinge loss không tự bị chặn trên trong mọi tình huống. Chuẩn hóa đầu vào giúp kiểm soát độ lớn đặc trưng, nhưng riêng thao tác này chưa đủ để khẳng định một cận C chung nếu chưa kiểm soát trọng số hoặc margin.

Appendix A triển khai chứng minh qua một biến thể giữ các nghiệm có survival đạt ngưỡng, rồi lập luận rằng có thể mở rộng sang cơ chế WRS đầy đủ. Vì vậy, khi đánh giá soundness, cần phân biệt phần đã được trình bày trực tiếp cho biến thể này và bước chuyển sang đúng sampler của Algorithm 1. Bản phân tích này chưa xây dựng phản ví dụ hoặc chứng minh định lý sai. [1, Section 3.2, Theorem 3, Appendix A]

### 2.5. Định lý 4 — So sánh với mô hình tối ưu

**Giả định và đối tượng.** Ngoài điều kiện của learning bounds, tác giả sử dụng cận regret của thuật toán nền và thêm giả định: loss trung bình có trọng số của chuỗi WRS không vượt loss trung bình của thuật toán nền.

**Ý nghĩa.** Cận rủi ro được viết theo rủi ro tối ưu, số hạng regret chia cho T và các số hạng sai số xác suất. Nó nối chất lượng tổ hợp với bảo đảm của thuật toán nền.

**Giới hạn.** Giả định bổ sung về loss cần được kiểm tra hoặc lập luận cho đúng bối cảnh. Một chuỗi passive dài không tự xác định độ lớn của những loss dương còn lại. Khi phân phối đổi, loss quá khứ cũng không tự bảo đảm chất lượng trên phân phối mới. Không diễn giải định lý thành “WAT luôn tốt hơn Base” hoặc “accuracy luôn tăng theo thời gian”. [1, Section 3.2, Theorem 4, Appendix A]

### 2.6. Phạm vi kết luận về soundness

Những nhận xét trên xác định các điều kiện và bước lập luận cần chú ý, chưa phải kết quả kiểm chứng toàn bộ chứng minh. Thí nghiệm drift làm thay đổi phân phối dữ liệu nên không trực tiếp bác bỏ định lý đặt dưới giả định i.i.d. Nó kiểm tra giới hạn triển khai khi điều kiện đó không còn được thỏa mãn.

Tương tự, không tự mở rộng cận cho mọi lựa chọn Exponential weighting, averaging hoặc voting-based zeroing (VZ) nếu chưa đối chiếu đối tượng trong chứng minh. Đặc biệt, VZ làm thay đổi vector sau averaging; bất đẳng thức cho vector trung bình không tự áp dụng nguyên vẹn cho vector sau zeroing.

## 3. W1 — Reservoir giữ nghiệm cũ khi có concept drift

### 3.1. Vấn đề cần kiểm chứng

Một nghiệm có thể sống lâu vì phù hợp với quy luật dữ liệu ở giai đoạn trước. Khi quy luật thay đổi, thời gian tồn tại đã tích lũy không còn nhất thiết phản ánh chất lượng hiện tại của nghiệm đó.

Cơ chế lấy mẫu của WAT ưu tiên theo survival, không trực tiếp giảm trọng số chỉ vì nghiệm đã cũ. Nếu các nghiệm cũ tiếp tục chiếm phần đáng kể trong reservoir, vector tổ hợp có thể thích nghi chậm dù learner nền đang học theo quy luật mới.

Tác giả đã thừa nhận hạn chế phân phối thay đổi trong Section 5. Đóng góp dự kiến của nhóm là thiết kế thí nghiệm để định lượng mức suy giảm, quá trình thay thế nghiệm cũ và khả năng phục hồi; không nhận đây là một hạn chế hoàn toàn mới do nhóm phát hiện. [1, Section 5]

### 3.2. Giả thuyết đo được

Sau drift, WAT có thể giữ một tỷ lệ đáng kể nghiệm được tạo trước thay đổi, đồng thời đạt chất lượng dự đoán sau drift thấp hơn Base, EMA hoặc Moving Average trên cùng luồng dữ liệu.

Giả thuyết này có thể không được hỗ trợ ở một số cấu hình. Nhóm không chọn lại seed hoặc tham số chỉ để tạo đường cong phù hợp với nhận định ban đầu.

### 3.3. Thiết kế kiểm chứng

| Thành phần | Thiết kế trong runner W1 |
|---|---|
| Dữ liệu | Gaussian tổng hợp, w8a và sst2 |
| Đối chứng | Không drift; drift đột ngột; drift từ từ |
| Phương pháp | Base, WAT Standard, WAT Exponential, EMA, Moving Average |
| Thuật toán nền | PAC/PA-II và FSOL |
| Đánh giá | Dự đoán trước, sau đó mới cập nhật trên mẫu vừa nhận |
| Drift đột ngột | Đảo toàn bộ nhãn từ giữa luồng |
| Drift từ từ | Tăng xác suất đảo nhãn từ 0 lên 1 trong đoạn 50–70% luồng |
| Quan sát cơ chế | Tỷ lệ nghiệm sinh trước drift còn được giữ và tuổi trung bình của nghiệm |
| Phạm vi smoke | 1.200 mẫu, seed 42 |
| Phạm vi chính thức dự kiến | 6.000 mẫu, seeds 42–46, theo protocol V2 nếu nhóm giữ cấu hình này |

Trên w8a và sst2, đây là drift nhân tạo bằng thay đổi ngữ nghĩa nhãn trên đặc trưng dữ liệu thật. Không mô tả nó như một biến đổi tự nhiên của dữ liệu gốc. Đảo nhãn còn làm thay đổi tỷ lệ lớp khi dữ liệu lệch lớp; thí nghiệm này chưa cô lập mọi loại distribution shift.

Với sst2, vocabulary được fit bằng train partition của loader; held-out partition được dùng làm pool luồng W1. Cách này tránh học vocabulary từ các văn bản tương lai của chính luồng đang đánh giá. Pool này được tiêu thụ online nên không còn là final test set chưa sử dụng.

Chi tiết tham số, L2 normalization, provenance và phép đo nằm trong [protocol W1](tv1-w1-protocol.md). Các defaults hiện tại là cấu hình stress test, chưa được xác nhận là cấu hình đã tuning tối ưu cho từng dataset. [2]

### 3.4. Cách đọc các chỉ số

**Balanced accuracy** là trung bình recall của hai lớp, giúp tránh việc một mô hình chỉ đoán lớp đông vẫn có accuracy cao. V2 dùng chỉ số này làm tiêu chí phục hồi mặc định. Một cửa sổ không có đủ hai lớp không có balanced accuracy hợp lệ trong protocol của nhóm.

**Thời gian phục hồi** là số mẫu sau cuối transition đến khi balanced accuracy cửa sổ 100 đạt ít nhất 0,8 trong 100 cửa sổ liên tiếp, tất cả nằm hoàn toàn sau transition. Không đạt trong luồng hữu hạn thì ghi chưa quan sát được phục hồi; không thay bằng 0 hoặc loại run đó khi tổng hợp.

Ngưỡng 0,8 là một tiêu chí tuyệt đối, không phải bảo đảm về chất lượng khả dĩ của mỗi dataset. Khi Base trước drift cũng chưa học tốt, việc không đạt ngưỡng này chưa đủ để kết luận riêng WAT thích nghi chậm.

**Tỷ lệ nghiệm cũ (old_fraction)** đếm phần nghiệm trong reservoir được sinh trước lúc drift bắt đầu. Nó không bằng tỷ lệ đóng góp của các nghiệm đó vào từng dự đoán. Quan sát tỷ lệ nghiệm cũ cao cùng chất lượng thấp hỗ trợ cách giải thích W1, nhưng tự nó chưa chứng minh quan hệ nhân quả. [2]

## 4. Hướng phát triển từ W1

### 4.1. Giảm ảnh hưởng của nghiệm theo thời gian

Có thể kết hợp survival với tuổi của nghiệm để giảm ưu tiên những nghiệm được tạo quá xa hiện tại. Mục đích là không để thành tích trong một giai đoạn cũ chi phối reservoir quá lâu khi môi trường thay đổi.

Đánh đổi là nghiệm cũ có thể vẫn hữu ích, nhất là khi quy luật lặp lại. Quên quá nhanh cũng có thể làm mất lợi ích ổn định trên luồng không drift. Đây là hướng đề xuất, chưa được hiện thực hoặc chứng minh hiệu quả trong W1 hiện tại.

### 4.2. Điều chỉnh reservoir khi phát hiện drift

Một hướng khác là dùng tín hiệu thay đổi từ lỗi dự đoán hoặc mất mát gần đây để giảm ảnh hưởng, thay thế một phần hoặc khởi tạo lại reservoir. Không nhất thiết xóa toàn bộ lịch sử sau mỗi cảnh báo.

Đánh đổi gồm báo động giả, phát hiện muộn và chi phí theo dõi. Cần so sánh thêm chất lượng trong luồng không drift để tránh đổi sự ổn định lấy khả năng phản ứng quá nhạy. Đây cũng là hướng phát triển, không phải kết quả cải tiến đã hoàn tất.

Hai hướng này cùng trả lời W1. Trục hạn chế thứ hai của poster chung cần được nhóm lập luận và kiểm chứng riêng, chẳng hạn W2 do TV2 phụ trách; không coi hai cách sửa W1 là hai hạn chế độc lập.

## 5. Trạng thái kiểm chứng và giới hạn kết luận

### 5.1. Bằng chứng hiện có

Thư mục [drift-smoke-03](../../results/lab2/drift-smoke-03/) có 18 trial: 3 datasets × 2 learners × 3 scenarios. Mỗi trial so sánh 5 phương pháp, tạo tổng cộng 90 dòng trong [drift_summary.csv](../../results/lab2/drift-smoke-03/drift_summary.csv). Tất cả mang trạng thái development_local, seed 42 và chưa có W&B run URL. [3]

Environment lưu commit b9c088dbaf89572e44e4d76f2b27b2aec4a805d7, git_dirty=true và checksum source. Vì lượt chạy dùng code chưa commit hết, không thể coi riêng commit này đã xác định toàn bộ phiên bản tạo kết quả. Cần giữ config, environment và source tương ứng; commit V2 trước lượt chạy chính thức.

### 5.2. Quan sát sơ bộ

Bảng dưới lấy balanced accuracy trung bình của toàn đoạn sau drift đột ngột. Đơn vị là phần trăm, làm tròn hai chữ số; đây không phải giá trị cửa sổ cuối, không phải trung bình 5 seeds và không phải số liệu paper. [3]

| Dataset | Learner | Base | WAT Standard | WAT Exponential |
|---|---|---:|---:|---:|
| synthetic | PAC | 86.68% | 23.43% | 15.00% |
| synthetic | FSOL | 78.20% | 6.62% | 6.95% |
| w8a | PAC | 50.61% | 42.81% | 41.09% |
| w8a | FSOL | 49.16% | 45.37% | 43.15% |
| sst2 | PAC | 46.69% | 38.15% | 38.61% |
| sst2 | FSOL | 43.69% | 42.93% | 41.81% |

Trong Gaussian, Base và các đối chứng dùng thông tin gần đây thích nghi tốt hơn WAT trong lượt thử. Điều này phù hợp với giả thuyết W1 trong stress test đảo quy luật đang xét.

Trên w8a và sst2, chất lượng của Base trước drift còn hạn chế; vì vậy không chỉ dựa vào cờ chưa phục hồi để kết luận WAT kém thích nghi. Cần đọc balanced accuracy, chất lượng trước drift, độ dài luồng và mức lưu giữ nghiệm cũ cùng nhau.

Các quan sát này giúp kiểm tra thiết kế và runner. Chúng chưa đủ cho một khẳng định chung rằng WAT thất bại trên dữ liệu thực hoặc Exponential weighting luôn kém Standard weighting.

### 5.3. Phần còn thiếu trước khi dùng làm kết quả chính thức

- Chốt cấu hình và cách chọn tham số bằng validation riêng, không dựa trên đoạn test sau drift.
- Commit source V2 và lưu môi trường tái chạy.
- Chạy đủ seeds 42–46, kiểm tra coverage và tổng hợp độ phân tán.
- Ghi cùng public W&B project, tags lab2-empirical-demo và weakness-drift; gắn run URLs cho từng kết quả.
- Bàn giao hình và kết luận ngắn khớp bằng chứng; nếu W1 không đủ mạnh thì không ép chọn lên poster.

### 5.4. Kết luận hiện tại

Survival là tín hiệu lựa chọn có ích nhưng được tích lũy từ quá khứ. Khi phân phối thay đổi, tín hiệu này có thể không còn đại diện cho chất lượng hiện tại. W1 kiểm tra hệ quả đó bằng chất lượng dự đoán và sự tồn tại của các nghiệm cũ trong reservoir. Smoke một seed đã cho dấu hiệu phù hợp trên Gaussian; kết luận chính thức vẫn chờ thí nghiệm đủ phạm vi và bằng chứng W&B.

## 6. Tài liệu tham khảo và nguồn dữ liệu nhóm

[1] S. Wu, F. Lu, E. Raff, and J. Holt, “Stabilizing Linear Passive-Aggressive Online Learning with Weighted Reservoir Sampling,” *Advances in Neural Information Processing Systems*, 2024. Nguồn dùng: Sections 2–3.2, Algorithm 1, Appendix A và Section 5. [Paper trong repo](../../papers/wrs-neurips2024.pdf); [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html).

[2] Nhóm 8, [Protocol W1](tv1-w1-protocol.md), [runner drift](../../experiments/run_drift_analysis.py), [tests W1](../../tests/test_drift.py), [loader](../../src/data/loader.py) và [cấu hình nguồn dữ liệu](../../configs/data_sources.json). Đây là tài liệu và code nhóm tự xây dựng.

[3] Nhóm 8, [kết quả drift-smoke-03](../../results/lab2/drift-smoke-03/): drift_summary.csv, drift_curves.csv, environment.json và config/checkpoints/metrics theo từng trial. Dữ liệu chạy thử local, chưa phải W&B evidence.
