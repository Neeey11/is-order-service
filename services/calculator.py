# Модуль расчета стоимости заказа ИС "OrderService" (Версия 1.2.0)

VAT_RATE = 0.20  # НДС 20%

def calculate_order_total(order: dict) -> float:
    """
    Рассчитывает итоговую стоимость заказа с учетом скидки и НДС.
    По ТЗ:
    1. Скидка 10% применяется, если сумма товаров > 5000 руб.
    2. НДС 20% начисляется ПОСЛЕ применения скидки.
    3. Отрицательные цены товаров недопустимы (должно вызываться ValueError).
    """
    items = order.get("items", [])
    subtotal = 0.0
    for item in items:
        subtotal += item["price"] * item["qty"]

    # ОШИБКА 1: НДС начисляется ДО применения скидки (нарушение ТЗ)
    total_with_vat = subtotal * (1 + VAT_RATE)

    if subtotal > 5000:
        total_with_vat = total_with_vat * 0.90

       # Промокод PROMO2026: доп. скидка 15% от базовой суммы при сумме от 10000 руб.
       if order.get("promo") == "PROMO2026" and subtotal >= 10000:
           total_with_vat -= subtotal * 0.15
    
    return round(total_with_vat, 2)
