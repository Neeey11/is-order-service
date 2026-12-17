# Модуль формирования сводного отчета по выручке (Версия 1.2.0)
from services.calculator import calculate_order_total

def generate_revenue_report(orders: list) -> dict:
    """
    Формирует сводный отчет по завершенным заказам.
    По ТЗ: учитываются только заказы со статусом 'completed'.
    """
    total_revenue = 0.0
    valid_orders_count = 0

    for order in orders:
        # ОШИБКА 2: Не фильтруются заказы со статусом 'canceled'
        # ОШИБКА 3: Не обрабатываются пустые заказы и заказы с некорректной ценой
        order_sum = calculate_order_total(order)
        total_revenue += order_sum
        valid_orders_count += 1

    # ОШИБКА: При отсутствии валидных заказов или пустом списке произойдет ZeroDivisionError
    average_check = total_revenue / valid_orders_count

    return {
        "orders_processed": valid_orders_count,
        "total_revenue": round(total_revenue, 2),
        "average_check": round(average_check, 2)
    }
