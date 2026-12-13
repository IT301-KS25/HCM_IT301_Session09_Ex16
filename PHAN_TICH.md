# Phân tích và thiết kế: giải nén chuỗi lệnh robot

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| decode_v1(commands) | commands (str) | str lệnh đầy đủ, ví dụ "2[L3[R]]D" -> "LRRRLRRRD" | Bẫy 1: "10[U]" -> 10 chữ U, "R2[]L" -> "RL", "" -> "". Bẫy 2, 3, 4: ValueError("Chuỗi lệnh không hợp lệ"). Bẫy 5: 3.000 tầng -> "R" |
| decode_v2(commands) | commands (str) | như decode_v1 | Bẫy 1 đến 4 như decode_v1. Bẫy 5: quá khoảng 1000 tầng thì RecursionError (giới hạn mặc định của Python) |
| route_message(commands) | commands (str) | str "N bước: <lệnh>"; dài quá 12 bước thì "N bước: <12 bước đầu>..." | Bẫy 1: chuỗi rỗng -> "0 bước: ". Bẫy 2, 3, 4: "Từ chối: Chuỗi lệnh không hợp lệ". Bẫy 5: "1 bước: R" |

## 2. Giải pháp 1: stack (lặp)

Ý tưởng: Duyệt chuỗi một lần. Gặp [ thì cất (số lần lặp, phần đang xây) vào stack và bắt đầu
phần mới; gặp ] thì lấy ra, lặp phần vừa xây rồi nối vào phần cũ. Độ sâu lồng chỉ là độ dài
của stack (một list), không liên quan tới giới hạn đệ quy.

Minh họa trên 2[L3[R]]D: stack lúc đầu rỗng, current = []. Gặp 2[ cất (2, []). Gặp L
được current = [L]. Gặp 3[ cất (3, [L]). Gặp R được current = [R]. Gặp ] lấy (3, [L]),
current = [L, "RRR"]. Gặp ] lấy (2, []), current = ["LRRRLRRR"]. Gặp D được kết quả
LRRRLRRRD.

Mã giả:


stack <- rỗng; current <- []; count <- 0; has_number <- sai
với mỗi ký tự ch:
    nếu ch là chữ số: count <- count*10 + ch; has_number <- đúng
    nếu ch = '[':
        nếu không has_number hoặc count = 0: báo lỗi
        đẩy (count, current) vào stack; current <- []; count <- 0; has_number <- sai
    nếu ch = ']':
        nếu has_number hoặc stack rỗng: báo lỗi
        (times, before) <- lấy từ stack
        thêm (nối current) lặp times lần vào before; current <- before
    nếu ch thuộc LRUD:
        nếu has_number: báo lỗi
        thêm ch vào current
    ngược lại: báo lỗi
nếu has_number hoặc stack không rỗng: báo lỗi
trả về nối current


## 3. Giải pháp 2: đệ quy

Ý tưởng: Mỗi cặp ngoặc là một bài toán con. Hàm _decode_block đọc tới ] tương ứng và trả
(chuỗi, vị trí kế tiếp). Gặp số k và [ thì gọi chính nó cho phần bên trong rồi lặp k lần.

Minh họa trên 2[L3[R]]D: block ngoài đọc 2, thấy [ nên gọi block A. A đọc L, đọc 3,
thấy [ nên gọi block B. B đọc R, gặp ] trả ("R", 7). A nhận "R", nối "RRR", gặp ] trả
("LRRR", 8). Block ngoài nhận "LRRR", lặp 2 lần được "LRRRLRRR", rồi đọc D.

Mã giả:


hàm block(pos, inside):
    parts <- []
    khi pos còn trong chuỗi:
        nếu ch thuộc LRUD: thêm ch vào parts
        nếu ch là chữ số:
            đọc cả số count; nếu count = 0 hoặc ký tự sau không phải '[': báo lỗi
            (inner, pos) <- block(pos + 1, đúng)
            thêm inner lặp count lần vào parts
        nếu ch = ']':
            nếu không inside: báo lỗi
            trả (nối parts, pos + 1)
        ngược lại: báo lỗi
    nếu inside (thiếu ']'): báo lỗi
    trả (nối parts, pos)


## 4. Đo thời gian và số thao tác

Cách đo: timeit.repeat, mỗi lần chạy 5 lượt, lấy giá trị nhỏ nhất của 5 lần rồi chia 5.
Chuỗi tầng là "1[" * k + "R" + "]" * k. Chuỗi phẳng là "LRUD" * 25000. Để đo
decode_v2 ở 1.000 tầng trở lên, phải nâng sys.setrecursionlimit(20000) trong file đo
(không nâng trong bài nộp).

Hai biến đếm: số ký tự đã đọc và số ký tự phải sao chép khi lặp hoặc nối (chạy bằng bản sao
cùng logic có thêm biến đếm).

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 (đọc, sao chép) | Số thao tác GP2 (đọc, sao chép) |
|---|---|---|---|---|
| 1.000 tầng | 0.000202 | 0.000453 | 3001, 1001 | 3001, 1001 |
| 2.000 tầng | 0.000402 | 0.000946 | 6001, 2001 | 6001, 2001 |
| 4.000 tầng | 0.000821 | 0.001867 | 12001, 4001 | 12001, 4001 |
| Phẳng 100.000 ký tự | 0.004312 | 0.005539 | 100000, 100000 | 100000, 100000 |

Ghi chú: gấp đôi số tầng thì thời gian của cả hai gần như gấp đôi, tức tuyến tính. Với giới
hạn đệ quy mặc định, GP2 chạy được 500 tầng nhưng báo RecursionError ở 1000 tầng.

Phiên bản Python và máy đo: Python 3.12.3, Linux x86_64, Intel Xeon 2.30GHz, 1 CPU.
(Bạn nên chạy lại trên máy của mình và thay số vào bảng.)

## 5. So sánh

| Tiêu chí | Giải pháp 1 (stack) | Giải pháp 2 (đệ quy) |
|---|---|---|
| Thời gian (Big-O) | O(n + m*d) xấu nhất, thường gần O(n + m) | như GP1 |
| Bộ nhớ phụ (Big-O) | O(d), stack là list trên heap | O(d), mỗi tầng một khung đệ quy trên call stack |
| Kết quả đo | nhanh hơn, 0.0008 giây ở 4.000 tầng | chậm hơn khoảng 2 lần (chi phí gọi hàm), lỗi ở 1000 tầng với giới hạn mặc định |
| Dễ đọc, dễ bảo trì | dài hơn, phải tự quản lý stack | ngắn và sát cấu trúc lồng nhau, dễ đọc hơn |
| Phù hợp với bối cảnh | phù hợp: chịu 3.000 tầng, không lỗi giữa chừng | không phù hợp: chuỗi 3.000 tầng sẽ báo lỗi, robot đứng chặn lối |

Giải pháp được chọn: **Giải pháp 1 (stack)** cho route_message. Lý do: đề yêu cầu chịu
3.000 tầng và không bao giờ dừng giữa chừng vì lỗi của bộ giải nén. Bảng đo cho thấy GP2 vượt
giới hạn đệ quy ở 1000 tầng, còn GP1 vừa chạy được vừa nhanh hơn khoảng 2 lần. Phần dễ đọc
của GP2 không đủ bù cho rủi ro robot đứng yên.

## 6. Chạy tay 2[L3[R]]D

| Ký tự | Giải pháp 1 (stack; current) | Giải pháp 2 (lời gọi và giá trị trả về) |
|---|---|---|
| 2 | count = 2; stack = []; current = [] | block ngoài đọc số 2 |
| [ | đẩy (2, []); current = []; stack = [(2, [])] | gọi block A (vị trí 2) |
| L | current = [L] | A: parts = [L] |
| 3 | count = 3 | A đọc số 3 |
| [ | đẩy (3, [L]); current = []; stack = [(2, []), (3, [L])] | A gọi block B (vị trí 5) |
| R | current = [R] | B: parts = [R] |
| ] (vị trí 6) | lấy (3, [L]); current = [L, "RRR"]; stack = [(2, [])] | B trả ("R", 7); A: parts = [L, "RRR"] |
| ] (vị trí 7) | lấy (2, []); current = ["LRRRLRRR"]; stack = [] | A trả ("LRRR", 8); ngoài: parts = ["LRRRLRRR"] |
| D | current = ["LRRRLRRR", D] | ngoài: parts = ["LRRRLRRR", D] |
| hết chuỗi | trả "LRRRLRRRD" | trả "LRRRLRRRD" |

Độ sâu lồng lớn nhất mỗi giải pháp chịu được: GP1 chịu 3.000 tầng và hơn nữa (chỉ bị giới hạn
bởi bộ nhớ vì stack là list). GP2 với giới hạn mặc định chịu khoảng 500 tầng
(đã thử: 500 chạy được, 1000 báo RecursionError).