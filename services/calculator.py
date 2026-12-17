# Модуль расчета стоимости заказа ИС "OrderService" (Версия 1.3.1)
"""Расчет стоимости заказа с учетом клиентской скидки и НДС."""

VAT_RATE = 0.20           # НДС 20 %
DISCOUNT_RATE = 0.10      # клиентская скидка 10 %
DISCOUNT_THRESHOLD = 5000  # порог скидки, руб.


def _to_number(value, what: str) -> float:
    """Приводит значение к числу или возбуждает ValueError."""
    if isinstance(value, bool) or value is None:
        raise ValueError(f"Некорректное значение {what}: {value!r}")
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(f"Некорректное значение {what}: {value!r}") from None


def _validate_item(item) -> tuple[float, int]:
    """Проверяет позицию заказа и возвращает (цена, количество)."""
    if not isinstance(item, dict):
        raise ValueError(f"Позиция заказа должна быть объектом: {item!r}")

    price = _to_number(item.get("price"), "цены")
    qty = _to_number(item.get("qty"), "количества")

    if price < 0:
        raise ValueError(f"Цена товара не может быть отрицательной: {price}")
    if qty < 0 or qty != int(qty):
        raise ValueError(f"Количество товара должно быть целым неотрицательным: {qty}")

    return price, int(qty)


def calculate_order_total(order: dict) -> float:
    """
    Рассчитывает итоговую стоимость заказа с учетом скидки и НДС.
    По ТЗ:
    1. Скидка 10% применяется, если сумма товаров > 5000 руб.
    2. НДС 20% начисляется ПОСЛЕ применения скидки.
    3. Отрицательные цены товаров недопустимы (должно вызываться ValueError).
    4. Пустой заказ (нет товаров) стоит 0 руб. и не приводит к ошибке.
    """
    if not isinstance(order, dict):
        raise ValueError("Заказ должен быть объектом (dict)")

    items = order.get("items") or []
    if not isinstance(items, list):
        raise ValueError("Поле 'items' заказа должно быть списком")

    subtotal = 0.0
    for item in items:
        price, qty = _validate_item(item)
        subtotal += price * qty

    # 1. Клиентская скидка 10 % при сумме позиций строго больше 5000 руб.
    if subtotal > DISCOUNT_THRESHOLD:
        subtotal *= (1 - DISCOUNT_RATE)

    # 2. НДС 20 % начисляется на сумму уже со скидкой.
    total = subtotal * (1 + VAT_RATE)

    return round(total, 2)
