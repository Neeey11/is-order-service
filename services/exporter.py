# Модуль формирования сводного отчета по выручке (Версия 1.3.1)
"""Формирование сводного отчета по завершенным заказам."""

from services.calculator import calculate_order_total


def generate_revenue_report(orders: list) -> dict:
    """
    Формирует сводный отчет по завершенным заказам.
    По ТЗ:
    - учитываются только заказы со статусом 'completed';
    - отмененные заказы игнорируются;
    - пустые заказы и заказы с некорректной ценой не приводят
      к аварийному завершению программы;
    - при отсутствии валидных заказов средний чек равен 0 (без ZeroDivisionError).
    """
    if orders is None:
        orders = []
    if not isinstance(orders, list):
        raise ValueError("Список заказов должен быть списком")

    total_revenue = 0.0
    valid_orders_count = 0
    skipped = []

    for order in orders:
        order_id = order.get("id") if isinstance(order, dict) else None

        # ТЗ: в выручку включаются только заказы со статусом 'completed'.
        if not isinstance(order, dict) or order.get("status") != "completed":
            skipped.append({"id": order_id, "reason": "статус не 'completed'"})
            continue

        try:
            order_sum = calculate_order_total(order)
        except (ValueError, TypeError) as exc:
            # Некорректный заказ пропускается, программа не падает.
            skipped.append({"id": order_id, "reason": str(exc)})
            continue

        total_revenue += order_sum
        valid_orders_count += 1

    # Защита от ZeroDivisionError при пустом списке или отсутствии валидных заказов.
    average_check = (
        total_revenue / valid_orders_count if valid_orders_count else 0.0
    )

    return {
        "orders_processed": valid_orders_count,
        "total_revenue": round(total_revenue, 2),
        "average_check": round(average_check, 2),
        "skipped": skipped,
    }
