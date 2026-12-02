"""Các hàm nghiệp vụ của Circle K Cash Book CLI."""

import sys
import timeit
from statistics import median

OPENING = 2_000_000
SAMPLE_BOOK = [
    ['GD001', 'THU', 450_000],
    ['GD002', 'CHI', 120_000],
    ['GD003', 'THU', 980_000],
    ['GD004', 'CHI', 300_000],
    ['GD005', 'THU', 215_000],
    ['GD006', 'CHI', 75_000],
]


def make_book():
    """Trả về bản sao độc lập của sổ mẫu."""
    return [tx.copy() for tx in SAMPLE_BOOK]


def make_big_book(n):
    """Tạo sổ giả lập n giao dịch hợp lệ, thu/chi xen kẽ."""
    book = []
    for i in range(n):
        tx_type = 'THU' if i % 2 == 0 else 'CHI'
        book.append([f'GD{i + 1:03d}', tx_type, 10_000])
    return book


def format_money(amount):
    """Định dạng tiền Việt Nam."""
    return f'{amount:,}'.replace(',', '.') + 'đ'


def balance(book):
    """Tính số dư cuối: O(n) thời gian, O(1) bộ nhớ phụ."""
    current = OPENING
    for _, tx_type, amount in book:
        if tx_type == 'THU':
            current += amount
        else:
            current -= amount
    return current


def balances(book):
    """Trả danh sách các dòng [mã, loại, tiền, số dư] trong một lượt duyệt."""
    result = []
    current = OPENING
    for code, tx_type, amount in book:
        if tx_type == 'THU':
            current += amount
        else:
            current -= amount
        result.append([code, tx_type, amount, current])
    return result


def recent_txs(book, k):
    """Lấy tối đa k giao dịch gần nhất, mới nhất trước."""
    if type(k) is not int or k <= 0:
        raise ValueError('Số giao dịch phải là số nguyên dương')
    result = []
    for i in range(len(book) - 1, max(-1, len(book) - k - 1), -1):
        result.append(book[i].copy())
    return result


def add_tx(book, tx_type, amount):
    """Ghi giao dịch và trả (mã, số dư mới); lỗi thì raise ValueError.

    Loại giao dịch phải là THU hoặc CHI.
    Số tiền phải là số nguyên dương.
    Không đủ tiền trong quỹ: số dư <tiền>
    Không thay đổi sổ nếu dữ liệu không hợp lệ.
    """
    if not isinstance(tx_type, str):
        raise ValueError('Loại giao dịch phải là THU hoặc CHI')
    tx_type = tx_type.strip().upper()
    if tx_type not in ('THU', 'CHI'):
        raise ValueError('Loại giao dịch phải là THU hoặc CHI')
    if type(amount) is not int or amount <= 0:
        raise ValueError('Số tiền phải là số nguyên dương')
    current = balance(book)
    if tx_type == 'CHI' and amount > current:
        raise ValueError(f'Không đủ tiền trong quỹ: số dư {format_money(current)}')
    code = f'GD{len(book) + 1:03d}'
    new_balance = current + amount if tx_type == 'THU' else current - amount
    book.append([code, tx_type, amount])
    return code, new_balance


def summary(book):
    """Trả (tổng thu, tổng chi, số dư) bằng một lượt duyệt."""
    total_income = 0
    total_expense = 0
    for _, tx_type, amount in book:
        if tx_type == 'THU':
            total_income += amount
        else:
            total_expense += amount
    return total_income, total_expense, OPENING + total_income - total_expense


def top_expenses(book):
    """Lấy tối đa 3 khoản chi lớn nhất, giữ thứ tự khi bằng tiền.

    Danh sách tạm tối đa 4 phần tử; không sắp xếp sổ gốc.
    """
    top = []
    for tx in book:
        if tx[1] != 'CHI':
            continue
        i = 0
        # Đi qua cả các khoản bằng tiền để giữ thứ tự xuất hiện.
        while i < len(top) and top[i][2] >= tx[2]:
            i += 1
        if i < 3:
            top.insert(i, tx.copy())
            if len(top) > 3:
                top.pop()
    return top


def benchmark():
    """Trả [(n, thời gian ms, kích thước list ngoài byte), ...].

    Mỗi lần timeit đo đúng một lần balance; lấy trung vị 7 lần đo.
    Không tính thời gian tạo dữ liệu vào kết quả.
    """
    result = []
    for n in (20_000, 40_000, 80_000):
        book = make_big_book(n)
        elapsed = median(timeit.repeat(lambda: balance(book), number=1, repeat=7))
        result.append((n, elapsed * 1000, sys.getsizeof(book)))
    return result
