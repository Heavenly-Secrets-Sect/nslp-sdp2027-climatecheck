# ClimateCheck 2027: vấn đề, luật chơi, yêu cầu và kiến trúc model

> Status: DRAFT (2026-12-04). Nguồn:
> - Trang task 2027.
> - ClimateCheck 2025 overview (SDP 2025) và bài của đội thắng 2025, Ant Group ("Winning ClimateCheck").
> - ClimateCheck 2026 overview (arXiv 2603.26449) và bài của đội thắng 2026 (ClimateSense, NSLP 2026).
>
> Số liệu ghi kèm năm vì metric mỗi năm khác nhau, không so trực tiếp được với 2027.

## 1. Vấn đề cần giải

### Bài toán
Kiểm chứng claim về biến đổi khí hậu trên mạng xã hội bằng tài liệu khoa học, gồm hai bước:
- **Task 1 (retrieval):** với mỗi claim, tìm top-10 abstract liên quan trong kho 394,269 abstract tiếng Anh (OpenAlex + S2ORC).
- **Task 2 (verification):** gán nhãn Supports / Refutes / Not Enough Information (NEI) cho từng cặp claim-abstract.

### Điểm mới của 2027: xuyên ngôn ngữ
- **Claim:** viết bằng **tiếng Ả Rập Levantine** hoặc **tiếng Đức**.
- **Bằng chứng:** vẫn là abstract **tiếng Anh**.
- **Cách tạo claim:** dịch máy từ 956 claim tiếng Anh (giữ giọng văn mạng xã hội). Mỗi ngôn ngữ có 2 người bản ngữ hậu chỉnh bằng Error Span Annotation, sau đó sửa nốt lỗi lớn.
- **Cặp và nhãn:** giữ nguyên từ bản tiếng Anh: 3,023 cặp train và 1,904 cặp test.
- **Xếp hạng:** AR và DE tách riêng.

### Lịch sử dữ liệu
- **2025:**
  - 435 claim tiếng Anh, lấy từ Climate-FEVER, DEBAGREEMENT, ClimaConvo, MultiFC, qua các bước lọc claim đáng kiểm chứng, tách claim nguyên tử, chuyển văn phong.
  - Cặp ứng viên tìm bằng BM25 → cross-encoder → pooling 6 model. Nhãn do sinh viên cao học ngành khí hậu gán, người thứ ba phân xử.
  - Trong test phase, BTC gán nhãn thêm 1,233 cặp do nhiều đội cùng truy xuất. Tổng gold test thành 1,904 cặp.
- **2026:** mở rộng train lên 3,023 cặp (Supports 46.3%, NEI 38.8%, Refutes 14.9%), Cohen's κ 0.73.
- **Một chỗ lệch số liệu:**
  - Overview 2026 ghi 958 claim, test 172.
  - Trang 2027 ghi 956 claim, test 176.
  - Hugging Face hiện có 176 claim test.

## 2. Luật chơi (2027)
- **Input:** chỉ được dùng claim AR hoặc DE. **Cấm** dùng claim tiếng Anh gốc hoặc ánh xạ bản dịch ngược về chúng.
  - Không dùng dữ liệu ClimateCheck tiếng Anh các năm trước làm cầu nối, vì claim train của chúng chính là bản gốc của các claim này.
- **Model và tài nguyên:** khuyến khích model mã nguồn mở; cho phép model đóng và tài nguyên ngoài để train.
- **Code:** **bắt buộc công khai** (link GitHub) trước hạn nộp hệ thống 04/01/2027. Không có thì bị loại khỏi xếp hạng.
- **Phạm vi tham gia:** chỉ Task 1, hoặc cả hai task; tiếng AR, DE, hoặc cả hai.
- **Translate-test:** dịch claim sang tiếng Anh bên trong hệ thống có lẽ không vi phạm, nhưng chưa được BTC xác nhận. Cần hỏi bằng văn bản.

## 3. Yêu cầu chấm điểm (2027)
- **Task 1:** Recall@2, Recall@5, Recall@10 và B-pref, tính trên top-10. Điểm xếp hạng là trung bình 4 chỉ số, mỗi chỉ số chuẩn hóa sao cho hệ thống hoàn hảo đạt 1.0. Công thức chuẩn hóa chưa công bố.
  - **B-pref** là metric cho trường hợp nhãn không đầy đủ: chỉ phạt khi abstract đã được gán "không liên quan" xếp trên abstract liên quan, bỏ qua abstract chưa gán nhãn.
  - Abstract truy xuất được nhưng chưa có nhãn sẽ được **gán nhãn tự động sau hạn nộp** rồi đưa vào gold.
- **Task 2:** end-to-end macro-F1 trên mọi cặp gold. Cặp gold mà hệ thống **không truy xuất được thì bị tính là NEI**. Vì vậy recall của Task 1 giới hạn trực tiếp điểm Task 2.
- **Cách tính các năm trước** (để tham khảo, không so trực tiếp):
  - 2025: Task 1 = trung bình R@2/5/10 và B-pref. Task 2 = F1 có trọng số (chỉ trên cặp có nhãn) cộng R@10.
  - 2026: Score1.1 = (R@5 + B-pref) / 2; Score1.2 = F1 + R@5.

> **Cần kiểm tra trong code của repo:**
> - Overview 2025 định nghĩa abstract "liên quan" là **chỉ Supports hoặc Refutes**.
> - `PROTOCOL.md` hiện coi mọi cặp gold, **kể cả NEI**, là liên quan.
>
> Nếu 2027 theo định nghĩa của 2025 thì `src/climatecheck/metrics.py` đang tính sai Recall và B-pref. Cần xác nhận với BTC hoặc tab Evaluation của Codabench.

## 4. Kiến trúc model đã công bố

### Baseline chính thức
| Năm | Retrieval | Verification | Điểm |
|---|---|---|---|
| 2025 | BM25 top-1000 → bi-encoder msmarco-MiniLM-L-12-v3 lấy top-20 → cross-encoder ms-marco-MiniLM-L6-v2 lấy top-10 | Yi-1.5-9B-Chat zero-shot | Task 1: 0.285 (R@10 0.344) |
| 2026 | BM25 top-1500 → E5-large-v2 fine-tune (3 epoch, contrastive) → cross-encoder ms-marco-MiniLM-L12-v2 rerank top-150 | DeBERTa NLI fine-tune (MultiNLI, ANLI, FEVER-NLI + dữ liệu task) | Score1.1 0.431; F1 0.679 |

### Đội thắng 2025: Ant Group (Task 1: 0.457, R@10 0.665; Task 2 F1 0.725)
1. **BM25:** chữ thường, bỏ dấu câu và stopword NLTK, giữ **top 5,000** mỗi claim (recall rất cao).
2. **Rerank:** 5 cross-encoder fine-tune.
   - Gồm 4 bge-reranker-large (batch 8 hoặc 16 × margin 0.2 hoặc 0.25) và 1 bge-reranker-v2-m3.
   - Dữ liệu triplet (claim, abstract đúng, abstract sai). Mỗi abstract đúng đi kèm **10 negative ngẫu nhiên + 5 hard negative**.
   - Hard negative: lấy từ top-1000 BM25, rerank bằng bge-reranker gốc, bỏ gold, giữ 500 abstract đầu làm pool.
   - Hàm loss: margin ranking loss.
3. **Fusion:** Reciprocal Rank Fusion (RRF): mỗi model cộng 1/(k + thứ hạng), lấy top-10.
4. **Verification:** Gemini 2.5 Pro chỉ prompting, không fine-tune.
   - Đưa **khoảng 50 cặp một lần** và yêu cầu ít nhất 30% NEI, vì khi hỏi từng cặp riêng thì LLM gần như không bao giờ trả NEI (dưới 1%).

### Đội thắng 2026: ClimateSense (Score1.1 0.466; F1 0.740)
1. **BM25** như trên, top 5,000.
2. **Rerank:** cùng cấu hình 5 reranker của Ant Group.
   - lr 1e-5, 1 epoch, MarginRankingLoss, AdamW, max length 512.
   - Giữ 15% claim làm validation (phân tầng theo nhãn); chọn checkpoint theo độ chính xác trên triplet.
3. **RRF với k = 6.** Mỗi reranker góp top-500, lấy top-10. Nộp đủ 10 abstract thay vì 5 giúp tăng B-pref.
4. **Verification:** gpt-oss-120b zero-shot (vLLM, 1× A100-80GB).
   - Prompt kiểu "bộ phân loại NLI nghiêm ngặt":
     - Chỉ dựa vào abstract.
     - Cùng chủ đề không có nghĩa là Supports; thiếu bằng chứng không có nghĩa là Refutes.
     - Chỉ chọn Refutes khi mâu thuẫn trực tiếp; nếu phân vân thì chọn NEI thay vì Supports.
   - Output JSON (lý do ngắn + nhãn); nếu lỗi thì thử lại, cuối cùng mặc định NEI.
   - **Đã thử và bỏ:** DeBERTa-v3-large cross-encoder, kém hơn LLM trên validation.
- **Hạn chế tự nêu:**
  - Bước đầu chỉ dùng từ khóa (BM25).
  - Ensemble ít đa dạng (4/5 model cùng gốc).
  - LLM tốn kém.
  - Lớp Refutes thiếu dữ liệu.

### Các đội khác đáng chú ý (2025)
- **akiepura_jlam (hạng 2):** BM25 + SPLADE-v3 + BGE-M3 fine-tune, fusion bằng RRF → MiniLM → RankGPT (GPT-4.1).
- **AlexUNLP-FMT (hạng 3):** BM25 + Stella-400M fine-tune → MiniLM → rerank bằng đồ thị tương đồng.
- **EFC:** DeBERTa-v3-large fine-tune đạt gần bằng Qwen3-14B với chỉ khoảng 0.3% thời gian chạy.

## 5. Bài học cho 2027
- **Công thức thắng hai năm liền:** bước đầu recall rất cao (BM25 top-5,000) → ensemble cross-encoder fine-tune với hard negative → RRF → LLM zero-shot với prompt nghiêm ngặt.
- **Năm 2027, bước đầu bằng BM25 hỏng:** claim AR/DE không trùng từ với abstract tiếng Anh (C0 của repo: BM25 gần 0). Cần thay bằng một trong hai cách:
  - **Dense đa ngữ** (bge-m3, multilingual-e5, Qwen3-Embedding) để lấy top-1000 đến 5,000 ứng viên.
  - **Translate-test** (nếu hợp lệ): dịch claim sang tiếng Anh, rồi dùng lại nguyên công thức thắng 2025-2026.
- **Reranker phải đa ngữ:** bge-reranker-v2-m3 đọc được AR/DE, còn bge-reranker-large chủ yếu là tiếng Anh. Đây là điểm khác với công thức cũ.
- **Verification:** LLM zero-shot với prompt nghiêm ngặt là lựa chọn mạnh. LLM đọc được claim AR/DE trực tiếp, nhưng nên so thêm với bản dịch.
  - Coi chừng LLM tránh nhãn NEI.
  - Lớp Refutes là điểm yếu chung.
- **Điểm Task 2 phụ thuộc Task 1:** cặp không truy xuất được bị tính là NEI. Ưu tiên recall top-10 trước khi tối ưu bộ phân loại.
- **Rủi ro:**
  - Tiếng Ả Rập Levantine là phương ngữ ít tài nguyên.
  - Gold test dày hơn train.
  - Định nghĩa "liên quan" chưa rõ (xem mục 3).
