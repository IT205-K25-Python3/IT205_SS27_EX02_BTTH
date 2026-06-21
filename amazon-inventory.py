"""
Amazon Inventory Simulator Pro
================================
Áp dụng: Abstract Base Class, Inheritance, Multiple Inheritance + MRO,
         Duck Typing, Operator Overloading, @property, @classmethod, @staticmethod
"""

from abc import ABC, abstractmethod


# ===========================================================================
# ABSTRACT BASE CLASS
# ===========================================================================

class BaseProduct(ABC):
    """
    Lớp trừu tượng làm bộ khung chuẩn cho mọi loại hàng hóa.
    - Không thể khởi tạo trực tiếp (ABC bảo đảm Edge Case 1).
    - Đóng gói __stock_quantity qua name mangling → chỉ đọc qua @property.
    - Định nghĩa contract buộc subclass phải implement import/export.
    """

    # Class attributes – dùng chung toàn hệ thống
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000  # VND / ngày

    def __init__(self, product_code: str, product_name: str):
        self.product_code = product_code
        # Setter tự động chuẩn hóa tên (in hoa, strip khoảng trắng)
        self.product_name = product_name
        # Private attribute – name mangling _BaseProduct__stock_quantity
        self.__stock_quantity = 0

    # ------------------------------------------------------------------
    # product_name property + setter (chuẩn hóa tên)
    # ------------------------------------------------------------------
    @property
    def product_name(self) -> str:
        return self.__product_name

    @product_name.setter
    def product_name(self, value: str):
        self.__product_name = value.strip().upper()

    # ------------------------------------------------------------------
    # stock_quantity – chỉ đọc, không có setter công khai
    # ------------------------------------------------------------------
    @property
    def stock_quantity(self) -> float:
        """Đọc số lượng tồn kho; không có setter để tránh thao túng bừa bãi."""
        return self.__stock_quantity

    # Helper nội bộ để subclass điều chỉnh tồn kho
    def _set_stock(self, value: float):
        self.__stock_quantity = value

    # ------------------------------------------------------------------
    # Abstract methods – buộc subclass phải triển khai
    # ------------------------------------------------------------------
    @abstractmethod
    def import_stock(self, quantity: float):
        """Nhập hàng vào kho."""
        pass

    @abstractmethod
    def export_stock(self, quantity: float):
        """Xuất hàng ra khỏi kho."""
        pass

    # ------------------------------------------------------------------
    # Operator Overloading
    # ------------------------------------------------------------------
    def __add__(self, other):
        """
        __add__: Cộng tổng tồn kho hai sản phẩm.
        Edge Case 3: Nếu 'other' không phải BaseProduct → NotImplemented.
        """
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return int(self.stock_quantity + other.stock_quantity)

    def __lt__(self, other) -> bool:
        """
        __lt__: So sánh tồn kho nhỏ hơn.
        Edge Case 3: Nếu 'other' không phải BaseProduct → NotImplemented.
        """
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity

    # ------------------------------------------------------------------
    # Static & Class Methods
    # ------------------------------------------------------------------
    @staticmethod
    def validate_product_code(product_code: str) -> bool:
        """
        @staticmethod: Không cần instance hay class.
        Hợp lệ khi: đúng 10 ký tự VÀ ký tự đầu là chữ cái.
        """
        return (
            len(product_code) == 10
            and product_code[0].isalpha()
        )

    @classmethod
    def update_warehouse_name(cls, new_name: str):
        """
        @classmethod: Nhận cls thay vì self → cập nhật trên toàn bộ subclass.
        """
        cls.warehouse_name = new_name

    def __str__(self):
        return (
            f"Loại sản phẩm  : {type(self).__name__}\n"
            f"Chuỗi kho      : {self.warehouse_name}\n"
            f"Mã sản phẩm    : {self.product_code}\n"
            f"Tên sản phẩm   : {self.product_name}\n"
            f"Số lượng tồn kho: {self.stock_quantity} đơn vị"
        )


# ===========================================================================
# SUBCLASS 1 – COLD STORAGE PRODUCT
# ===========================================================================

class ColdStorageProduct(BaseProduct):
    """
    Hàng đông lạnh.
    - Ghi đè export_stock: khấu trừ thêm 5% hao hụt bảo quản.
    - apply_cooling_cost(): tính phí vận hành dàn lạnh hàng ngày.
    """

    def __init__(self, product_code: str, product_name: str,
                 required_temperature: float, **kwargs):
        # **kwargs truyền tiếp các tham số còn lại theo MRO chain
        super().__init__(product_code, product_name, **kwargs)
        self.required_temperature = required_temperature  # đơn vị độ C

    def import_stock(self, quantity: float):
        """Nhập kho bình thường – cộng thẳng vào tồn kho."""
        self._set_stock(self.stock_quantity + quantity)
        print(f"Nhập kho thành công! Tồn kho hiện tại: {self.stock_quantity} đơn vị.")

    def export_stock(self, quantity: float):
        """
        Xuất kho đông lạnh: khấu trừ thêm 5% hao hụt trên số lượng xuất.
        Tổng khấu trừ = quantity * 1.05
        """
        loss = quantity * 0.05
        total_deduct = quantity + loss

        if total_deduct > self.stock_quantity:
            print("Giao dịch thất bại! Tồn kho không đủ (kể cả hao hụt 5%).")
            return

        self._set_stock(self.stock_quantity - total_deduct)
        print(f"Xuất kho thành công!")
        print(f"  Số lượng yêu cầu            : {quantity} đơn vị")
        print(f"  Số lượng hao hụt bảo quản (5%): {loss} đơn vị")
        print(f"  Tổng số lượng khấu trừ trong kho: {total_deduct} đơn vị")
        print(f"  Tồn kho còn lại             : {self.stock_quantity} đơn vị")

    def apply_cooling_cost(self) -> float:
        """
        Tính chi phí làm lạnh phát sinh theo ngày.
        Công thức: |required_temperature| * stock_quantity * 30 VND
        (Nhiệt độ càng thấp + hàng càng nhiều → chi phí càng cao)
        """
        cost = abs(self.required_temperature) * self.stock_quantity * 30
        return cost

    def __str__(self):
        base = super().__str__()
        return base + f"\nNhiệt độ yêu cầu: {self.required_temperature} độ C"


# ===========================================================================
# SUBCLASS 2 – HAZARDOUS PRODUCT
# ===========================================================================

class HazardousProduct(BaseProduct):
    """
    Hàng nguy hiểm (hóa chất, chất dễ cháy).
    - max_safety_limit: giới hạn tuyệt đối không được vượt.
    - import_stock bị chặn nếu vượt hạn mức (Edge Case 2).
    """

    def __init__(self, product_code: str, product_name: str,
                 max_safety_limit: float, **kwargs):
        super().__init__(product_code, product_name, **kwargs)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity: float):
        """Chặn nhập nếu tổng kho mới > max_safety_limit."""
        if self.stock_quantity + quantity > self.max_safety_limit:
            print(
                f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá "
                f"hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit})."
            )
            return

        self._set_stock(self.stock_quantity + quantity)
        print(f"Nhập kho thành công! Tồn kho hiện tại: {self.stock_quantity} đơn vị.")

    def export_stock(self, quantity: float):
        """Xuất kho bình thường theo quy trình an toàn."""
        if quantity > self.stock_quantity:
            print("Giao dịch thất bại! Tồn kho không đủ.")
            return

        self._set_stock(self.stock_quantity - quantity)
        print(f"Xuất kho thành công! Tồn kho còn lại: {self.stock_quantity} đơn vị.")

    def __str__(self):
        base = super().__str__()
        return base + f"\nHạn mức an toàn tối đa: {self.max_safety_limit} đơn vị"


# ===========================================================================
# MULTIPLE INHERITANCE – HYBRID PREMIUM PRODUCT
# ===========================================================================

class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    """
    Sản phẩm lai cao cấp: kế thừa từ ColdStorageProduct VÀ HazardousProduct.

    MRO (Method Resolution Order) theo C3 linearization:
    HybridPremiumProduct → ColdStorageProduct → HazardousProduct → BaseProduct → ABC → object

    Xung đột import_stock():
      - Python theo MRO: tìm import_stock ở ColdStorageProduct TRƯỚC.
      - Nhưng ColdStorageProduct.import_stock() không kiểm tra safety limit!
      - Giải pháp: ghi đè import_stock() tại HybridPremiumProduct để
        ÁP DỤNG ĐỒNG THỜI cả kiểm tra hạn mức (logic Hazardous)
        và nhập kho bình thường (logic Cold).

    Xung đột export_stock():
      - Ghi đè để ÁP DỤNG ĐỒNG THỜI hao hụt 5% (Cold) VÀ kiểm tra tồn kho.
    """

    def __init__(self, product_code: str, product_name: str,
                 required_temperature: float, max_safety_limit: float):
        # Cooperative multiple inheritance theo MRO chain:
        # Hybrid → ColdStorage → Hazardous → Base
        # Truyền kwargs để mỗi __init__ nhận đúng tham số
        super().__init__(
            product_code, product_name,
            required_temperature=required_temperature,
            max_safety_limit=max_safety_limit,
        )

    def import_stock(self, quantity: float):
        """
        Hybrid import: kiểm tra hạn mức an toàn (Hazardous) TRƯỚC,
        nếu OK thì nhập kho bình thường (Cold).
        """
        if self.stock_quantity + quantity > self.max_safety_limit:
            print(
                f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá "
                f"hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit})."
            )
            return

        self._set_stock(self.stock_quantity + quantity)
        print(f"Nhập kho Hybrid thành công! Tồn kho hiện tại: {self.stock_quantity} đơn vị.")

    def export_stock(self, quantity: float):
        """
        Hybrid export: áp dụng hao hụt 5% (ColdStorage) và kiểm tra đủ hàng.
        """
        loss = quantity * 0.05
        total_deduct = quantity + loss

        if total_deduct > self.stock_quantity:
            print("Giao dịch thất bại! Tồn kho không đủ (kể cả hao hụt 5%).")
            return

        self._set_stock(self.stock_quantity - total_deduct)
        print(f"Xuất kho Hybrid thành công!")
        print(f"  Số lượng yêu cầu            : {quantity} đơn vị")
        print(f"  Số lượng hao hụt bảo quản (5%): {loss} đơn vị")
        print(f"  Tổng số lượng khấu trừ trong kho: {total_deduct} đơn vị")
        print(f"  Tồn kho còn lại             : {self.stock_quantity} đơn vị")

    def __str__(self):
        return (
            f"Loại sản phẩm  : {type(self).__name__}\n"
            f"Chuỗi kho      : {self.warehouse_name}\n"
            f"Mã sản phẩm    : {self.product_code}\n"
            f"Tên sản phẩm   : {self.product_name}\n"
            f"Số lượng tồn kho: {self.stock_quantity} đơn vị\n"
            f"Nhiệt độ yêu cầu: {self.required_temperature} độ C\n"
            f"Hạn mức an toàn tối đa: {self.max_safety_limit} đơn vị"
        )


# ===========================================================================
# DUCK TYPING – CARRIER AGENTS
# ===========================================================================

class FedExCarrier:
    """Đối tác vận chuyển FedEx. Có ship_package() → Duck Typing hợp lệ."""

    def ship_package(self, product: BaseProduct, quantity: float):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        print("Xác thực đối tác bằng Duck Typing thành công!")
        product.export_stock(quantity)
        print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {quantity} đơn vị.")
        print(f"Số lượng tồn kho cập nhật: {product.stock_quantity} đơn vị.")


class DHLCarrier:
    """Đối tác vận chuyển DHL. Có ship_package() → Duck Typing hợp lệ."""

    def ship_package(self, product: BaseProduct, quantity: float):
        print(f"[Hệ thống DHL]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        print("Xác thực đối tác bằng Duck Typing thành công!")
        product.export_stock(quantity)
        print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {quantity} đơn vị.")
        print(f"Số lượng tồn kho cập nhật: {product.stock_quantity} đơn vị.")


def dispatch_to_carrier(carrier_agent, product: BaseProduct, quantity: float):
    """
    Hàm toàn cục – Duck Typing: không kiểm tra kiểu carrier_agent,
    chỉ cần carrier_agent có ship_package().
    Edge Case 4: Bắt AttributeError nếu thiếu ship_package.
    """
    try:
        carrier_agent.ship_package(product, quantity)
    except AttributeError:
        print("Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật.")


# ===========================================================================
# CLI MENU
# ===========================================================================

def print_menu():
    print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
    print("1. Đăng ký mã hàng hóa mới (Chọn loại sản phẩm)")
    print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
    print("3. Giao dịch Nhập / Xuất kho (Đa hình)")
    print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
    print("5. Kiểm tra tính năng gộp lô hàng & So sánh tồn kho (Overloading)")
    print("6. Điều phối vận chuyển qua Đối tác thứ ba (Duck Typing)")
    print("7. Thoát chương trình")
    print("==========================================")


def feature_1_register(products: list) -> "BaseProduct | None":
    """Đăng ký sản phẩm mới, trả về đối tượng vừa tạo (hoặc None nếu thất bại)."""
    print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
    print("1. Cold Storage Product (Hàng Đông Lạnh)")
    print("2. Hazardous Product (Hàng Nguy Hiểm)")
    print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")

    choice = input("Chọn loại sản phẩm (1-3): ").strip()
    if choice not in ("1", "2", "3"):
        print("Lựa chọn không hợp lệ!")
        return None

    code = input("Nhập mã sản phẩm 10 ký tự: ").strip()
    if not BaseProduct.validate_product_code(code):
        print("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng chữ.")
        return None

    # Kiểm tra trùng mã
    if any(p.product_code == code for p in products):
        print("Mã sản phẩm đã tồn tại trong hệ thống!")
        return None

    name = input("Nhập tên sản phẩm: ")

    try:
        if choice == "1":
            temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
            product = ColdStorageProduct(code, name, temp)
            print(f"Đăng ký sản phẩm Đông Lạnh thành công!")
            print(f"Tên sản phẩm: {product.product_name}")

        elif choice == "2":
            limit = float(input("Nhập hạn mức an toàn tối đa (đơn vị): "))
            product = HazardousProduct(code, name, limit)
            print(f"Đăng ký sản phẩm Nguy Hiểm thành công!")
            print(f"Tên sản phẩm: {product.product_name}")

        else:
            temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
            limit = float(input("Nhập hạn mức an toàn tối đa (đơn vị): "))
            product = HybridPremiumProduct(code, name, temp, limit)
            print(f"Đăng ký sản phẩm Hybrid thành công!")
            print(f"Tên sản phẩm: {product.product_name}")

    except ValueError:
        print("Dữ liệu nhập không hợp lệ (phải là số).")
        return None

    products.append(product)
    return product


def feature_2_info(current_product):
    """Hiển thị thông tin và MRO của sản phẩm hiện tại."""
    if current_product is None:
        print("Chưa có sản phẩm nào được chọn!")
        return

    print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
    print(current_product)

    print("\n--- DANH SÁCH MRO ---")
    for i, cls in enumerate(type(current_product).__mro__):
        print(f"  {i}. {cls.__name__}")


def feature_3_transaction(current_product):
    """Nhập / Xuất kho – đa hình qua import_stock / export_stock."""
    if current_product is None:
        print("Chưa có sản phẩm nào được chọn!")
        return

    print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
    print("1. Nhập kho")
    print("2. Xuất kho")
    choice = input("Chọn giao dịch (1-2): ").strip()

    try:
        qty = float(input("Nhập số lượng: "))
        if qty <= 0:
            print("Số lượng phải lớn hơn 0.")
            return
    except ValueError:
        print("Số lượng không hợp lệ.")
        return

    if choice == "1":
        current_product.import_stock(qty)
    elif choice == "2":
        current_product.export_stock(qty)
    else:
        print("Lựa chọn không hợp lệ.")


def feature_4_cooling(current_product):
    """Tính phí làm lạnh nếu sản phẩm có tính chất đông lạnh."""
    if current_product is None:
        print("Chưa có sản phẩm nào được chọn!")
        return

    if not isinstance(current_product, ColdStorageProduct):
        print("Tính năng này không hỗ trợ cho HazardousProduct thông thường.")
        return

    print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
    print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
    print(f"Nhiệt độ yêu cầu         : {current_product.required_temperature} độ C")
    cost = current_product.apply_cooling_cost()
    print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")


def feature_5_overloading(current_product, products: list):
    """Gộp lô và so sánh tồn kho bằng Operator Overloading."""
    if current_product is None:
        print("Chưa có sản phẩm nào được chọn!")
        return

    others = [p for p in products if p is not current_product]
    if not others:
        print("Không có sản phẩm nào khác trong hệ thống để so sánh.")
        return

    print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO (OPERATOR OVERLOADING) ---")
    print(f"Sản phẩm hiện tại (A): {current_product.product_name} "
          f"(Tồn kho: {current_product.stock_quantity} đơn vị)")
    print("Danh sách sản phẩm đối ứng (B):")
    for i, p in enumerate(others, 1):
        print(f"  {i}. {p.product_code} ({p.product_name} - Tồn kho: {p.stock_quantity} đơn vị)")

    try:
        idx = int(input("Chọn số thứ tự sản phẩm B: ")) - 1
        if idx < 0 or idx >= len(others):
            print("Lựa chọn không hợp lệ.")
            return
    except ValueError:
        print("Nhập số nguyên hợp lệ.")
        return

    product_b = others[idx]

    # __lt__
    lt_result = current_product < product_b
    if lt_result:
        cmp_msg = "Tồn kho sản phẩm A ÍT HƠN tồn kho sản phẩm B."
    else:
        cmp_msg = "Tồn kho sản phẩm A KHÔNG ÍT HƠN tồn kho sản phẩm B."
    print(f"[Kết quả So sánh (__lt__)]: {cmp_msg}")

    # __add__
    total = current_product + product_b
    print(f"[Kết quả Tổng hợp (__add__)]: Tổng số lượng tồn kho của cả 2 mã sản phẩm là: {total} đơn vị.")


def feature_6_duck_typing(current_product):
    """Điều phối vận chuyển qua đối tác bên ngoài (Duck Typing)."""
    if current_product is None:
        print("Chưa có sản phẩm nào được chọn!")
        return

    print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
    print("1. Vận chuyển qua đối tác FedEx")
    print("2. Vận chuyển qua đối tác DHL")
    choice = input("Chọn đối tác vận chuyển (1-2): ").strip()

    try:
        qty = float(input("Nhập số lượng hàng hóa bàn giao: "))
        if qty <= 0:
            print("Số lượng phải lớn hơn 0.")
            return
    except ValueError:
        print("Số lượng không hợp lệ.")
        return

    if choice == "1":
        carrier = FedExCarrier()
    elif choice == "2":
        carrier = DHLCarrier()
    else:
        print("Lựa chọn không hợp lệ.")
        return

    dispatch_to_carrier(carrier, current_product, qty)


def select_current_product(products: list) -> "BaseProduct | None":
    """Cho phép người dùng chọn sản phẩm active từ danh sách."""
    if not products:
        print("Danh sách sản phẩm trống. Hãy đăng ký trước.")
        return None

    print("\n--- CHỌN SẢN PHẨM HIỆN HÀNH ---")
    for i, p in enumerate(products, 1):
        print(f"  {i}. [{type(p).__name__}] {p.product_code} - {p.product_name}")

    try:
        idx = int(input("Chọn số thứ tự: ")) - 1
        if 0 <= idx < len(products):
            return products[idx]
        print("Lựa chọn ngoài phạm vi.")
    except ValueError:
        print("Nhập số nguyên hợp lệ.")
    return None


# ===========================================================================
# MAIN
# ===========================================================================

def main():
    products: list = []
    current_product = None

    while True:
        print_menu()

        # Hiển thị sản phẩm đang active
        if current_product:
            print(f"[Sản phẩm đang chọn]: {current_product.product_code} "
                  f"- {current_product.product_name} "
                  f"({type(current_product).__name__})")

        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            new_p = feature_1_register(products)
            if new_p:
                current_product = new_p  # auto-select sản phẩm vừa tạo

        elif choice == "2":
            # Nếu có nhiều sản phẩm, cho phép chọn trước khi xem
            if products and current_product is None:
                current_product = select_current_product(products)
            feature_2_info(current_product)

        elif choice == "3":
            if len(products) > 1:
                change = input("Đổi sản phẩm active? (y/n): ").strip().lower()
                if change == "y":
                    current_product = select_current_product(products)
            feature_3_transaction(current_product)

        elif choice == "4":
            feature_4_cooling(current_product)

        elif choice == "5":
            feature_5_overloading(current_product, products)

        elif choice == "6":
            feature_6_duck_typing(current_product)

        elif choice == "7":
            print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
            break

        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 7.")


if __name__ == "__main__":
    main()