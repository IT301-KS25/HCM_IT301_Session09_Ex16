"""Giải nén chuỗi lệnh di chuyển cho robot xếp hàng trong kho Tiki."""

CHU_SO = "0123456789"
LENH = "LRUD"
LOI = "Chuỗi lệnh không hợp lệ"


def decode_v1(commands):
    """Chuỗi lệnh đầy đủ sau khi giải nén; k[...] nghĩa là lặp k lần phần trong ngoặc; sai cú pháp báo ValueError("Chuỗi lệnh không hợp lệ")."""
    # Ý tưởng: duyệt một lần từ trái sang phải, dùng stack thay cho đệ quy.
    # Gặp '[' thì cất (số lần lặp, phần đang xây) vào stack rồi xây phần mới;
    # gặp ']' thì lấy ra, lặp phần vừa xây k lần và nối vào phần cũ.
    # Thời gian: O(n + m*d) trường hợp xấu (mỗi tầng sao chép lại phần bên trong), thường gần O(n + m).
    # Bộ nhớ phụ: O(d) cho stack (n: độ dài chuỗi lệnh, m: độ dài kết quả, d: độ sâu lồng).
    stack = []
    current = []
    count = 0
    has_number = False
    for ch in commands:
        if ch in CHU_SO:
            count = count * 10 + int(ch)
            has_number = True
        elif ch == "[":
            if not has_number or count == 0:
                raise ValueError(LOI)
            stack.append((count, current))
            current = []
            count = 0
            has_number = False
        elif ch == "]":
            if has_number or not stack:
                raise ValueError(LOI)
            times, before = stack.pop()
            before.append("".join(current) * times)
            current = before
        elif ch in LENH:
            if has_number:
                raise ValueError(LOI)
            current.append(ch)
        else:
            raise ValueError(LOI)
    if has_number or stack:
        raise ValueError(LOI)
    return "".join(current)


def _decode_block(commands, pos, inside):
    """Đọc từ vị trí pos tới ']' (hoặc hết chuỗi), trả (chuỗi đã giải nén, vị trí kế tiếp)."""
    parts = []
    while pos < len(commands):
        ch = commands[pos]
        if ch in LENH:
            parts.append(ch)
            pos += 1
        elif ch in CHU_SO:
            count = 0
            while pos < len(commands) and commands[pos] in CHU_SO:
                count = count * 10 + int(commands[pos])
                pos += 1
            if count == 0 or pos >= len(commands) or commands[pos] != "[":
                raise ValueError(LOI)
            inner, pos = _decode_block(commands, pos + 1, True)
            parts.append(inner * count)
        elif ch == "]":
            if not inside:
                raise ValueError(LOI)
            return "".join(parts), pos + 1
        else:
            raise ValueError(LOI)
    if inside:
        raise ValueError(LOI)
    return "".join(parts), pos


def decode_v2(commands):
    """Cùng kết quả với decode_v1, cài theo giải pháp thứ hai."""
    # Ý tưởng: đệ quy. Mỗi cặp ngoặc là một lời gọi _decode_block giải nén phần bên trong,
    # rồi lặp k lần. Thời gian: như decode_v1. Bộ nhớ phụ: O(d) khung đệ quy.
    # Nhược điểm: lồng khoảng 1000 tầng thì RecursionError.
    result, _ = _decode_block(commands, 0, False)
    return result


def route_message(commands):
    """Thông báo cho bảng điều khiển robot, dùng giải pháp đã chọn."""
    # Dùng decode_v1 (stack) vì không bị giới hạn độ sâu đệ quy.
    try:
        steps = decode_v1(commands)
    except ValueError as error:
        return f"Từ chối: {error}"
    if len(steps) > 12:
        return f"{len(steps)} bước: {steps[:12]}..."
    return f"{len(steps)} bước: {steps}"


if __name__ == "__main__":
    for cmd in ("3[R]U", "2[L3[R]]D", "10[U]", "R2[]L", "3[R", "2]R", "0[R]", "2[x]"):
        print(f"{cmd!r:12} -> {route_message(cmd)}")
    print("Lồng 3.000 tầng:", route_message("1[" * 3000 + "R" + "]" * 3000))