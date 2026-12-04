# Learning plan: ClimateCheck 2027

> Status: DRAFT (2026-12-04). Kế hoạch tìm hiểu kiến thức **trước khi bắt đầu thí nghiệm**. Thời gian còn lại đến hạn nộp hệ thống (04/01/2027) khoảng 4 tuần, nên plan gói trong **5 ngày** (khoảng 3-4 giờ mỗi ngày); phần "đọc thêm" chỉ làm khi còn thời gian. Đọc kèm `task-rules-architecture.md`, `data.md`, `codabench.md` trong cùng thư mục.

## Cách dùng
- Mỗi chủ đề có: **kiến thức cần nắm**, **tài liệu**, **tự kiểm tra** (trả lời được thì qua), **đầu ra** (ghi chú hoặc notebook nhỏ).
- Tick `[x]` khi xong. Ghi câu hỏi chưa giải được vào mục "Câu hỏi mở" cuối file.
- Không chạy train trên máy cá nhân; thí nghiệm thật làm theo `PROTOCOL.md` và Kaggle runbook của repo.

## Ngày 0: kiến thức nền chung (bỏ qua nếu đã vững)
- [ ] **Transformer encoder và fine-tune** (BERT, DeBERTa): tokenization, `[CLS]`, fine-tune cho phân loại và gán nhãn token.
  - Tài liệu: Hugging Face LLM/NLP Course, chương 1-3 và 7 (https://huggingface.co/learn/llm-course); Devlin et al. 2019 (BERT, arXiv 1810.04805).
  - Tự kiểm tra: khác nhau giữa bi-encoder và cross-encoder; vì sao cần `offset_mapping` khi gán nhãn token.
- [ ] **Đánh giá thực nghiệm đúng cách:** precision/recall/F1, macro vs micro, grouped cross-validation (nhóm theo tài liệu hoặc claim để tránh rò rỉ), nhiều seed, khoảng tin cậy.
  - Tài liệu: `PROTOCOL.md` của repo; scikit-learn `GroupKFold` docs.
  - Tự kiểm tra: vì sao không chia fold theo dòng; vì sao không dùng leaderboard làm dev set.
- [ ] **LoRA / QLoRA và chạy model lớn trên GPU nhỏ** (2× T4, 16 GB mỗi cái): 4-bit, fp16 vs bf16 (T4 không hỗ trợ bf16), gradient accumulation.
  - Tài liệu: Hu et al. 2021 (LoRA, arXiv 2106.09685); Dettmers et al. 2023 (QLoRA, arXiv 2305.14314); PEFT docs.
  - Tự kiểm tra: ước lượng VRAM cho model 7B ở fp16 và 4-bit.

## Ngày 1: Information retrieval cơ bản
- [ ] **BM25 và sparse retrieval:** TF-IDF, BM25 (k1, b), vì sao BM25 hỏng khi claim và abstract khác ngôn ngữ (C0: gần 0).
  - Tài liệu: Robertson & Zaragoza 2009, "The Probabilistic Relevance Framework: BM25 and Beyond"; thư viện `rank_bm25`, `bm25s`.
- [ ] **Metric retrieval:** Recall@K, B-pref (nhãn không đầy đủ), cách chuẩn hóa.
  - Tài liệu: Buckley & Voorhees 2004, "Retrieval Evaluation with Incomplete Information" (SIGIR); trec_eval docs; `src/climatecheck/metrics.py`.
  - Tự kiểm tra: tính tay B-pref cho một ví dụ 10 tài liệu; giải thích vấn đề "relevant có tính NEI không" (xem `task-rules-architecture.md` mục 3).

## Ngày 2: Dense retrieval và truy xuất xuyên ngôn ngữ
- [ ] **Bi-encoder dense retrieval:** DPR, contrastive loss (InfoNCE), in-batch negatives, hard negatives, ANN index (FAISS).
  - Tài liệu: Karpukhin et al. 2020 (DPR, arXiv 2004.04906); Sentence-Transformers docs (training, MultipleNegativesRankingLoss); FAISS wiki.
- [ ] **Embedding đa ngữ:** bge-m3 (dense + sparse + multi-vector), multilingual-e5, Qwen3-Embedding.
  - Tài liệu: Chen et al. 2024 (BGE M3, arXiv 2402.03216); Wang et al. 2024 (mE5, arXiv 2402.05672); Qwen3 Embedding (arXiv 2506.05176).
- [ ] **Cross-lingual IR và translate-test:** dịch truy vấn vs embedding đa ngữ; rủi ro với phương ngữ (Ả Rập Levantine).
  - Tài liệu: tìm survey cross-lingual IR gần đây (ví dụ trên ACL Anthology); NLLB (arXiv 2207.04672) cho dịch máy mở.
  - Tự kiểm tra: ưu và nhược của từng cách; cách nào bị luật 1 cấm.

## Ngày 3: Reranking và fusion
- [ ] **Cross-encoder reranker:** monoBERT, bge-reranker-v2-m3 (đa ngữ), margin ranking loss, hard negative mining.
  - Tài liệu: Nogueira & Cho 2019 (arXiv 1901.04085); FlagEmbedding repo (BAAI); bài Ant Group và ClimateSense (xem `task-rules-architecture.md`).
- [ ] **Reciprocal Rank Fusion:** công thức 1/(k + rank), chọn k.
  - Tài liệu: Cormack, Clarke & Büttcher 2009, "Reciprocal Rank Fusion outperforms Condorcet and individual rank learning methods" (SIGIR).
  - Tự kiểm tra: vì sao RRF không cần chuẩn hóa điểm giữa các model.

## Ngày 4: Claim verification (NLI và LLM)
- [ ] **NLI và fact-checking khoa học:** entailment / contradiction / neutral ↔ Supports / Refutes / NEI; lệch lớp (Refutes 15%).
  - Tài liệu: Wadden et al. 2020 (SciFact, arXiv 2004.14974); Diggelmann et al. 2020 (Climate-FEVER, arXiv 2012.00614); mDeBERTa / XLM-R NLI model cards.
- [ ] **LLM làm verifier:** prompt "strict NLI", guided JSON output, vì sao LLM tránh nhãn NEI (Ant Group phải batch 50 cặp).
  - Tài liệu: bài ClimateSense (prompt ở Appendix A); vLLM docs (structured outputs).
  - Tự kiểm tra: end-to-end macro-F1 bị ảnh hưởng thế nào khi Task 1 bỏ sót gold.

## Ngày 5: Đọc các overview và tự tái hiện pipeline trên giấy
- [ ] Đọc kỹ ClimateCheck 2025 overview (aclanthology.org/2025.sdp-1.24) và 2026 overview (arXiv 2603.26449).
- [ ] Vẽ pipeline 2027 dự kiến (dense đa ngữ → reranker đa ngữ → RRF → verifier), ghi GPU-h ước lượng cho từng bước.
- [ ] Chạy lại `scripts/run_baseline.py` trên máy local (nhẹ, không train) để hiểu dữ liệu và metric.

## Đọc thêm (nếu còn thời gian)
- ColBERT / late interaction (Khattab & Zaharia 2020, arXiv 2004.12832); SPLADE (arXiv 2107.05720); RankGPT (Sun et al. 2023, arXiv 2304.09542).

## Câu hỏi mở (điền trong lúc học)
- 

## Đầu ra mong đợi sau 5 ngày
- Ghi chú ngắn cho từng chủ đề (có thể đặt trong thư mục này, ví dụ `notes-<chu-de>.md`).
- Trả lời được các câu "tự kiểm tra".
- Một danh sách giả thuyết cho cycle C1 (một giả thuyết, một tiêu chí dừng) để đưa vào `cycles.md` khi bắt đầu thí nghiệm.
