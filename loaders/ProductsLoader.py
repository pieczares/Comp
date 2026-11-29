from integrations.Produkt_api import ProduktApi
from loaders.Worker import Worker


class ProductsLoader(Worker):
    """Wątek OffersPage: pobiera jedną stronę produktów (bez ofert).

    Jeśli liczba wszystkich produktów nie jest jeszcze znana, pobiera ją też
    (z uwzględnieniem frazy wyszukiwania `q`).
    Wynik (`done`): krotka (liczba_produktów, lista_produktów).
    Oferty ładuje osobno OffersLoader.
    """

    def __init__(self, token: int, limit: int, offset: int, liczba_produktow: int | None = None,
                 sort: str | None = None, q: str | None = None, parent=None):
        super().__init__(token, parent)
        self._limit = limit
        self._offset = offset
        self._liczba_produktow = liczba_produktow
        self._sort = sort
        self._q = q

    def zadanie(self):
        api = ProduktApi()
        liczba = self._liczba_produktow
        if liczba is None:
            liczba = api.pobierz_produkty_count_api(q=self._q)
        produkty = api.pobierz_produkty_api(
            limit=self._limit, offset=self._offset, sort=self._sort, q=self._q
        )
        return liczba, produkty
