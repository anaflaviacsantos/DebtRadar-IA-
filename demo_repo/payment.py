def authorize_payment(card, amount):
    # TODO: substituir o workaround quando o provedor novo for integrado.
    # A regra atual não possui teste de integração confiável.
    return legacy_gateway(card, amount)


def legacy_gateway(card, amount):
    return {"approved": True, "amount": amount}
