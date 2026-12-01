# Bằng chứng kiểm tra hồ sơ AIT

Mốc Team 2: `b187608`. Ngày kiểm: 01/12/2026 (Việt Nam).

| Phần | Run | Kết quả |
|---|---|---|
| A | `ait_lds-A-20261201T153517Z-6b99a8107920` | 44 mục, 29 bảng, bốn PNG; 6 pass / 2 deviation / 5 not_applicable / 31 not_measured |
| B | `ait_lds-B-20261201T153535Z-5d23dea9f68c` | 23 mục, một ma trận ứng viên; 23 not_measured, chưa có snapshot metric |
| C | `ait_lds-C-20261201T153537Z-fa9c1ab5e901` | 7 mục, một ma trận ứng viên; 7 not_measured, chưa có feature profiling thật |

## Lệnh và kết quả

- `python scripts/run_submission.py --team2-root <Team2-project>`: ba notebook chạy từ kernel mới, lưu bảng/hình/JSON và hoàn thành writer thật.
- `absg_data.eda.results.validate`: schema, số học và yêu cầu hình đạt trên ba JSON. Con số trả về là số bảng, không phải số lỗi.
- `absg_data.eda.results.validate_notebook_outputs`: output thực thi và figure completion đạt.
- `python -m unittest discover -s tests -v`: 23/23 test đạt, gồm test lab cũ và test reader/time, cutoff/tie/late arrival, namespace, fixture replay, parent lineage, figure bytes và count conservation.
- Mọi reference SHA-256 được đối soát với file thực. Notebook đầu vào không output được lưu bất biến trong `runs/<run_id>/inputs/notebook.ipynb`; code cell source khớp notebook đã chạy. Không cần bỏ qua hash notebook hậu thực thi.
- `.gitattributes` giữ nguyên byte của các file đã fingerprint; tránh Git Windows tự đổi LF/CRLF làm lệch SHA-256 khi clone lại. Các thay đổi EOL của manifest/datasheet/recheck khi stage chỉ để lưu đúng byte đã đo, không thay nội dung nghiên cứu.
- Notebook 01 khoảng 1,6 MB, nhỏ hơn giới hạn file 10 MB; 02/03 nhỏ hơn. Chỉ có aggregate an toàn trong output.

## Giới hạn của kiểm thử

Fixture feature replay 1.099 cutoff là dữ liệu tổng hợp; không chứng nhận C5 trên 1.000 đơn vị thật. Chưa chạy pipeline integration của AIT hoặc toàn bộ test RBA/LANL. Validation JSON không chứng nhận feature/model-ready; các phần B/C thực nghiệm còn bị chặn theo protocol.
