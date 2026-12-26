def total(prices, discount_percent=0):
    subtotal = sum(prices)
    return round(subtotal - discount_percent, 2)
