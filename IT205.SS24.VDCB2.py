'''
Phần 1: Phân tích lỗi (Code Review)

Câu 1. Khi points là public, bất kỳ đoạn code nào cũng có thể gán giá trị tuỳ ý mà không qua kiểm tra. 
Hậu quả: điểm âm làm sai công thức đổi quà, dữ liệu kiểu chuỗi như "một trăm" khiến phép cộng trừ ném TypeError 
và crash toàn bộ luồng xử lý, đồng thời nếu ghi xuống database thì dữ liệu rác sẽ tích lũy và rất khó phát hiện nguồn gốc lỗi về sau.

Câu 2. Cần dùng decorator @points.setter. Sau khi đã khai báo @property để đọc, 
setter đi kèm cho phép ta chặn và kiểm tra giá trị trước khi gán vào __points. 
Mọi lệnh card.points = x từ bên ngoài đều phải đi qua hàm setter này.

Câu 3. Tham số self trong một instance method có nghĩa là hàm đó cần dùng dữ liệu của đối tượng cụ thể. 
Nhưng is_eligible_for_voucher hoàn toàn không truy cập bất kỳ thuộc tính nào của self 
(không đụng đến points, customer_name, …) — nó chỉ so sánh tham số đầu vào với một hằng số. Truyền self vào 
là giả vờ rằng hàm phụ thuộc vào đối tượng trong khi thực tế không phải. Hệ quả là thu ngân bắt buộc phải tạo một object 
giả mới dùng được hàm này — vừa lãng phí bộ nhớ, vừa gây hiểu nhầm về ý nghĩa thiết kế.

Câu 4. Cần dùng decorator @staticmethod.ls)

'''

# Phần 2: Refactoring - Hệ thống Thẻ Thành Viên Rikkei Coffee — Phiên bản đã sửa lỗi

class MemberCard:
    def __init__(self, customer_name, points=0):
        self.customer_name = customer_name
        # Gán qua setter để kiểm duyệt ngay từ lúc khởi tạo
        self.points = points

    # FIX 1a: @property — cho phép ĐỌC điểm từ bên ngoài một cách an toàn
    @property
    def points(self):
        return self.__points

    # FIX 1b: @points.setter — "bộ lọc" kiểm duyệt trước khi gán vào __points.
    # Mọi lệnh card.points = x đều đi qua đây, kể cả trong __init__.
    @points.setter
    def points(self, value):
        if not isinstance(value, int) or value < 0:
            print(f"[Lỗi] Dữ liệu điểm không hợp lệ! (nhận được: {repr(value)})")
            # Không thay đổi __points nếu dữ liệu lỗi.
            # Trường hợp đặc biệt: lần đầu khởi tạo chưa có __points,
            # gán về 0 để tránh AttributeError khi đọc sau này.
            if not hasattr(self, '_MemberCard__points'):
                self.__points = 0
        else:
            self.__points = value

    def add_points(self, amount):
        """Cộng điểm khi khách mua hàng (có kiểm tra hợp lệ)."""
        if isinstance(amount, int) and amount > 0:
            self.__points += amount
        else:
            print(f"[Lỗi] Số điểm cộng thêm không hợp lệ! (nhận được: {repr(amount)})")

    # FIX 2: @staticmethod — hàm tiện ích thuần tuý, không cần self hay cls.
    # Có thể gọi trực tiếp: MemberCard.is_eligible_for_voucher(250000)
    @staticmethod
    def is_eligible_for_voucher(bill_amount):
        """Kiểm tra hóa đơn có đủ điều kiện tặng Voucher không (>= 200,000 VNĐ)."""
        return bill_amount >= 200_000


print("=" * 55)
print("--- Khởi tạo thẻ thành viên ---")
card1 = MemberCard("Le Van C", 100)
print(f"Khách hàng : {card1.customer_name}")
print(f"Điểm ban đầu: {card1.points}")

# Setter chặn dữ liệu rác 
print("\n--- Thử gán điểm không hợp lệ ---")
card1.points = -50    
card1.points = "một trăm"  
card1.points = 3.5      
print(f"Điểm sau các lần gán lỗi: {card1.points} (không thay đổi)")

print("\n--- Gán điểm hợp lệ ---")
card1.points = 200
print(f"Điểm sau khi gán hợp lệ: {card1.points}")

card1.add_points(50)
print(f"Sau khi cộng thêm 50 điểm: {card1.points}")

# Gọi staticmethod trực tiếp từ Class ---
print("\n--- Kiểm tra Voucher (gọi từ tên Class, không cần object) ---")
for amount in [150_000, 200_000, 350_000]:
    eligible = MemberCard.is_eligible_for_voucher(amount)
    status = "Được tặng Voucher" if eligible else "✗ Chưa đủ điều kiện"
    print(f"  Hóa đơn {amount:,} VNĐ → {status}")