# Tài liệu Hỏi – Đáp Bảo vệ Vấn đáp Bài tập lớn (IT6094)

**Đề tài:** Hệ thống gợi ý phim bằng Vector nhúng (Embedding) trên TensorFlow Recommenders  
**Nhóm thực hiện:** Nhóm 9 – Trường CNTT&TT, Đại học Công nghiệp Hà Nội

Tài liệu này tổng hợp các câu hỏi giảng viên thường đặt khi vấn đáp đề tài Hệ thống gợi ý (Recommender Systems) & Học sâu trên TensorFlow Recommenders (TFRS), kèm câu trả lời ngắn gọn, bám sát đúng mã nguồn trong `src/` và số liệu thực nghiệm trong báo cáo.

---

## Phần A. Kiến thức nền tảng & Kiến trúc Hai tháp (Two-Tower)

**1. Tại sao hệ thống gợi ý công nghiệp phải chia làm 2 giai đoạn: Truy xuất (Retrieval) và Xếp hạng (Ranking)?**
Khi kho nội dung có hàng nghìn đến hàng triệu bộ phim, một mô hình học sâu phức tạp không thể chấm điểm trực tiếp từng phim cho mỗi người dùng theo thời gian thực. Giai đoạn **Truy xuất (Retrieval)** — trọng tâm của đề tài — dùng kiến trúc Hai tháp (Two-Tower) để lọc cực nhanh từ toàn bộ kho (1.682 phim) ra vài chục đến 100 ứng viên tiềm năng nhất thông qua phép nhân tích vô hướng. Sau đó giai đoạn **Xếp hạng (Ranking)** mới tinh chỉnh thứ tự Top-10 cuối cùng.

**2. Vector nhúng (Embedding) trong đề tài thực chất là gì?**
Mỗi `user_id` hoặc `item_id` ban đầu chỉ là một chuỗi định danh rời rạc (ví dụ `"42"`, `"50"`), máy tính không biết hai mã số nào gần gũi nhau. Qua tầng `StringLookup` (ánh xạ chuỗi sang chỉ số nguyên liên tiếp, có dự phòng 1 vị trí cho token lạ OOV) và tầng `tf.keras.layers.Embedding`, mỗi người dùng và mỗi bộ phim được biểu diễn bằng một vector số thực $d$ chiều (mặc định $d = 32$). Trong quá trình huấn luyện, người dùng và các bộ phim họ từng xem sẽ được kéo lại gần nhau trong không gian $\mathbb{R}^{32}$ (tích vô hướng $\langle \mathbf{u}, \mathbf{v} \rangle$ lớn).

**3. Mô hình Two-Tower chỉ dùng ID có mối liên hệ gì với Phân rã ma trận (Matrix Factorization - MF)?**
Khi Tháp người dùng và Tháp phim chỉ gồm một tầng `Embedding(d)` duy nhất và điểm tương đồng là tích vô hướng $s(u, i) = \mathbf{u}_u^\top \mathbf{v}_i$, mặt biểu diễn toán học của nó tương đương với Matrix Factorization kinh điển. Tuy nhiên, điểm vượt trội của Two-Tower trên TFRS là:
1. Tối ưu trực tiếp hàm mục tiêu truy xuất **In-Batch Softmax** trên phản hồi ngầm định thay vì chỉ hồi quy điểm sao MSE trên các ô đã biết.
2. Cho phép mở rộng linh hoạt sang mạng sâu nhiều tầng (`Dense` + `ReLU`) và ghép nối **đặc trưng phụ** (`gender`, `age_bucket`, `occupation`, 19 thể loại phim `genres`) để giải quyết bài toán khởi động lạnh (Cold-Start).

**4. Tại sao đề tài coi 100.000 lượt đánh giá trong MovieLens 100K là phản hồi ngầm định (Implicit Feedback) cho bài toán Retrieval?**
Theo đúng chuẩn thiết kế của tài liệu gốc TensorFlow Recommenders (`basic_retrieval.ipynb`), hành vi một người dùng chọn xem và để lại đánh giá cho một bộ phim đã là tín hiệu quan tâm mạnh mẽ so với hơn 1.500 bộ phim khác mà họ không hề xem. Ở giai đoạn Truy xuất (Retrieval), mục tiêu cốt lõi là dự đoán *"người dùng sẽ xem bộ phim nào tiếp theo trong toàn bộ kho 1.682 phim"*.

---

## Phần B. Hàm mất mát, Hiệu chỉnh thiên lệch Log-Q & Kỹ thuật huấn luyện

**5. Hàm mất mát `tfrs.tasks.Retrieval` hoạt động như thế nào? Mẫu âm (Negative samples) lấy từ đâu?**
Khi đưa một lô (mini-batch) gồm $B$ cặp tương tác dương $(u_1, v_1), \dots, (u_B, v_B)$ qua hai tháp, mô hình tính ma trận tích vô hướng $\mathbf{S} = \mathbf{U}\mathbf{V}^\top \in \mathbb{R}^{B \times B}$. Với mỗi người dùng $u_i$, bộ phim $v_i$ là nhãn đúng (positive), còn $B - 1$ bộ phim $v_j$ ($j \neq i$) của các dòng khác trong cùng batch đóng vai trò mẫu âm (**In-Batch Negatives**). Mô hình tối thiểu hóa hàm Cross-Entropy Softmax trên $B$ lớp này. Cách làm này giúp tận dụng phép nhân ma trận tốc độ cao mà không cần lấy mẫu âm thủ công bên ngoài.

**6. Tại sao mô hình Two-Tower gốc của tutorial TFRS lại bị giảm chất lượng sau Epoch 1 và thua cả Popularity Baseline? Nhóm đã khắc phục bằng cách nào?**
Đây là phát hiện thực nghiệm quan trọng nhất của nhóm:
- Trong MovieLens 100K, 20% phim phổ biến nhất chiếm tới **64,62%** tổng số lượt đánh giá (*Star Wars* xuất hiện 583 lần, trong khi 141 phim hiếm chỉ xuất hiện 1 lần).
- Khi dùng In-Batch Negatives thuần túy, phim phổ biến bị đưa vào mẫu số làm "mẫu âm" nhiều gấp hàng trăm lần phim hiếm, khiến điểm logit hội tụ về $\log P(v \mid u) - \log q(v)$ thay vì $\log P(v \mid u)$ — tức là **phạt quá mức các phim hay và phổ biến**.
- Nhóm đã khắc phục bằng kỹ thuật **Hiệu chỉnh thiên lệch lấy mẫu Log-Q** (`candidate_sampling_probability = q(v)` trong `src/models.py`), cộng bù $-\log q(v)$ vào logit trong lúc huấn luyện, kết hợp **Loại bỏ va chạm ngẫu nhiên** (`remove_accidental_hits=True` để không phạt nhầm khi cùng một bộ phim xuất hiện 2 lần trong một batch) và điều chuẩn $L_2 = 10^{-6}$ với bộ tối ưu `Adam(lr=0.002)`. Kết quả `FactorizedTopK` Top-10 và Top-100 tăng vượt trội so với cả TFRS gốc lẫn Popularity Baseline.

**7. Tại sao trong `src/models.py`, nhóm tách `self.loss_task` và `self.task` riêng biệt, và đặt `compute_metrics=not training`?**
Có hai lý do kỹ thuật rất cụ thể:
1. Việc tính `FactorizedTopK` trên toàn bộ 1.682 phim ở mỗi bước cập nhật gradient làm chậm quá trình huấn luyện gấp 3–4 lần mà không ảnh hưởng tới đạo hàm; tắt `compute_metrics` khi `training=True` giúp huấn luyện mỗi mô hình chỉ mất ~10 giây.
2. Trong TFRS v0.7.3, nếu truyền `candidate_ids` trực tiếp vào cùng một `Retrieval` task có gắn `FactorizedTopK` (với tập ứng viên chỉ truyền vector nhúng không kèm ID), hàm `test_step` sẽ xung đột kiểu đối chiếu ID. Tách `loss_task` (xử lý `remove_accidental_hits` + `candidate_sampling_probability`) và `task` (chuyên đo `FactorizedTopK` khi đánh giá) giúp mã nguồn chạy chính xác tuyệt đối và đã được kiểm chứng khớp với công thức NumPy trong `tests/test_pipeline.py` (sai số $< 10^{-4}$).

---

## Phần C. Đánh giá độ đo & Triển khai thực tế

**8. `FactorizedTopK` khác gì với `Filtered Recall@K` và `NDCG@K` mà nhóm bổ sung trong `src/engine.py`?**
- **`FactorizedTopK`** (độ đo chuẩn của TFRS theo đúng yêu cầu đề tài): Với mỗi cặp $(u, i)$ trong tập test, tính điểm của $u$ với toàn bộ 1.682 phim ứng viên (không loại các phim $u$ đã xem ở tập train); nếu phim $i$ lọt vào Top-K thì tính là 1 lần đoán trúng. Vì không lọc phim đã xem ở tập train (trung bình mỗi người đã xem ~85 phim ở train+val), giá trị tuyệt đối của `FactorizedTopK` ở $K=10$ thường quanh mức 5–6%.
- **Độ đo có lọc phim đã xem (`Filtered HitRate@K, Precision@K, Recall@K, NDCG@K`)**: Gán điểm $-\infty$ cho các phim người dùng đã xem trong tập train/val trước khi lấy Top-K — phản ánh đúng trải nghiệm thực tế khi hệ thống chỉ gợi ý **phim mới chưa xem**. Khi đó `HitRate@10` đạt trên 80% người dùng có ít nhất 1 phim đoán trúng trong Top-10!

**9. Tại sao không chọn số chiều nhúng $d = 128$ luôn mà chọn $d = 32$ làm mặc định?**
Thực nghiệm khảo sát $d \in \{8, 16, 32, 64, 128\}$ (Mục 2.3.4) cho thấy khi tăng từ $d=8 \to 32$, độ chính xác tăng rõ rệt vì không gian 8 chiều quá hẹp để tách biệt gu điện ảnh. Tuy nhiên từ $d=32$ lên $d=64, 128$, số lượng tham số tăng gấp 2–4 lần (từ ~84 nghìn lên ~336 nghìn tham số trên tập train chỉ có 72.000 tương tác), dẫn đến hiện tượng quá khớp (overfitting) sớm hơn và hiệu năng trên tập test bão hòa hoặc giảm nhẹ. Do đó $d = 32$ là điểm cân bằng tối ưu giữa độ chính xác, tốc độ suy luận và dung lượng bộ nhớ.

**10. Hệ thống xuất mô hình ra phục vụ thực tế (Serving) bằng cách nào?**
Nhóm sử dụng tầng `tfrs.layers.factorized_top_k.BruteForce(model.user_model, k=10)` nạp trước toàn bộ 1.682 vector nhúng phim rồi xuất ra định dạng chuẩn **`tf.saved_model`** (`outputs/checkpoints/two_tower_index`). Khi chạy lệnh `python main.py recommend --user 42 --k 10`, chương trình nạp trực tiếp `SavedModel` này, nhận chuỗi `"42"` và trả về Top-10 phim trong khoảng ~1–2 mili-giây mà không cần chạy lại mã nguồn huấn luyện. Khi mở rộng lên hàng triệu phim, chỉ cần thay `BruteForce` bằng `tfrs.layers.factorized_top_k.ScaNN` với cùng giao diện đầu vào/đầu ra.
