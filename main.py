"""Chương trình menu dòng lệnh tồn kho Coolmate. Chạy: python main.py"""
from ton_kho import StockV1, StockV2, make_store, parse, switch, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== COOLMATE - TỒN KHO =====")
    print("1. Tra tồn theo mã")
    print("2. Nhập kho")
    print("3. Xuất kho")
    print("4. Chọn giải pháp sổ tồn")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store = make_store()
    stock_types = {"1": StockV1, "2": StockV2}
    current_type = StockV1

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            sku = input("Mã SKU: ").strip().upper()
            try:
                print(f"{sku}: tồn {store.stock.qty(sku)}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice in ("2", "3"):
            prompt = "Hàng nhập: " if choice == "2" else "Hàng xuất: "
            try:
                sku, qty = parse(input(prompt))
                if choice == "2":
                    total = store.stock.add(sku, qty)
                    print(f"Đã nhập {qty} {sku}. Tồn: {total}")
                else:
                    total = store.stock.take(sku, qty)
                    print(f"Đã xuất {qty} {sku}. Tồn: {total}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            print("Chọn giải pháp sổ tồn:")
            print("1. Danh sách (StockV1)")
            print("2. Bảng băm (StockV2)")
            selection = input("Chọn giải pháp (1-2): ").strip()
            if selection in stock_types:
                current_type = stock_types[selection]
                switch(store, current_type)
                print(f"Đang dùng giải pháp {selection}, giữ {store.stock.size()} mã.")
            else:
                print("Lựa chọn không hợp lệ.")
        elif choice == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, v1_ms, v2_ms in benchmark(SIZES):
                print(f"{n} | {v1_ms:.1f} | {v2_ms:.1f}")
        elif choice == "6":
            print(f"Sổ tồn có {store.stock.size()} mã. Tạm biệt!")
            return
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
