def authorize_payment(card, amount):
    # TODO: substituir o workaround quando o provedor novo for integrado.
    # A regra atual não possui teste de integração confiável.
    # FIXME: remover retry manual após estabilizar a suíte de testes.
    return legacy_gateway(card, amount)


def legacy_gateway(card, amount):
    return {"approved": True, "amount": amount}
