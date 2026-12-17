# Модульные тесты ИС "OrderService" (unittest)
import unittest

from services.calculator import calculate_order_total
from services.exporter import generate_revenue_report


def make_order(items, status="completed", **extra):
    """Вспомогательная фабрика заказа."""
    order = {"id": 1, "status": status, "items": items}
    order.update(extra)
    return order


class TestCalculateOrderTotal(unittest.TestCase):
    """Граничные условия расчета стоимости заказа."""

    def test_empty_order_costs_zero(self):
        """Пустой заказ стоит 0 и не вызывает исключения."""
        self.assertEqual(calculate_order_total(make_order([])), 0.0)

    def test_vat_applied_after_discount(self):
        """НДС начисляется после скидки: 45000 -> 40500 -> 48600."""
        order = make_order([{"price": 45000, "qty": 1}])
        self.assertEqual(calculate_order_total(order), 48600.0)

    def test_no_discount_at_threshold(self):
        """Ровно 5000 руб. - скидки нет (порог строго больше)."""
        order = make_order([{"price": 5000, "qty": 1}])
        self.assertEqual(calculate_order_total(order), 6000.0)

    def test_discount_above_threshold(self):
        """Выше порога скидка применяется до НДС."""
        order = make_order([{"price": 5000.01, "qty": 1}])
        expected = round(5000.01 * 0.9 * 1.2, 2)
        self.assertEqual(calculate_order_total(order), expected)

    def test_negative_price_raises_value_error(self):
        """Отрицательная цена недопустима."""
        order = make_order([{"price": -500, "qty": 1}])
        with self.assertRaises(ValueError):
            calculate_order_total(order)

    def test_multiple_items(self):
        """Сумма по нескольким позициям: 7000 -> 6300 -> 7560."""
        order = make_order([
            {"price": 3000, "qty": 2},
            {"price": 1000, "qty": 1},
        ])
        self.assertEqual(calculate_order_total(order), 7560.0)


class TestGenerateRevenueReport(unittest.TestCase):
    """Граничные условия сводного отчета по выручке."""

    def test_canceled_orders_ignored(self):
        """Отмененный заказ не попадает в выручку и средний чек."""
        orders = [
            make_order([{"price": 1000, "qty": 1}], status="completed"),
            make_order([{"price": 99999, "qty": 1}], status="canceled"),
        ]
        report = generate_revenue_report(orders)
        self.assertEqual(report["orders_processed"], 1)
        self.assertEqual(report["total_revenue"], 1200.0)

    def test_empty_list_does_not_raise(self):
        """Пустой список не вызывает ZeroDivisionError."""
        report = generate_revenue_report([])
        self.assertEqual(report["orders_processed"], 0)
        self.assertEqual(report["total_revenue"], 0.0)
        self.assertEqual(report["average_check"], 0.0)

    def test_invalid_order_skipped(self):
        """Заказ с отрицательной ценой пропускается, остальные считаются."""
        orders = [
            make_order([{"price": 3000, "qty": 1}]),
            make_order([{"price": -1, "qty": 1}]),
        ]
        report = generate_revenue_report(orders)
        self.assertEqual(report["orders_processed"], 1)
        self.assertEqual(report["total_revenue"], 3600.0)
        self.assertEqual(len(report["skipped"]), 1)

    def test_average_check(self):
        """Средний чек = выручка / число обработанных заказов."""
        orders = [
            make_order([{"price": 1000, "qty": 1}]),  # 1200
            make_order([{"price": 2000, "qty": 1}]),  # 2400
        ]
        report = generate_revenue_report(orders)
        self.assertEqual(report["total_revenue"], 3600.0)
        self.assertEqual(report["average_check"], 1800.0)


if __name__ == "__main__":
    unittest.main()
