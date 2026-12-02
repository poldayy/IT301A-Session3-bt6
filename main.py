"""Giao diện dòng lệnh của Circle K Cash Book."""

from so_quy import (
    make_book, format_money, balance, balances, recent_txs,
    add_tx, summary, top_expenses, benchmark,
)


def print_menu():
    print('\n===== CIRCLE K LÊ LỢI - SỔ QUỸ TRONG CA =====')
    print('1. Xem sổ quỹ')
    print('2. Ghi giao dịch')
    print('3. Báo cáo')
    print('4. Đo hiệu năng')
    print('5. Thoát')


def print_tx(tx):
    code, tx_type, amount = tx
    print(f'{code} | {tx_type} | {format_money(amount)}')


def view_menu(book):
    print('1. Toàn bộ kèm số dư  2. k giao dịch gần nhất')
    choice = input('Chọn cách xem: ').strip()
    match choice:
        case '1':
            for code, tx_type, amount, current in balances(book):
                print(f'{code} | {tx_type} | {format_money(amount)} | số dư {format_money(current)}')
        case '2':
            try:
                k = int(input('Số giao dịch: ').strip())
            except ValueError:
                raise ValueError('Số giao dịch phải là số nguyên dương') from None
            for tx in recent_txs(book, k):
                print_tx(tx)
        case _:
            print('Lựa chọn không hợp lệ.')


def record_tx(book):
    tx_type = input('Loại (THU/CHI): ').strip()
    raw_amount = input('Số tiền (đồng): ').strip()
    try:
        amount = int(raw_amount)
    except ValueError:
        # Để hàm nghiệp vụ kiểm tra và trả thông báo nhất quán.
        amount = raw_amount
    code, current = add_tx(book, tx_type, amount)
    print(f'Đã ghi {code}. Số dư: {format_money(current)}')


def report_menu(book):
    print('1. Tổng thu, tổng chi, số dư  2. Top 3 khoản chi lớn nhất')
    choice = input('Chọn cách báo cáo: ').strip()
    match choice:
        case '1':
            income, expense, current = summary(book)
            print(f'Tổng thu: {format_money(income)}')
            print(f'Tổng chi: {format_money(expense)}')
            print(f'Số dư: {format_money(current)}')
        case '2':
            top = top_expenses(book)
            if not top:
                print('Chưa có khoản chi nào.')
            else:
                for tx in top:
                    print_tx(tx)
        case _:
            print('Lựa chọn không hợp lệ.')


def show_benchmark():
    print('n | tính số dư (ms) | getsizeof list sổ (byte)')
    previous = None
    for n, elapsed, size in benchmark():
        ratio = '' if previous is None or previous == 0 else f' (x{elapsed / previous:.1f})'
        print(f'{n} | {elapsed:.2f}{ratio} | {size}')
        previous = elapsed


def main():
    book = make_book()
    while True:
        print_menu()
        try:
            choice = input('Chọn chức năng (1-5): ').strip()
            match choice:
                case '1':
                    view_menu(book)
                case '2':
                    record_tx(book)
                case '3':
                    report_menu(book)
                case '4':
                    show_benchmark()
                case '5':
                    print(f'Chốt ca với số dư {format_money(balance(book))}. Tạm biệt!')
                    break
                case _:
                    print('Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.')
        except ValueError as error:
            print(f'Lỗi: {error}')
        except (EOFError, KeyboardInterrupt):
            print(f'\nChốt ca với số dư {format_money(balance(book))}. Tạm biệt!')
            break


if __name__ == '__main__':
    main()
