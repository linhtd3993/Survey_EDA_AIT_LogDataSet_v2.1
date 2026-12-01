# Hướng dẫn tái lập

1. Tạo `configs/local_paths.json` từ file example hoặc đặt `ABSG_TEAM2_ROOT`.
2. Đặt tám ZIP `*_no-pcaps.zip` tại `data/archives/` (đã ignore).
3. Gọi `ait_eda.pipeline.build` với run ID mới để tạo snapshot.
4. Chạy `python scripts/prepare_submission_notebooks.py` khi cần tái sinh source notebook.
5. Chạy `python scripts/run_submission.py --stages ABC`.
6. Chạy `python scripts/write_submission_reports.py`, rồi `python -m unittest discover -s tests`.

Runner tự tìm checkout Team 2 từ biến môi trường, `configs/local_paths.json` hoặc vị trí lân cận; không sửa đường dẫn trong code.
