# Chạy notebook từ xa trên Kaggle

Thư mục này chứa cấu hình đăng nhập cục bộ, hồ sơ từng lượt chạy và báo cáo kết quả của dự án. Dùng hướng dẫn này khi người dùng yêu cầu nộp notebook mới hoặc tiếp tục theo dõi một lượt đã nộp.

## Tài khoản

Tạo token ở [Kaggle → Settings → API](https://www.kaggle.com/settings/api). Mở `accounts.local.json`, thay `your_kaggle_username` bằng username Kaggle và điền token vào `api_token`. Thêm một mục trong `accounts` cho mỗi username, theo cùng cấu trúc JSON. Git bỏ qua file này. Giữ token trong file cục bộ, tránh đưa vào chat, notebook, metadata, log hoặc báo cáo.

Với mỗi lệnh Kaggle, launcher đọc token của tài khoản được giao từ JSON và truyền qua `KAGGLE_API_TOKEN` trong môi trường của đúng tiến trình con. Đặt `KAGGLE_CONFIG_DIR` thành đường dẫn tuyệt đối tới `cli-config/<username>/` để tách cache theo tài khoản. Dùng môi trường riêng cho từng tiến trình khi nộp song song. Tham khảo [tài liệu xác thực Kaggle CLI](https://github.com/Kaggle/kaggle-cli/blob/main/docs/README.md#authentication).

Kaggle có thể xử lý việc một cá nhân sở hữu hoặc vận hành nhiều tài khoản theo [Điều khoản Kaggle](https://www.kaggle.com/terms).

## Phạm vi mỗi đợt chạy

- Dùng đúng danh sách `username → notebook` người dùng chỉ định cho đợt đó, mỗi tài khoản một notebook. Một mục trong file token chỉ cung cấp thông tin đăng nhập.
- Giữ notebook gốc ở vị trí hiện tại. Tạo bản nộp, metadata, log, output và hồ sơ lượt chạy dưới `runs/<batch-id>/`. Git bỏ qua `runs/` và `cli-config/`.
- Đặt báo cáo tổng hợp dưới `reports/<batch-id>.md`. Dùng cùng `batch-id` khi tiếp tục theo dõi một đợt.

## Nộp và theo dõi

1. Xác định executable Kaggle CLI bằng `Get-Command kaggle` hoặc đường dẫn tuyệt đối tới bản đã cài. Dùng `kaggle --version` và kiểm tra tùy chọn của bản cài với `kaggle kernels push --help`. Xác minh thông tin đăng nhập và quyền truy cập các nguồn dữ liệu cần thiết trước khi nộp.
2. Tạo `runs/<batch-id>/<username>/<slug>/submit/` cho bản notebook và `kernel-metadata.json`. Dùng `id` dạng `<username>/<slug>` riêng cho lượt chạy, `code_file` trỏ tới tên file notebook trong thư mục nộp, `kernel_type` là `notebook`, `language` là `python` và `is_private` là `true`. Chọn GPU, Internet và nguồn dữ liệu theo yêu cầu notebook.
3. Ghi `runs/<batch-id>/manifest.json` trước khi nộp. Mỗi mục ghi username, notebook nguồn, `owner/slug` dự kiến và trạng thái. Nộp song song bằng `kaggle kernels push -p <submit-dir>` trong các tiến trình có môi trường đăng nhập riêng. Ghi phiên bản Kaggle trả về vào manifest ngay sau từng lần nộp thành công. Dùng một tiến trình ghi manifest để tránh ghi đè kết quả của các lượt song song.
4. Khi Kaggle đã nhận job, máy có thể tắt. Khi mở máy lại, đọc manifest và gọi `kaggle kernels status <owner/slug/version>` với tài khoản tương ứng. Nếu lần nộp bị gián đoạn và manifest chưa có phiên bản, tra `owner/slug` đã ghi trước khi quyết định nộp lại. Nếu cần theo dõi hoặc nộp thêm job ngay khi máy tắt, trình điều phối phải chạy trên một máy khác hoặc dịch vụ cloud.
5. Khi job thành công, dùng `kaggle kernels output <owner/slug/version> -p <output-dir>` để tải đúng phiên bản về `runs/<batch-id>/<username>/<slug>/output/`. Kiểm tra file kết quả theo notebook. Với job lỗi, ghi trạng thái và nguyên nhân có thể xác minh từ log. Tham khảo [lệnh Kaggle cho notebook](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md).

## Báo cáo kết quả

Ghi một dòng cho mỗi lượt trong `reports/<batch-id>.md`, gồm notebook, tài khoản, phiên bản hoặc link Kaggle, cấu hình liên quan, trạng thái và kết quả đã kiểm tra. Dùng chỉ số do notebook xuất và ghi rõ đơn vị hay cách tổng hợp khi cần. Nếu job lỗi, còn chạy hoặc thiếu file, ghi tình trạng cụ thể và để trống kết quả tương ứng.
