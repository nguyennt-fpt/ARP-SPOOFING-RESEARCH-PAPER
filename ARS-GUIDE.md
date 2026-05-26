# Hướng Dẫn Dùng Academic Research Skills Plugin
## Cho Dự Án: AI-Based ARP Spoofing Detection in LAN

Plugin `academic-research-skills` đã được cài sẵn trong project này.
Mở Claude Code từ thư mục `d:\Workspace\ARP-SPOOFING` là dùng được ngay.

---

## Tổng Quan Workflow Nghiên Cứu

```
[1] Tìm tài liệu      →  /ars-lit-review  hoặc  deep research
[2] Lên kế hoạch bài  →  /ars-plan
[3] Tạo outline       →  /ars-outline
[4] Viết bài          →  /ars-full  (toàn bộ pipeline)
[5] Review bài        →  /ars-full  (giai đoạn peer review)
[6] Sửa theo review   →  /ars-revision
[7] Hoàn thiện        →  /ars-abstract  +  /ars-citation-check
```

---

## Giai Đoạn 1 — Tìm Tài Liệu

### Tìm nhanh (không cần PDF)

Gõ thẳng vào chat (không cần slash command):

```
Search for recent papers (2022–2025) on ARP Spoofing detection using machine learning.
For each paper, give: title, authors, year, venue, method, dataset, key result.
```

```
Find survey papers on Network Intrusion Detection Systems using deep learning,
published in IEEE or ACM after 2021.
```

```
What are the most commonly used datasets for ARP Spoofing or MITM attack detection?
Compare CICIDS2017, CICIDS2018, NSL-KDD in terms of: size, attack types, class balance.
```

### Tạo literature review có cấu trúc

```
/ars-lit-review ARP Spoofing detection using machine learning in LAN environments
```

Plugin sẽ tạo một bài literature review hoàn chỉnh với trích dẫn, phân loại phương pháp,
và đoạn phân tích gap.

### Đọc PDF đã tải về

Bỏ PDF vào `papers/detection/` hoặc `papers/datasets/`, sau đó:

```
Read papers/detection/ten-bai-bao.pdf and summarize:
- Problem: what problem does it solve?
- Method: what ML technique is used?
- Dataset: what data, how many samples?
- Results: accuracy, F1-score, AUC?
- Limitations: what are the weaknesses?
- Relevance: how does this relate to ARP Spoofing detection?
Save summary to notes/ten-bai-bao-summary.md
```

```
Read all PDFs in papers/detection/ and create a comparison table:
| Paper | Year | Method | Dataset | Accuracy | F1 | Key Contribution |
Save to exports/methods-comparison.md
```

---

## Giai Đoạn 2 — Lên Kế Hoạch Bài Báo

```
/ars-plan
```

Plugin sẽ hỏi từng câu để giúp bạn xác định:
- Research question chính
- Cấu trúc từng chương
- Điểm mới so với tài liệu hiện có
- Contribution cụ thể của bài

> **Tip:** Trả lời thật cụ thể. Ví dụ thay vì "dùng ML để detect", hãy nói
> "dùng Random Forest với 15 features từ ARP packet, test trên CICIDS2017".

---

## Giai Đoạn 3 — Tạo Outline Chi Tiết

```
/ars-outline
```

Hoặc nếu đã có hướng đi:

```
/ars-outline

Paper title: AI-Based Detection of ARP Spoofing Attacks in LAN Using Random Forest
Type: IEEE conference paper (6–8 pages)
Method: Random Forest classifier
Dataset: CICIDS2017
Key contribution: [mô tả điểm mới của bạn]
```

Kết quả: outline chi tiết từng section + danh sách bằng chứng cần có.

---

## Giai Đoạn 4 — Viết Bài (Toàn Pipeline)

```
/ars-full
```

Pipeline gồm 6 giai đoạn, mỗi giai đoạn dừng lại để bạn xác nhận:

| Stage | Làm gì |
|---|---|
| Stage 1 | Research — tìm và tổng hợp tài liệu |
| Stage 2 | Write — viết draft hoàn chỉnh |
| Stage 2.5 | Integrity check — kiểm tra hallucination, trích dẫn bịa |
| Stage 3 | Peer review — 5 reviewer giả lập (EIC + 3 reviewer + Devil's Advocate) |
| Stage 4 | Revise — sửa theo review |
| Stage 4.5 | Integrity check lần 2 |
| Stage 5 | Re-review — kiểm tra lại sau khi sửa |
| Stage 6 | Finalize — bài hoàn chỉnh |

> **Quan trọng:** Stage 2.5 và 4.5 là bắt buộc, không thể bỏ qua.
> Đây là nơi plugin kiểm tra xem có trích dẫn bịa hay số liệu sai không.

### Viết từng section riêng lẻ (thay thế cho /ars-full)

**Introduction:**
```
Write an Introduction section (~600 words) for an IEEE paper on ARP Spoofing detection.
Structure:
1. Why network security matters
2. What ARP Spoofing is and its impact
3. Why existing methods are insufficient
4. My proposed approach: [mô tả method của bạn]
5. Contributions (3–4 bullet points)
6. Paper organization
```

**Related Work:**
```
Read all PDFs in papers/detection/ then write a Related Work section (~700 words).
Organize by:
1. Rule-based and signature-based approaches
2. Machine learning approaches
3. Deep learning approaches
4. Anomaly detection approaches
End with a paragraph on how my work differs.
IEEE citation style: [1], [2], etc.
Save to exports/related-work-draft.md
```

**Methodology:**
```
Write a Methodology section for ARP Spoofing detection using [method của bạn].
Subsections:
1. System Overview
2. Data Collection and Preprocessing
3. Feature Extraction (ARP packet features)
4. Model Architecture / Algorithm
5. Training Configuration
```

**Evaluation:**
```
Write an Evaluation section. My results:
- Dataset: CICIDS2017
- Accuracy: X%
- Precision: X%
- Recall: X%
- F1-score: X%
- AUC: X
Compare with baselines: [list baseline methods]
```

---

## Giai Đoạn 5 — Review và Revise

### Chạy peer review giả lập

```
Review this paper [paste nội dung hoặc đính kèm file]
```

Hoặc sau khi đã có draft:

```
/ars-full
```
(chọn mid-entry vào Stage 3 nếu đã có draft)

### Sửa theo reviewer comments

```
/ars-revision-coach

[paste toàn bộ reviewer comments]
```

Plugin phân tích comment → tạo Revision Roadmap + Response Letter skeleton.

```
/ars-revision

[paste draft + reviewer comments]
```

Plugin viết lại bản sửa + Response to Reviewers.

---

## Giai Đoạn 6 — Hoàn Thiện

### Viết abstract song ngữ

```
/ars-abstract
```

Tạo abstract tiếng Anh + tiếng Việt + keywords cho IEEE.

### Kiểm tra trích dẫn

```
/ars-citation-check
```

Kiểm tra lỗi format, thiếu thông tin, trích dẫn không khớp.

### Khai báo sử dụng AI

```
/ars-disclosure IEEE
```

Tạo đoạn khai báo AI usage đúng format cho IEEE submission.

---

## Lưu Kết Quả

Luôn yêu cầu Claude lưu file để không mất khi đóng session:

```
Save this summary to notes/YYYY-MM-DD-ten-chu-de.md
Save this comparison table to exports/methods-comparison.md
Save this draft to exports/related-work-v1.md
```

---

## Lưu Ý Quan Trọng

- **Không bịa trích dẫn** — plugin có integrity check, sẽ bắt nếu Claude bịa
- **Mỗi session độc lập** — Claude không nhớ session trước, luôn mở đúng thư mục này
- **Bạn là người ra quyết định** — plugin hỏi xác nhận ở mỗi stage, đừng bỏ qua
- **PDF phải trong `papers/`** — Claude Code chỉ đọc được file trong project directory

---

## Quick Reference

| Mục tiêu | Lệnh |
|---|---|
| Tìm tài liệu có cấu trúc | `/ars-lit-review [topic]` |
| Lên kế hoạch bài | `/ars-plan` |
| Tạo outline | `/ars-outline` |
| Viết toàn bài | `/ars-full` |
| Phân tích reviewer comment | `/ars-revision-coach` |
| Sửa bài theo review | `/ars-revision` |
| Viết abstract | `/ars-abstract` |
| Kiểm tra trích dẫn | `/ars-citation-check` |
| Khai báo dùng AI | `/ars-disclosure IEEE` |
