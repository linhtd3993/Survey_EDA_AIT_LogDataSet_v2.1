# Hướng dẫn tái lập

1. Cài môi trường theo `README.md` và `data/README.md`; đặt tám ZIP trong `data/landing/ait_lds/`. Không commit raw ZIP, output hoặc khóa.
2. Chạy Team 2 normalize `events` bằng `mappings/ait_lds/auth_log.yaml`. Đặt `ABSG_INPUT_ROOT`, `ABSG_OUTPUT_ROOT` và khóa HMAC theo `data/README.md`; dùng `--max-rejected-fraction 0.05` cho AIT. Đối soát tỷ lệ DLQ trước khi dùng snapshot.
3. Đặt `$env:AIT_RUN_ID` duy nhất. Chạy lần lượt `python scripts/archive_manifest.py`, `inventory.py`, `profile_events.py`, `extended_time.py`, rồi `verify.py` để tạo và kiểm các đầu vào Survey/EDA A.
4. Tạo snapshot AIT cho B/C bằng `ait_eda.pipeline.build` với run ID mới. Snapshot này là nhánh phân tích riêng, không phải output normalize events của Team 2.
5. Chạy `python scripts/run_submission.py --team2-root . --stages ABC --run-id <run_id>`.
6. Chạy `python scripts/write_submission_reports.py` để cập nhật report/progress, rồi `python -m unittest discover -s tests`.

`source/` được tạo tự động khi chạy notebook để ghim hash input. Nếu cần tái sinh cấu trúc notebook, chạy `python scripts/prepare_submission_notebooks.py` trước bước 5.
