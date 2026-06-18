from abc import ABC, abstractmethod


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, account_name: str):
        if not self.validate_account_number(account_number):
            raise ValueError(
                "Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        self.account_number = account_number
        self.account_name = account_name
        self._balance = 0

    @property
    def balance(self) -> float:
        return self._balance

    @property
    def account_name(self) -> str:
        return self._account_name

    @account_name.setter
    def account_name(self, value: str):
        cleaned_name = value.strip().upper()
        if not cleaned_name:
            raise ValueError("Tên tài khoản không được để trống")
        self._account_name = cleaned_name

    @abstractmethod
    def deposit(self, amount: float) -> bool:
        pass

    @abstractmethod
    def withdraw(self, amount: float) -> bool:
        pass

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name: str):
        cleaned_name = new_name.strip()
        if not cleaned_name:
            raise ValueError("Tên ngân hàng không được để trống")
        cls.bank_name = cleaned_name

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance


class SavingsAccount(BaseAccount):
    def __init__(self, account_number: str, account_name: str, interest_rate: float):
        super().__init__(account_number, account_name)
        if interest_rate < 0:
            raise ValueError("Lãi suất không được âm")
        self.interest_rate = interest_rate

    def deposit(self, amount: float) -> bool:
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0")
            return False
        self._balance += amount
        return True

    def withdraw(self, amount: float) -> bool:
        if amount <= 0:
            print("Số tiền rút phải lớn hơn 0")
            return False
        penalty_fee = amount * 0.02
        total_deduction = amount + penalty_fee
        if self._balance < total_deduction:
            print("Giao dịch thất bại. Số dư không đủ để thanh toán số tiền và phí phạt")
            return False
        self._balance -= total_deduction
        print(f"Phí phạt rút trước hạn (2%): {penalty_fee:,} VND")
        return True

    def apply_interest(self):
        interest_earned = self._balance * self.interest_rate
        self._balance += interest_earned
        return interest_earned


class CreditAccount(BaseAccount):
    def __init__(self, account_number: str, account_name: str, credit_limit: float = 20000000.0):
        super().__init__(account_number, account_name)
        if credit_limit < 0:
            raise ValueError("Hạn mức tín dụng không được âm")
        self.credit_limit = credit_limit

    def deposit(self, amount: float) -> bool:
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0")
            return False
        self._balance += amount
        return True

    def withdraw(self, amount: float) -> bool:
        if amount <= 0:
            print("Số tiền rút phải lớn hơn 0")
            return False
        if self._balance - amount < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép")
        self._balance -= amount
        return True


class DigitalPremiumMixin:
    def cashback_reward(self, amount: float) -> float:
        if amount > 5000000:
            cashback = amount * 0.01
            print(
                f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,} VND) vào tài khoản!")
            return cashback
        return 0.0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number: str, account_name: str, interest_rate: float):
        super().__init__(account_number, account_name, interest_rate)

    def deposit(self, amount: float) -> bool:
        success = super().deposit(amount)
        if success:
            cashback = self.cashback_reward(amount)
            self._balance += cashback
        return success


class VNPayGateway:
    def execute_pay(self, account: BaseAccount, amount: float) -> bool:
        print(
            f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        return account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account: BaseAccount, amount: float) -> bool:
        print(
            f"[Hệ thống Viettel Money]: Đang xử lý giao dịch cho tài khoản {account.account_number}...")
        return account.withdraw(amount)


def process_payment(payment_gateway, account: BaseAccount, amount: float):
    if not hasattr(payment_gateway, "execute_pay") or not callable(getattr(payment_gateway, "execute_pay")):
        raise AttributeError(
            "Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")

    if payment_gateway.execute_pay(account, amount):
        print("Xác thực thanh toán bằng Duck Typing thành công!")
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,} VND.")
    else:
        print("Thanh toán thất bại từ cổng trung gian.")


def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")

        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            type_choice = input("Chọn loại tài khoản (1-3): ").strip()

            if type_choice not in ["1", "2", "3"]:
                print("Lựa chọn không hợp lệ")
                continue

            acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()
            acc_name = input("Nhập tên chủ tài khoản: ")

            try:
                if type_choice == "1":
                    rate = float(
                        input("Nhập lãi suất năm (ví dụ 0.05): ").strip())
                    new_acc = SavingsAccount(acc_num, acc_name, rate)
                    print(
                        f"\nMở tài khoản Tiết kiệm thành công!\nChủ tài khoản: {new_acc.account_name}")
                elif type_choice == "2":
                    limit = float(input(
                        "Nhập hạn mức tín dụng (Ấn Enter để lấy mặc định 20,000,000 VND): ").strip() or 20000000)
                    new_acc = CreditAccount(acc_num, acc_name, limit)
                    print(
                        f"\nMở tài khoản Tín dụng thành công!\nChủ tài khoản: {new_acc.account_name}")
                elif type_choice == "3":
                    rate = float(
                        input("Nhập lãi suất năm (ví dụ 0.05): ").strip())
                    new_acc = HybridAccount(acc_num, acc_name, rate)
                    print(
                        f"\nMở tài khoản Đa năng thành công!\nChủ tài khoản: {new_acc.account_name}")

                accounts.append(new_acc)
                current_account = new_acc
            except ValueError as e:
                print(e)

        elif choice in ["2", "3", "4", "5", "6"] and current_account is None:
            print(
                "\nHệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")

        elif choice == "2":
            print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {type(current_account).__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.account_name}")
            print(f"Số dư: {current_account.balance:,} VND")
            if hasattr(current_account, "interest_rate"):
                print(
                    f"Lãi suất: {current_account.interest_rate * 100}% / năm")
            if hasattr(current_account, "credit_limit"):
                print(
                    f"Hạn mức tín dụng: {current_account.credit_limit:,} VND")
            print(
                f"Thứ tự MRO: {[cls.__name__ for cls in type(current_account).__mro__]}")

        elif choice == "3":
            print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")
            tx_type = input("Chọn giao dịch (1-2): ").strip()

            try:
                amount = float(input("Nhập số tiền giao dịch: ").strip())
                if tx_type == "1":
                    if current_account.deposit(amount):
                        print("Nạp tiền thành công!")
                        print(f"Số dư mới: {current_account.balance:,} VND")
                elif tx_type == "2":
                    if current_account.withdraw(amount):
                        print("Rút tiền thành công!")
                        print(f"Số tiền rút: {amount:,} VND")
                        print(
                            f"Số dư còn lại: {current_account.balance:,} VND")
            except ValueError as e:
                print(f"Lỗi giao dịch: {e}")

        elif choice == "4":
            print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
            if isinstance(current_account, SavingsAccount):
                old_balance = current_account.balance
                interest = current_account.apply_interest()
                print(f"Số dư trước tính lãi: {old_balance:,} VND")
                print(f"Lãi suất năm: {current_account.interest_rate * 100}%")
                print(f"Tiền lãi nhận được: +{interest:,} VND")
                print(
                    f"Số dư mới sau khi cộng lãi: {current_account.balance:,} VND")
            else:
                print("Tính năng không hỗ trợ cho loại tài khoản này.")

        elif choice == "5":
            print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(
                f"Tài khoản hiện tại (A): {current_account.account_name} (Số dư: {current_account.balance:,} VND)")

            available_targets = [
                a for a in accounts if a.account_number != current_account.account_number]
            if not available_targets:
                print(
                    "Hệ thống chưa có tài khoản đối ứng khác để so sánh. Hãy tạo thêm tài khoản ở mục 1.")
                continue

            print("Danh sách tài khoản đối ứng khả dụng:")
            for idx, acc in enumerate(available_targets):
                print(
                    f"{idx}. STK: {acc.account_number} - Tên: {acc.account_name} - Số dư: {acc.balance:,} VND")

            try:
                target_idx = int(
                    input("Chọn số thứ tự tài khoản đối ứng (B): ").strip())
                target_account = available_targets[target_idx]

                is_less = current_account < target_account
                if is_less:
                    print(
                        "[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
                else:
                    print(
                        "[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN HOẶC BẰNG số dư tài khoản B.")

                total_sum = current_account + target_account
                print(
                    f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_sum:,} VND.")
            except (ValueError, IndexError):
                print("Lựa chọn tài khoản đối ứng không hợp lệ.")

        elif choice == "6":
            print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay")
            print("2. Thanh toán qua Viettel Money")
            gateway_choice = input("Chọn cổng thanh toán (1-2): ").strip()

            if gateway_choice == "1":
                gateway = VNPayGateway()
            elif gateway_choice == "2":
                gateway = ViettelMoneyGateway()
            else:
                gateway = object()

            try:
                bill_amount = float(input("Nhập số tiền hóa đơn: ").strip())
                process_payment(gateway, current_account, bill_amount)
                print(f"Số dư mới: {current_account.balance:,} VND.")
            except (ValueError, AttributeError) as e:
                print(f"Lỗi: {e}")

        elif choice == "7":
            print("\nCảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng chọn từ 1 đến 7")


if __name__ == "__main__":
    try:
        instance = BaseAccount("0123456789", "TEST ERROR")
    except TypeError:
        print("[Hệ thống Bảo vệ Trừu tượng]: Bẫy 1 thành công! Không thể tạo thực thể trực tiếp từ lớp trừu tượng BaseAccount.\n")
    main()
