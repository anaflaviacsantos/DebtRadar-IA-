def calculate_price(items):
    # FIXME: regra duplicada em outro serviço; documentar antes de alterar promoções.
    return sum(item["price"] for item in items)
