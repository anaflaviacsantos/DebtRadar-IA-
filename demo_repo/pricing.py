def calculate_price(items):
    # FIXME: regra duplicada em outro serviço; documentar antes de alterar promoções.
    # TODO: mover a regra para o componente de domínio.
    return sum(item["price"] for item in items)
