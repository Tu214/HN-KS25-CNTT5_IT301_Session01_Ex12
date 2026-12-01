# Phân tích và thiết kế: ước lượng thời gian chạy báo cáo đêm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `normalize(complexity)` | `complexity` (`str`) | Một trong 5 chuỗi chuẩn thuộc `SUPPORTED` (`"O(1)"`, `"O(log n)"`, `"O(n)"`, `"O(n log n)"`, `"O(n^2)"`) | Bẫy 1 (`" o(log N) "`, `"O( n log n )"`, `"O(n²)"`): chuỗi chuẩn tương ứng; Bẫy 2 (`"O(n^3)"`, `"O(2^n)"` hoặc không phải `str`): `None` |
| `estimate_steps(complexity, n)` | `complexity` (`str`), `n` (`int`) | Số nguyên `int` (số bước ước lượng, tối thiểu là `1`) | Bẫy 2 (không hỗ trợ): `None`; Bẫy 3 (`n == 1` với `O(log n)` / `O(n log n)`): `1`; Bẫy 4 (`n <= 0`): `None`; Bẫy 5 (`n` lớn): số nguyên chính xác |
| `growth_ratio(complexity, n1, n2)` | `complexity` (`str`), `n1` (`int`), `n2` (`int`) | Số thực `float` (`round(steps2 / steps1, 1)`) | Khi `complexity` không hỗ trợ hoặc `n1 <= 0` hoặc `n2 <= 0` (một trong hai ước lượng là `None`): `None` |
| `fits_window(complexity, n, steps_per_second, seconds)` | `complexity` (`str`), `n`, `steps_per_second`, `seconds` (`int`) | `"Kịp: cần khoảng <steps> bước, khung giờ cho phép <limit> bước."` hoặc `"Không kịp: cần khoảng <steps> bước, vượt <steps - limit> bước."` | Bẫy 2 (không hỗ trợ): `"Không hỗ trợ độ phức tạp <complexity.strip()>."`; Bẫy 4 (`n <= 0`): `"Số lượng dữ liệu phải lớn hơn 0."` |

## 2. Các bước chuẩn hóa

Thứ tự các bước biến một chuỗi bất kỳ thành dạng chuẩn trong `normalize(complexity)`:
1. **Bước 1 — Bỏ khoảng trắng:** Kiểm tra `isinstance(complexity, str)` và xóa mọi khoảng trắng trong chuỗi (`s = complexity.replace(" ", "")`).
2. **Bước 2 — Chuẩn hóa chữ hoa/thường:** Đưa toàn bộ chữ cái về chữ thường để `N` thành `n`, sau đó chuyển chữ `o` đầu tiên thành `O` (`"O" + s.lower()[1:]`).
3. **Bước 3 — Chuẩn hóa ký tự mũ:** Thay thế ký tự `²` thành `^2` (`s.replace("²", "^2")`).
4. **Bước 4 — Khôi phục khoảng trắng chuẩn & đối chiếu:** Đổi `"O(nlogn)"` thành `"O(n log n)"` và kiểm tra chuỗi kết quả có nằm trong `SUPPORTED` hay không (nếu không thì trả về `None`).

| Cách viết | Sau bước 1 (bỏ khoảng trắng) | Sau bước 2 (`N` -> `n`, `o` đầu -> `O`) | Sau bước 3 (`²` -> `^2`) | Kết quả (sau bước 4) |
|---|---|---|---|---|
| `" o(log N) "` | `"o(logN)"` | `"O(logn)"` | `"O(logn)"` | `"O(log n)"` |
| `"O( n log n )"` | `"O(nlogn)"` | `"O(nlogn)"` | `"O(nlogn)"` | `"O(n log n)"` |
| `"O(n²)"` | `"O(n²)"` | `"O(n²)"` | `"O(n^2)"` | `"O(n^2)"` |

## 3. Mã giả của estimate_steps; vì sao dùng halvings

```text
HAM estimate_steps(complexity, n):
    chuan = normalize(complexity)
    NEU chuan IS None HOAC n <= 0:
        TRA VE None

    NEU chuan == "O(1)":
        steps = 1
    NEU KHONG NEU chuan == "O(log n)":
        steps = halvings(n)
    NEU KHONG NEU chuan == "O(n)":
        steps = n
    NEU KHONG NEU chuan == "O(n log n)":
        steps = n * halvings(n)
    NEU KHONG NEU chuan == "O(n^2)":
        steps = n * n

    NEU steps < 1:
        steps = 1
    TRA VE steps
```

- **Vì sao phải dùng lại `halvings` thay vì tự tính log:** `halvings(n)` dùng phép chia lấy phần nguyên liên tiếp (`n = n // 2`) trên kiểu số nguyên `int` của Python, cho ra đúng số lần chia đôi chính xác tuyệt đối với mọi `n` lớn, tránh sai số làm tròn của số thực `float` khi dùng `math.log` và tuân thủ đúng quy ước của bảng nghiệp vụ.

## 4. growth_ratio của O(n) và O(log n)

- **Với `O(n)`:** Số bước ước lượng bằng chính `n`, nên tỉ lệ tăng từ `n1` lên `n2` là $\frac{n_2}{n_1}$ (luôn bằng `n2 / n1`, ví dụ tăng từ `1.000` lên `10.000` cho tỉ lệ `10.0`).
- **Với `O(log n)`:** Số lần chia đôi tăng theo phép cộng thay vì phép nhân: mỗi lần $n$ tăng gấp đôi thì số bước chỉ tăng thêm `1`, tăng gấp $10$ lần thì số bước chỉ tăng thêm khoảng $\log_2(10) \approx 3{,}32$ bước. Khi `n` tăng từ `1.000` (`9` bước) lên `10.000` (`13` bước), tỉ lệ $\frac{13}{9} \approx 1{,}4$ rất gần `1`.

## 5. Độ phức tạp

| Hàm | Thời gian | Lý do |
|---|---|---|
| `halvings` | `O(log n)` | Vòng lặp `while n > 1` chia đôi `n` (`n = n // 2`) ở mỗi lượt, nên chạy đúng $\lfloor \log_2 n \rfloor$ lượt. |
| `estimate_steps` | `O(log n)` | Các bước kiểm tra và phép nhân số nguyên tốn `O(1)`, chi phí lớn nhất là lời gọi hàm `halvings(n)` tốn `O(log n)`. |

- **Vì sao công cụ ước lượng `O(n^2)` với `n = 2.000.000` vẫn chạy tức thì:** Công cụ chỉ thực hiện một phép nhân số nguyên `n * n` (`O(1)` thao tác) để tính ra con số `4000000000000`, chứ không thực hiện vòng lặp lồng nhau chạy $n^2$ lần thật sự.