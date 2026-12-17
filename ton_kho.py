"""Sổ tồn kho theo mã SKU của Coolmate, hai giải pháp cùng giao diện."""

import timeit
import re


class StockV1:
    """Giải pháp 1 dùng danh sách các cặp SKU và số lượng.

    Có thể phát sinh ValueError("Không có mã <SKU>") khi tra hoặc xuất
    mã chưa có, và ValueError("Không đủ hàng <SKU> (còn <k>)") khi
    số lượng xuất lớn hơn tồn kho hiện tại.
    """

    def __init__(self):
        self._rows = []  # Mỗi phần tử là [SKU viết hoa, số lượng].

    def add(self, sku, qty):
        """Nhập thêm qty sản phẩm và trả về tồn kho mới."""
        sku = sku.upper()
        for row in self._rows:
            if row[0] == sku:
                row[1] += qty
                return row[1]
        self._rows.append([sku, qty])
        return qty

    def take(self, sku, qty):
        """Xuất qty sản phẩm; báo lỗi nếu mã không tồn tại hoặc thiếu hàng."""
        sku = sku.upper()
        for row in self._rows:
            if row[0] == sku:
                if row[1] < qty:
                    raise ValueError(f"Không đủ hàng {sku} (còn {row[1]})")
                row[1] -= qty
                return row[1]
        raise ValueError(f"Không có mã {sku}")

    def qty(self, sku):
        """Trả về tồn kho của SKU hoặc báo lỗi nếu mã chưa có."""
        sku = sku.upper()
        for row in self._rows:
            if row[0] == sku:
                return row[1]
        raise ValueError(f"Không có mã {sku}")

    def size(self):
        """Trả về số SKU đang được lưu, kể cả SKU có tồn bằng 0."""
        return len(self._rows)

    def pairs(self):
        """Trả về danh sách (SKU, tồn kho)."""
        return [(sku, qty) for sku, qty in self._rows]


class StockV2:
    """Bảng băm chaining tự cài, không dùng dict hoặc set."""

    def __init__(self):
        self._capacity = 8
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

    def _index(self, sku):
        """Tính chỉ số ô chứa SKU trong bảng băm."""
        return hash(sku) % self._capacity

    def _find(self, sku):
        """Tìm cặp [SKU, tồn kho] trong ô tương ứng, hoặc trả về None."""
        for row in self._buckets[self._index(sku)]:
            if row[0] == sku:
                return row
        return None

    def _resize(self):
        """Gấp đôi bảng và phân phối lại các cặp đã lưu."""
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = [[] for _ in range(self._capacity)]
        for bucket in old_buckets:
            for row in bucket:
                self._buckets[self._index(row[0])].append(row)

    def add(self, sku, qty):
        """Nhập thêm qty sản phẩm và trả về tồn kho mới."""
        sku = sku.upper()
        row = self._find(sku)
        if row is not None:
            row[1] += qty
            return row[1]

        # Mở rộng trước khi thêm để hệ số tải sau khi thêm không quá 0,75.
        if (self._size + 1) / self._capacity > 0.75:
            self._resize()
        self._buckets[self._index(sku)].append([sku, qty])
        self._size += 1
        return qty

    def take(self, sku, qty):
        """Xuất qty sản phẩm; báo lỗi nếu mã không tồn tại hoặc thiếu hàng."""
        sku = sku.upper()
        row = self._find(sku)
        if row is None:
            raise ValueError(f"Không có mã {sku}")
        if row[1] < qty:
            raise ValueError(f"Không đủ hàng {sku} (còn {row[1]})")
        row[1] -= qty
        return row[1]

    def qty(self, sku):
        """Trả về tồn kho của SKU hoặc báo lỗi nếu mã chưa có."""
        sku = sku.upper()
        row = self._find(sku)
        if row is None:
            raise ValueError(f"Không có mã {sku}")
        return row[1]

    def size(self):
        """Trả về số SKU đang được lưu, kể cả SKU có tồn bằng 0."""
        return self._size

    def pairs(self):
        """Trả về danh sách (SKU, tồn kho)."""
        return [
            (row[0], row[1])
            for bucket in self._buckets
            for row in bucket
        ]


class Store:
    """Kho lưu sổ tồn đang được sử dụng."""

    def __init__(self, stock):
        self.stock = stock


def make_store(cls=StockV1):
    """Tạo kho mẫu có sẵn 6 mã SKU."""
    stock = cls()
    for sku, qty in (
        ("AT-BASIC-M", 120),
        ("AT-BASIC-L", 80),
        ("QJ-SHORT-M", 45),
        ("TAT-COTTON", 300),
        ("AK-GIO-XL", 12),
        ("QL-JOG-L", 0),
    ):
        stock.add(sku, qty)
    return Store(stock)


def parse(text):
    """Đọc dòng 'SKU xSỐ'; trả về (SKU viết hoa, số lượng)."""
    value = text.strip()
    match = re.fullmatch(r"([A-Za-z0-9-]{3,15})\s+x([0-9]+)", value)
    if match is None:
        raise ValueError(f"Dòng hàng sai dạng: {value}")

    sku = match.group(1).upper()
    qty = int(match.group(2))
    if not 1 <= qty <= 10000:
        raise ValueError(f"Dòng hàng sai dạng: {value}")
    return sku, qty


def switch(store, cls):
    """Đổi cấu trúc sổ tồn và giữ nguyên các mã cùng số lượng."""
    new_stock = cls()
    for sku, qty in store.stock.pairs():
        new_stock.add(sku, qty)
    store.stock = new_stock


def workload(cls, n):
    """Nhập n mã, sau đó xuất kho n lần và tra tồn n lần."""
    stock = cls()
    for i in range(n):
        stock.add("SKU%06d" % i, 5)
    for i in range(n):
        stock.take("SKU%06d" % ((i * 7919) % n), 1)
        stock.qty("SKU%06d" % ((i * 104729) % n))


def benchmark(sizes):
    """Đo workload của hai giải pháp; trả về các dòng (n, ms V1, ms V2)."""
    results = []
    for n in sizes:
        v1_ms = timeit.timeit(lambda: workload(StockV1, n), number=1) * 1000
        v2_ms = timeit.timeit(lambda: workload(StockV2, n), number=1) * 1000
        results.append((n, v1_ms, v2_ms))
    return results
