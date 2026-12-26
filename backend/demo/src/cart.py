def total(prices, discount_percent=0):
    subtotal = sum(prices)
    return round(subtotal - subtotal * discount_percent / 100, 2)
