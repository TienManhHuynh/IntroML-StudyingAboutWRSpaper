# 01_poster
WAT giữ nhiều candidate để giảm phụ thuộc nghiệm cuối. Ba điểm mạnh có căn cứ
là lựa chọn candidate bằng survival không cần validation riêng, bộ nhớ bị chặn
theo độ dài stream khi K và D cố định, và khả năng gộp về một linear predictor.
Không đồng nhất điều này với việc tuning không dùng test, bộ nhớ nhỏ ở mọi D,
hoặc accuracy luôn tăng. Paper của Wu, Lu, Raff và Holt, NeurIPS 2024, Algorithm 1,
Sections 3, 3.2 và 5 là nguồn cho cơ chế, cận và giới hạn phân phối.

Biểu đồ Lab 1 lấy đúng mean của năm seeds 42–46 từ results/batch1/summary.json.
PAC-WRS đạt 96.4521 phần trăm ở 30 phần trăm nhiễu nhãn train đối xứng; baseline
60.2340 phần trăm. Tập test sạch, K=64 Standard/Simple. Kết quả không chứng minh
khả năng thích nghi concept drift. Các số liệu này thuộc Lab 1, không phải W1 mới.

W1 là lập luận về giới hạn i.i.d. và tính lỗi thời của survival, không khẳng định
định lý sai. Cần thực nghiệm abrupt/gradual drift và thời gian phục hồi. Hướng
giải quyết là decay hoặc phát hiện drift. Evidence W1 chưa có trong checkout.

W2 phân biệt resident bytes với peak process RAM. Đường cong bộ nhớ là phép tính
8KD bytes, không phải benchmark, không gồm learner, metadata hoặc mảng tạm.
Re-aggregation O(PKD) là giới hạn cách dùng implementation hiện tại. Running-sum
đổi chi phí query xuống O(D) bằng O(D) accumulator và công việc lúc insert/replace.
Full W2 cần seeds 42–46, K=1,4,16,64,256 và D/P sweep; không dùng số smoke local
thiếu W&B lên bản nộp. Bản hiện tại là draft, chưa đủ hai weaknesses có evidence.

Nguồn paper: https://proceedings.neurips.cc/paper_files/paper/2024/hash/38d88c3296eafb09d3971d091a19cf6b-Abstract-Conference.html

W&B evidence đầy đủ (25 runs):
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ppvpoop9
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/5vk6t5dk
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/a3jp5mnq
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/1n66c6ue
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/erwc4rnm
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/xm8ayfwc
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/38eqvn32
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/aakoh6os
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/zwcwzig2
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/kbyfe8q5
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/zqzd48hg
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/o891125y
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/jggc8274
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/esfw16mb
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/s5m6s8xg
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/fyxv3kr5
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/knvt4cgd
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/us109qgw
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/e0130bk5
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/qxb5r3py
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/7mbaow9o
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ee27xbes
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/2fggi7d1
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ktsbwxb6
https://forge.coreweave.com/wandb/tienmanhhuynh2307-tr-ng-i-h-c-khoa-h-c-t-nhi-n-hqg-hcm/wrs-reproduction-group8/runs/ybeulev2