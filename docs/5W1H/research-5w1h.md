# Research draft (5W1H): ClimateCheck 2027

> Status: DRAFT for review (2026-12-04, updated with priorities and data check). Framework 5W1H: What, Why, Who, When, Where, How. Data availability: see `data.md` in this folder. Based on the task page, `STATUS.md`, `RESEARCH.md`, `cycles.md` (C0) and `PROTOCOL.md`. Prior-work facts come from `RESEARCH.md` and are not re-verified here. Numbers are from grouped CV on train; metric formulas are still UNVERIFIED against the official scorer.

## Ưu tiên vấn đề (P0 = phải xử lý ngay, P1 = quyết định chất lượng, P2 = nếu còn thời gian)
| Mức | Vấn đề | Vì sao | Hành động |
|---|---|---|---|
| P0 | Đăng ký Codabench 18711 cần BTC duyệt | Testing phase đóng 04/01/2027 07:00 GMT+7; chưa duyệt thì không thấy định dạng nộp | Đăng ký ngay, theo dõi trạng thái |
| P0 | Translate-test có hợp lệ theo luật 1 không | Quyết định một nửa thiết kế thí nghiệm (RQ1) | Hỏi BTC bằng văn bản |
| P0 | Bắt buộc link code công khai trước 04/01 | Thiếu link thì bị loại khỏi bảng xếp hạng | Chuẩn bị repo công khai sạch trước khoảng 30/12 |
| P0 | Chưa có số liệu trung thực trên toàn kho | Số C0 dense chỉ trên pool 20.5K (lạc quan) | Chạy stage `index` + `baseline` (bge-m3, 394K abstract) |
| P1 | Công thức Recall@K, B-pref và định dạng nộp chưa xác minh | Có thể chọn sai hệ thống | Đối chiếu tab Evaluation sau khi được duyệt |
| P1 | Rò rỉ fold khi fine-tune (394 abstract là gold của nhiều claim) | Số CV bị thổi phồng | Kiểm tra lại fold trước khi fine-tune |
| P1 | Khoảng cách AR so với DE (0.047 so với 0.146) | Tiếng Ả Rập Levantine là điểm yếu chính | Phân tích lỗi riêng cho AR, thử translate-test nếu hợp lệ |
| P2 | Task 2: lớp Refutes (15%) | Điểm Task 2 phụ thuộc trước hết vào recall Task 1 | Làm sau khi Task 1 ổn định |
| P2 | Test gold dày hơn train (10.8 so với 3.9 cặp/claim) | Số CV lệch so với test | Ghi rõ trong phần Limitations của paper |

## WHAT: bài toán
- **Task 1 (retrieval):** với mỗi claim tiếng Ả Rập (Levantine) hoặc tiếng Đức, trả về top-10 abstract tiếng Anh từ kho 394,269 abstract (OpenAlex + S2ORC). Metric: trung bình chuẩn hóa của Recall@2/5/10 và B-pref, xếp hạng riêng cho AR và DE.
- **Task 2 (verification):** gán nhãn Supports / Refutes / Not Enough Information cho mỗi cặp claim-abstract. Metric: end-to-end macro-F1 trên mọi cặp gold (cặp gold không được truy xuất bị tính là NEI).
- **Dữ liệu:** 780 claim train, 176 claim test; AR và DE dùng cùng claim_id, cùng abstract và nhãn. Nhãn: Supports 46%, NEI 39%, Refutes 15%. Gold abstract chỉ chiếm 0.6% kho. Test dày hơn train (khoảng 10.8 so với 3.9 cặp mỗi claim).
- **Luật quan trọng:** input chỉ được là claim AR/DE (không dùng claim tiếng Anh gốc, không ánh xạ ngược). Bắt buộc công khai code trước 04/01/2027.

### Câu hỏi nghiên cứu
- **RQ1:** Với claim AR/DE, dense retrieval đa ngữ trực tiếp so với translate-test (dịch claim sang tiếng Anh rồi BM25 + reranker tiếng Anh) thì cách nào tốt hơn, và có bổ trợ nhau khi fusion (RRF) không?
- **RQ2:** Khoảng cách hiệu năng giữa tiếng Đức và tiếng Ả Rập Levantine (phương ngữ, ít tài nguyên) lớn đến đâu, và bước nào trong pipeline (retrieval, rerank, verify) gây ra phần lớn khoảng cách?
- **RQ3:** Fine-tune retriever/reranker trên 780 claim (có hard negatives) có lợi hơn mô hình zero-shot không, khi dữ liệu train nhỏ?
- **RQ4 (Task 2):** LLM verifier zero-shot so với multilingual NLI fine-tune, đặc biệt trên lớp Refutes (15%).

## WHY: tại sao đáng làm
- Bản cross-lingual là mới trong năm 2027: chưa có system paper nào cho thiết lập AR/DE → EN, nên một phân tích có hệ thống có giá trị riêng.
- Baseline C0 cho thấy bài toán khó thật sự: BM25 trên claim gốc gần như bằng 0 vì claim và abstract không chung từ vựng.
- Ứng dụng: kiểm chứng thông tin sai về khí hậu trên mạng xã hội bằng ngôn ngữ không phải tiếng Anh, đối chiếu với tài liệu khoa học tiếng Anh.
- Tiếng Ả Rập Levantine là phương ngữ ít tài nguyên, phù hợp chủ đề "non-English scholarly communication" mà workshop khuyến khích.

## WHO: ai liên quan
- Ban tổ chức task: Raia Abu Ahmad, Georg Rehm (DFKI). Câu hỏi gửi qua forum Codabench 18711 hoặc email trên trang task.
- Hệ thống tham chiếu:
  - ClimateCheck 2025, đội thắng Ant Group: BM25 → bge-reranker-large và bge-reranker-v2-m3 fine-tune → LLM phân loại.
  - ClimateCheck 2026, đội thắng ClimateSense: BM25 + 5 BGE reranker, fusion bằng RRF, gpt-oss-120b zero-shot để verify.
  - Baseline chính thức 2026: BM25 → E5 fine-tune → MiniLM cross-encoder → DeBERTa NLI (bản tiếng Anh, không so trực tiếp được).

## WHEN: mốc thời gian
| Mốc | Ngày |
|---|---|
| Dataset và testing phase | đã mở (Codabench: 24/11/2026 đến 04/01/2027 07:00 GMT+7) |
| Nộp hệ thống + link code công khai | 04/01/2027 |
| Nộp paper | 11/01/2027 |
| Thông báo / camera-ready | 08/02 / 16/02/2027 |

Kế hoạch đề xuất:
- Tuần 1: index toàn kho bằng bge-m3, có số liệu full-corpus đầu tiên; hỏi BTC về translate-test.
- Tuần 2: fine-tune retriever với hard negatives; reranker.
- Tuần 3: Task 2 (verifier).
- Khoảng 24/12: đóng băng hệ thống, chạy test, công khai code trước 04/01, viết paper đến 11/01.

## WHERE: dữ liệu, tính toán, nộp bài
- Dữ liệu: HF `rabuahmad/climatecheck-cl` (claims), `rabuahmad/climatecheck_publications_corpus` (394K abstract), tải vào `data/` (gitignored).
- Tính toán: máy local cho baseline nhỏ; Kaggle 2×T4 cho index và fine-tune (`run_kaggle.sh`, stage `index` và `baseline` đã thiết kế, chưa chạy).
- Nộp: Codabench 18711 (cần BTC duyệt đăng ký); paper qua OpenReview.

## HOW: phương pháp
### Hiện trạng (C0, 2026-12-02)
| Hệ thống | AR | DE |
|---|---|---|
| BM25 toàn kho, claim gốc | 0.002 | 0.001 |
| multilingual-e5-small trên pool khoảng 20.5K (lạc quan) | 0.047 | 0.146 |
| Task 2: gán toàn bộ NEI (sàn) | 0.186 | 0.186 |

### Phương pháp ứng viên (ước lượng trên 2×T4)
1. **bge-m3 dense** trên claim AR/DE trực tiếp, index 394K abstract ở độ dài 512 (khoảng 1-1.5 GPU-h), sau đó fine-tune trên 780 claim với hard negatives (khoảng 2 GPU-h).
2. **Hybrid:** bge-m3 dense + sparse, có thể thêm Qwen3-Embedding-0.6B, fusion bằng RRF, rồi cross-encoder rerank top 100-200 (bge-reranker-v2-m3 fine-tune, khoảng 3 GPU-h).
3. **Translate-test:** dịch claim sang tiếng Anh rồi BM25 + reranker tiếng Anh. Chỉ dùng sau khi BTC xác nhận bằng văn bản là hợp lệ. Không dùng dữ liệu ClimateCheck tiếng Anh công khai (claim train trùng với 780 claim này).
4. **Task 2:** LLM verifier zero-shot (Qwen3-8B hoặc Qwen2.5-14B 4-bit) hoặc mDeBERTa / XLM-R NLI fine-tune với class weight (Refutes chỉ 15%). Recall của Task 1 quyết định phần lớn điểm Task 2.

### Thiết kế đánh giá (theo `PROTOCOL.md`)
- 5-fold CV nhóm theo claim_id (AR và DE của một claim cùng fold), seed 42/123/2024 khi khám phá, 5 seed cho ứng viên.
- Giả thuyết xác nhận:
  - H1: bge-m3 toàn kho hơn BM25 ít nhất 3 điểm Recall@10.
  - H2: fine-tune retriever tăng điểm trung bình Task 1 hơn 1 SD.
  - H3: reranker fine-tune tăng ít nhất 1 điểm so với retriever tốt nhất của H2.
- Kill criterion: bỏ dense-only nếu không hơn translate-test BM25 ít nhất 3 điểm Recall@10; bỏ fine-tune reranker nếu lợi ích CV dưới 1 điểm.

### Đóng góp dự kiến cho paper
- So sánh có hệ thống dense đa ngữ, translate-test và hybrid cho truy xuất bằng chứng khoa học xuyên ngôn ngữ, tách theo AR và DE.
- Phân tích lỗi theo ngôn ngữ và theo nhãn (Refutes so với NEI).

## Rủi ro và câu hỏi mở
- Translate-test có vi phạm luật 1 không: chưa được BTC xác nhận.
- Định dạng file nộp và công thức metric chính thức (Recall@K, B-pref) chưa được kiểm tra.
- Test gold dày hơn train, và các abstract chưa gán nhãn được gán sau deadline, nên số CV có thể lệch so với điểm test.
- Fold có thể bị rò rỉ khi fine-tune vì 394 abstract là gold của nhiều claim: cần kiểm tra lại fold.
