# PHÂN TÍCH VÀ THIẾT KẾ — CIRCLE K CASH BOOK CLI

## 1. Dữ liệu và quy tắc

- Mỗi giao dịch là `[mã, loại, số tiền]`, loại là THU hoặc CHI, số tiền là số nguyên dương (đồng).
- Quỹ đầu ca `OPENING = 2_000_000`. Sổ giữ thứ tự thời gian; giao dịch mới được thêm cuối list.
- Sáu giao dịch mẫu theo đề: GD001 THU 450.000đ; GD002 CHI 120.000đ; GD003 THU 980.000đ; GD004 CHI 300.000đ; GD005 THU 215.000đ; GD006 CHI 75.000đ.
- Tổng thu 1.645.000đ, tổng chi 495.000đ, số dư 3.150.000đ. `make_book()` sao chép từng list con để không làm thay đổi dữ liệu mẫu.

## 2. Input/Output và xử lý bẫy

| Chức năng | Input | Output bình thường | Trường hợp lỗi / biên |
|---|---|---|---|
| Xem toàn bộ | Sổ, chọn 1 rồi 1 | Mỗi giao dịch kèm số dư sau dòng đó | Sổ rỗng: không in dòng giao dịch; sổ dài: một lượt duyệt |
| Xem gần nhất | Sổ, chọn 1 rồi 2, k nguyên dương | Tối đa k dòng, mới nhất trước | k lớn hơn n: lấy toàn bộ theo thứ tự ngược; k sai: `Lỗi: Số giao dịch phải là số nguyên dương` |
| Ghi giao dịch | THU/CHI, số tiền nguyên dương | Ví dụ `Đã ghi GD007. Số dư: 2.650.000đ` khi chi 500.000đ | Loại sai: `Lỗi: Loại giao dịch phải là THU hoặc CHI`; số tiền 0, âm, thập phân, chữ: `Lỗi: Số tiền phải là số nguyên dương` |
| Chi vượt quỹ | CHI, số tiền lớn hơn số dư | Không ghi | `Lỗi: Không đủ tiền trong quỹ: số dư <tiền>`; sổ giữ nguyên. Chi đúng bằng số dư được phép, số dư = 0 |
| Báo cáo tổng | Sổ, chọn 3 rồi 1 | Tổng thu, tổng chi, số dư | Sổ rỗng: thu = chi = 0, số dư = 2.000.000đ |
| Top 3 chi | Sổ, chọn 3 rồi 2 | Tối đa 3 khoản chi giảm dần theo tiền, giữ thứ tự nếu bằng nhau | Không có chi: `Chưa có khoản chi nào.`; không thay đổi sổ |
| Đo hiệu năng | Chọn 4 | Bảng n, thời gian ms, kích thước list ngoài byte | Số đo phụ thuộc máy, không yêu cầu trùng số mẫu |
| Thoát | Chọn 5 | `Chốt ca với số dư <tiền>. Tạm biệt!` | Không tiếp tục vòng lặp |

Menu phụ sai: `Lựa chọn không hợp lệ.`. Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`. Các lỗi dữ liệu được bắt ở main và quay về menu chính.

## 3. Luồng chương trình (mã giả)

```text
book = make_book()
LẶP:
    In menu chính; đọc lựa chọn
    THỬ:
        1: đọc menu xem; tính số dư một lượt hoặc lấy k dòng cuối
        2: đọc loại và số tiền; gọi add_tx; in mã và số dư
        3: đọc menu báo cáo; gọi summary hoặc top_expenses
        4: gọi benchmark; in bảng
        5: in số dư cuối; thoát vòng lặp
        khác: in lỗi menu chính
    NẾU ValueError: in "Lỗi: " + nội dung lỗi; quay về menu
```

Mã giả ghi giao dịch:

```text
Chuẩn hóa loại bằng strip và upper
Kiểm tra loại và số tiền trước khi sửa sổ
current = balance(book)
Nếu CHI và số tiền > current: báo lỗi, không thêm
code = "GD" + (n + 1) định dạng tối thiểu 3 chữ số
Thêm [code, loại, số tiền] vào cuối sổ
Trả code và số dư mới
```

## 4. So sánh cách tính số dư từng dòng

### 4.1. Cộng lại từ đầu cho mỗi dòng (O(n²))

```text
CHO i từ 0 đến n-1:
    current = OPENING
    CHO j từ 0 đến i:
        Nếu THU: current += tiền[j]
        Nếu CHI: current -= tiền[j]
    Lưu số dư current của dòng i
```

Số phép cộng/trừ: `1 + 2 + ... + n = n(n+1)/2`. Với 40.000 giao dịch: **800.020.000 phép**. Thời gian O(n²), bộ nhớ phụ O(1) nếu không tính dữ liệu kết quả.

### 4.2. Một lượt duyệt (O(n))

```text
current = OPENING
CHO mỗi giao dịch trong sổ:
    Nếu THU: current += tiền
    Nếu CHI: current -= tiền
    Lưu [mã, loại, tiền, current]
```

Số phép cộng/trừ: n. Với 40.000 giao dịch: **40.000 phép**; giảm số phép toán 20.000,5 lần. Thời gian O(n), bộ nhớ phụ O(1) không tính kết quả. Hàm `balances` trả list gồm n dòng nên bộ nhớ tính cả kết quả là O(n).

### 4.3. Ước tính và số đo trên môi trường thực thi

- Môi trường: Python 3.13.5, Linux x86_64.
- Cách cộng lại từ đầu: đo trung vị 3 lần với 2.000 giao dịch, mỗi lần chạy một lần: 109.83 ms. Ngoại suy theo số phép cộng/trừ, 40.000 giao dịch ước tính **43.91 giây** (không phải số đo trực tiếp).
- Cách một lượt: đo trung vị 7 lần với 40.000 giao dịch: **3.962 ms**, nhỏ hơn 1 giây. Bao gồm tạo list kết quả, không gồm in ra terminal.
- Hai hàm đo có kiểu dữ liệu kết quả khác nhau (list số dư so với list dòng đầy đủ), nên đây là so sánh minh họa, không phải benchmark tuyệt đối cùng đầu ra.

## 5. Benchmark tính số dư cuối

`benchmark()` tạo sổ giả lập trước, dùng `timeit.repeat(..., number=1, repeat=7)` lấy trung vị thời gian một lần gọi `balance`. `sys.getsizeof(book)` đo list ngoài. Không tính thời gian tạo sổ.

| n | Thời gian (ms) | List ngoài (byte) | Tỷ lệ thời gian | Tỷ lệ bộ nhớ |
|---:|---:|---:|---:|---:|
| 20,000 | 0.730 | 173,016 | — | — |
| 40,000 | 1.396 | 351,064 | 1.91x | 2.03x |
| 80,000 | 2.886 | 711,960 | 2.07x | 2.03x |

Khi n gấp đôi, thời gian và kích thước list ngoài tăng xấp xỉ 2 lần, phù hợp O(n). Tỷ lệ có thể dao động vì tải máy, bộ nhớ đệm CPU và cách Python cấp phát dung lượng list.

`sys.getsizeof(book)` chỉ tính kích thước đối tượng list ngoài và vùng chứa các tham chiếu, **không tính kích thước các list con, chuỗi, số nguyên** mà nó tham chiếu. Muốn đo toàn bộ cấu trúc phải tính đệ quy các đối tượng liên quan và tránh đếm trùng đối tượng dùng chung. Bộ nhớ của dữ liệu sổ là O(n), nhưng bộ nhớ phụ của `balance` là O(1).

## 6. Độ phức tạp

| Hàm | Thời gian xấu nhất | Bộ nhớ phụ (không tính kết quả) |
|---|---|---|
| make_book / make_big_book | O(n) | O(1) |
| balance | O(n) | O(1) |
| balances | O(n) | O(1) |
| recent_txs | O(min(k,n)) | O(1) |
| add_tx | O(n) | O(1)* |
| summary | O(n) | O(1) |
| top_expenses | O(n) | O(1) |
| benchmark (với cỡ sổ tối đa N) | O(N) | O(N) |

*Không tính vùng mở rộng list khi append; append O(1) trung bình khấu hao, có thể O(n) khi cấp phát lại. `add_tx` phải duyệt để biết số dư trước khi thêm. `top_expenses` chỉ giữ tối đa 3 giao dịch (tạm thời 4 khi chèn), nên mỗi giao dịch cần tối đa số bước cố định. Khi bằng tiền, khoản đến sau được đặt sau khoản đến trước; sổ gốc không bị sắp xếp.

## 7. Kiểm thử và giới hạn

Đã chạy 6 nhóm kiểm thử tự xây dựng: dữ liệu và số dư, thêm giao dịch và lỗi, báo cáo/top 3, 40.000 dòng, benchmark, chạy CLI qua subprocess. Tất cả đạt. Không có file `kiem_tra.py` chính thức hoặc khung `so_quy.py` của giảng viên, nên chưa xác minh được chữ ký hàm, docstring lỗi loại/số tiền và hai hàm có sẵn theo bản gốc. Bản này tự triển khai hai hàm tạo dữ liệu và thông báo lỗi còn thiếu dựa trên đề.
