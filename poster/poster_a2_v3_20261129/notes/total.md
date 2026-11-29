# 01_academic_poster
Sơ đồ đầu trang cho thấy WAT nhận mẫu từ stream, dùng PAC hoặc FSOL và xét
lưu snapshot trước bước cập nhật Aggressive. Reservoir giữ tối đa K nghiệm,
ưu tiên sampling candidate có survival dài hơn, không chọn chắc chắn nghiệm
sống lâu nhất. Survival tăng khi hinge loss bằng không, nghĩa là đúng và đủ
margin. Hai vector trong hồ chứa chỉ minh họa cách lưu; không phải K cố định bằng hai.
Ba điểm mạnh có căn cứ từ Algorithm 1 và Section 3 là không cần holdout riêng
để chấm candidate, bộ nhớ chặn theo T khi K/D cố định và một predictor sau gộp.

Biểu đồ duy nhất dùng Lab 1 W8A PAC ở 30% nhiễu train đối xứng, test sạch,
Standard/Simple, K=64. Mean năm seeds 42–46 cho PAC 60.23% và WRS 96.45%; error
bars min/max của năm trials. Nó hỗ trợ lập luận noise robustness trong cấu hình
này, không chứng minh thích nghi drift hoặc luôn tăng accuracy trên mọi dataset.

W1 minh họa hai tập điểm với model cũ giữ nguyên; đây là sơ đồ lập luận chứ không
phải dữ liệu W1 đo được. Risk bounds giả định i.i.d.; candidate sống lâu trong
quá khứ có thể không phù hợp môi trường mới. Không phải phản ví dụ cho định lý
trong giả định của nó. Hướng tương ứng là time-decayed hoặc drift-aware WRS.
Thực nghiệm abrupt/gradual drift chưa được bàn giao trong repo.

W2 minh họa gộp lại nhiều vector so với duy trì tổng tại insert/replace. Dense
reservoir O(KD) không có nghĩa rẻ ở mọi D. P là số lần tổng hợp, nên O(PKD) là
chi phí aggregate lại trong implementation hiện tại, ngoài dot-products. Đọc
running-sum O(D) cần thêm state O(D) và công việc lúc cập nhật. Bản code đối chứng
hiện hỗ trợ Simple Average, không quảng cáo Weighted Average chưa hỗ trợ. W2
full online còn chờ, không dùng smoke thiếu W&B làm evidence nộp. Bản poster
này là nháp thiết kế, chưa đạt hai weakness được chứng minh cả lý thuyết và thực nghiệm.

Paper: https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html

Năm W&B runs cho kết quả mean:
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/7mbaow9o
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ee27xbes
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/2fggi7d1
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ktsbwxb6
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ybeulev2

Thiết kế v3 dùng Be Vietnam Pro hỗ trợ tiếng Việt; mẫu đính kèm chỉ là tham khảo bố cục. Không có logo hay affiliation của trường khác. Sơ đồ W1/W2 không là dữ liệu đo. Trong W2, P chỉ số lần tổng hợp lại; chi phí nhân với query tính riêng. Running-sum thêm O(D) state và công việc lúc thay candidate, chưa có benchmark full online để kết luận speedup. W2 là đánh giá chi phí triển khai, không thay thế yêu cầu về một hạn chế lý thuyết thứ hai của nhóm.
