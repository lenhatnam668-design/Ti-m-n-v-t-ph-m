# Tiệm Ăn Vặt Phố Đêm

Game web quản lý **quán ăn vặt đường phố**: cá viên chiên, khoai tây lắc, xúc xích nướng, xiên que, trà sữa và trà đào.

## Chạy thử
- Python 3.10+
- `pip install -r requirements.txt`
- `python app.py`
- Mở `http://127.0.0.1:5000`

## Đưa lên Render
1. Đưa toàn bộ thư mục lên GitHub.
2. Render → New → Web Service → kết nối repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Đặt biến môi trường `SECRET_KEY` thành chuỗi ngẫu nhiên dài.

**Lưu ý dữ liệu:** SQLite trên ổ đĩa tạm có thể mất dữ liệu khi deploy/restart. Trước khi mở công khai, hãy cấu hình persistent disk hoặc PostgreSQL và backup.

## Bản thử nghiệm có
- Đăng ký/đăng nhập; mật khẩu được băm.
- Lưu xu, cấp độ, danh tiếng, số đơn đã bán.
- Menu ăn vặt, mua vật phẩm trang trí, nâng cấp tiệm.
- Nhạc nền giai điệu tổng hợp bằng Web Audio.
- VIP thử nghiệm 7 ngày, không thu tiền.

## Chưa có thanh toán thật
VIP hiện chỉ là mô phỏng. Không nhập số thẻ, OTP hay thông tin ngân hàng. Thanh toán thật cần cổng thanh toán hợp lệ, xác minh giao dịch phía máy chủ, bảo vệ chống gian lận, chính sách hoàn tiền/quyền riêng tư và tuân thủ quy định nền tảng. Vì người tạo game chưa đủ 18 tuổi, người giám hộ cần đứng ra quản lý các tài khoản và nghĩa vụ pháp lý phù hợp.

Đây là bộ khung khởi đầu, chưa thể cam kết không lỗi hoặc sẵn sàng thương mại. Cần kiểm thử, bảo mật, giới hạn tần suất đăng nhập, CSRF, lưu trữ dữ liệu bền vững và rà soát chính sách trước khi công khai.
