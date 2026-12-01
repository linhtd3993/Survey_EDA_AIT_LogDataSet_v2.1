# Hành động, mục đích và bằng chứng theo checklist

Tài liệu hiện hành chi tiết nằm ở [WORK_SUMMARY.md](WORK_SUMMARY.md) và ba file progress. Bảng dưới nối hành động với checklist cá nhân; không tự đánh dấu mọi tiêu chí đã đạt.

| Checklist | Hành động | Mục đích | Giới hạn |
|---|---|---|---|
| F4, A5, D1 | Chuyển notebook 01 thành từng mục A1.1–A9, code/bảng/giải thích tại ô đo | Reviewer thấy phép kiểm và population trực tiếp | 31 mục chưa đo đủ toàn nguồn |
| A1/A2/A4, D2–D4 | Reader riêng audit/auth; kiểm field theo record type và kiểu nguồn | Tránh gọi mọi dòng là login hoặc mọi acct là actor | Chưa mapping event/actor; các family khác cần parser riêng |
| A8, D6, T3 | Bảng và bốn PNG dùng cùng aggregate; flag có count/denominator và quality log | Truy vết số liệu và quyết định xử lý | Sơ đồ không được dùng thay phép đo |
| F5, B1–B4, D5 | Notebook 02 xử lý 23 mục; ma trận tám nhóm ứng viên, giải thích vô hại và lý do chặn | Công bố mức phù hợp theo câu hỏi, không đánh giá dataset bằng mẫu RBA/LANL | Chưa đo hành vi trên snapshot development |
| F6, C1–C4 | Notebook 03 xử lý 7 mục; spec prototype, code feature và fixture cutoff/tie/late arrival/namespace | Làm cụ thể điều kiện để tạo feature đúng thời điểm | Chưa tích hợp Team 2 scoring; test fixture không là C5 thật |
| T1/T2/T4 | Runner chạy kernel mới, validate JSON và output bằng Team 2; kiểm count/figure/parent lineage | Chứng minh code và artifact hiện tại khớp nhau | Chưa chạy pipeline integration/full test RBA/LANL |
| F7–F10, R2–R4 | report, progress riêng, summary, inventory và draft hồ sơ review | Người khác đọc lại được mục tiêu, file và trạng thái | Chưa mở PR; bộ B/C hoàn tất thực nghiệm còn thiếu |

Kết quả chính thức trong `results_a.json`, `results_b.json`, `results_c.json`. Mọi `not_measured` giữ nguyên nghĩa việc chưa có phép đo/đầu vào; mọi `not_applicable` cần lý do theo ngữ nghĩa AIT. `completed` là trạng thái thực thi, không chứng nhận model-ready.
