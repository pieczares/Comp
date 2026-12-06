from decimal import Decimal

from models.Produkt import Produkt


class Alarm:
    powiadomiono: bool = False

    def __init__(self, produkt: Produkt, cena: Decimal):
        self.produkt = produkt
        self.cena = cena
        self.aktywny = True
        self.powiadomiono = False

    def zmien_cene(self, cena: Decimal):
        self.cena = cena
        self.powiadomiono = False

    def zmien_aktywnosc(self):
        self.aktywny = not self.aktywny
        self.powiadomiono = False

    def czy_spelniony(self) -> bool:
        oferta = self.produkt.lowest_price()
        if oferta is None:
            return False
        return oferta.cena_brutto <= self.cena

    def sprawdz_powiadomienie(self) -> bool:
        oferta = self.produkt.lowest_price()
        if oferta is not None and oferta.cena_brutto > self.cena:
            self.powiadomiono = False
            return False
        if not self.aktywny or oferta is None:
            return False
        if self.powiadomiono:
            return False
        self.powiadomiono = True
        return True

    def __getstate__(self):
        stan = self.__dict__.copy()
        stan.pop("powiadomiono", None)
        return stan
