SUPPORTED = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n^2)"]

def normalize(complexity):
    if not isinstance(complexity, str):
        return None

    cleaned = complexity.replace(" ", "").replace("²", "^2")
    if not cleaned:
        return None

    chars = list(cleaned)
    for idx in range(len(chars)):
        if chars[idx] == "N":
            chars[idx] = "n"
    if chars[0] == "o":
        chars[0] = "O"

    normalized = "".join(chars)
    if normalized == "O(logn)":
        normalized = "O(log n)"
    elif normalized == "O(nlogn)":
        normalized = "O(n log n)"

    if normalized in SUPPORTED:
        return normalized
    return None


def halvings(n):
    count = 0
    while n > 1:                 
        n = n // 2
        count += 1
    return count


def estimate_steps(complexity, n):
    normalized = normalize(complexity)
    if normalized is None or not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        return None

    if normalized == "O(1)":
        steps = 1
    elif normalized == "O(log n)":
        steps = halvings(n)        
    elif normalized == "O(n)":
        steps = n
    elif normalized == "O(n log n)":
        steps = n * halvings(n)    
    else:
        steps = n * n              

    if steps < 1:
        return 1
    return steps


def growth_ratio(complexity, n1, n2):
    steps_1 = estimate_steps(complexity, n1)
    steps_2 = estimate_steps(complexity, n2)
    if steps_1 is None or steps_2 is None:
        return None
    return round(steps_2 / steps_1, 1)


def fits_window(complexity, n, steps_per_second, seconds):
    trimmed = complexity.strip() if isinstance(complexity, str) else str(complexity)
    normalized = normalize(complexity)
    if normalized is None:
        return f"Không hỗ trợ độ phức tạp {trimmed}."

    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        return "Số lượng dữ liệu phải lớn hơn 0."

    steps = estimate_steps(normalized, n)
    allowed_steps = steps_per_second * seconds
    if steps <= allowed_steps:
        return f"Kịp: cần khoảng {steps} bước, khung giờ cho phép {allowed_steps} bước."
    over_steps = steps - allowed_steps
    return f"Không kịp: cần khoảng {steps} bước, vượt {over_steps} bước."


if __name__ == "__main__":
    for c in SUPPORTED:
        print(f"{c:10s} n = 1.000.000:", estimate_steps(c, 1000000))
    print("Tăng khi n từ 1.000 lên 10.000, O(n^2):", growth_ratio("O(n^2)", 1000, 10000))
    print("Tăng khi n từ 1.000 lên 10.000, O(log n):", growth_ratio("o(log N)", 1000, 10000))
    print("O(n log n) với n = 1:", estimate_steps("O(n log n)", 1))
    print(fits_window("O(n log n)", 2000000, 10000000, 7200))
    print(fits_window("O(n²)", 2000000, 10000000, 7200))
    print(fits_window("O(2^n)", 50, 10000000, 7200))
    print(fits_window("O(n)", 0, 10000000, 7200))
