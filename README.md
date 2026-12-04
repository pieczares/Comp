# Comp

**Comp** to desktopowa aplikacja kliencka GUI (PySide6) przeznaczona do przeglądania i porównywania ofert produktów z różnych hurtowni udostępnianych przez backend **CompServer**. Aplikacja eliminuje konieczność ręcznego sprawdzania cen u wielu dostawców, oferując wyszukiwanie i sortowanie katalogu, zarządzanie ulubionymi, śledzenie alarmów cenowych, kompletowanie koszyka z odświeżaniem cen na żywo oraz eksport listy zakupów do pliku PDF.

## Główne funkcje

- **Ekran startowy z nawigacją kafelkową (`HomePage`)**: okno główne (`Sklep`, domyślny rozmiar `900×600`) z szybkim przejściem do czterech modułów: *Przeglądaj ofertę*, *Koszyk*, *Ulubione* oraz *Alarmy cenowe*.
- **Przeglądanie, wyszukiwanie i sortowanie katalogu (`OffersPage`)**:
  - 3-kolumnowa siatka kart produktów (`ProductCard`) z animowanymi, pulsującymi szkieletami ładowania (`ProductPlaceholder`, `20` sztuk na czas pobierania).
  - Wyszukiwanie po nazwie produktu lub kodzie po stronie serwera z opóźnieniem debounce `400 ms`, limitem `100` znaków, przyciskiem czyszczenia oraz natychmiastowym zatwierdzaniem klawiszem `Enter`.
  - Sortowanie po stronie serwera: `Domyślnie` (`kod`), `Nazwa A–Z` (`nazwa_asc`), `Nazwa Z–A` (`nazwa_desc`), `Cena rosnąco` (`cena_asc`) oraz `Cena malejąco` (`cena_desc`).
  - Paginacja (`<` / `>`) z wyborem liczby produktów na stronie (`20`, `50`, `100`) i automatycznym powrotem na początek listy, gdy offset znajdzie się poza zakresem dostępnych wyników.
  - Dwuetapowe ładowanie asynchroniczne bez blokowania interfejsu: `ProductsLoader` pobiera liczbę i listę produktów (`/produkty/count`, `/produkty`), a `OffersLoader` równolegle (maks. `6` wątków w `ThreadPoolExecutor`) dociąga oferty (`/produkty/oferta`) i na bieżąco aktualizuje najniższą cenę netto/brutto oraz jednostkę (`szt` / `kg`) na kartach. Obsługa anulowania nieaktualnych żądań za pomocą tokenów, mechanizm fail-fast po `3` kolejnych błędach bez żadnego sukcesu oraz przycisk „Spróbuj ponownie”.
- **Szczegóły produktu (`ProductDetailsPage`, `OffersTable`)**:
  - Wyświetlanie pełnej nazwy, kodu EAN, przycisku ulubionych (`FavoriteButton`) oraz tabeli wszystkich ofert hurtowni posortowanej rosnąco według ceny brutto.
  - Bezpośrednia zmiana ilości w koszyku dla każdej hurtowni z osobna za pomocą kontrolki `QuantityChanger` (przyciski `-`/`+` oraz pole liczbowe w zakresie `0–99999`).
  - Automatyczne pobieranie ofert w tle po wejściu na kartę produktu, jeśli nie zostały jeszcze załadowane.
- **Koszyk i eksport listy zakupów do PDF (`CartPage`, `CartTable`, `GeneratorPdf`)**:
  - Tabela koszyka z kolumnami: *Hurtownia*, *Nazwa produktu*, *Cena netto*, *Cena brutto*, *Jednostka*, *W koszyku* (`QuantityChanger`) oraz przyciskiem `Usuń`.
  - Automatyczne, równoległe odświeżanie aktualnych cen z serwera przy otwarciu koszyka (`PricesLoader` → `GET /produkty/cena`, maks. `6` wątków, fail-fast po `3` błędach bez sukcesu). Zmiana ilości lub usunięcie pozycji przebudowuje tabelę lokalnie bez dodatkowych zapytań sieciowych.
  - Eksport koszyka do pliku **PDF** (`lista_zakupow.pdf`, format A4, marginesy `15 mm`, czcionka `Segoe UI`, `QPdfWriter` + `QTextDocument`): pozycje pogrupowane alfabetycznie według hurtowni, z datą wygenerowania, kodem, nazwą, ceną netto/brutto, ilością i jednostką oraz podsumowaniem sum netto i brutto dla każdej hurtowni. Przycisk generowania PDF jest nieaktywny podczas pobierania cen lub gdy pobranie ceny choćby jednej pozycji zakończyło się błędem.
- **Ulubione (`FavoritesPage`, `FavoriteButton`)**:
  - Dodawanie i usuwanie produktów z ulubionych (ikona `♥` / `♡`) z poziomu kart katalogu, szczegółów produktu oraz listy ulubionych.
  - Tabela ofert dla każdego ulubionego produktu posortowana alfabetycznie według nazwy hurtowni, z automatycznym odświeżaniem ofert w tle oraz szybkim przyciskiem `AlarmButton`.
- **Alarmy cenowe (`AlarmsPage`, `AlarmButton`)**:
  - Konfiguracja docelowej ceny brutto (`0.01 – 1 000 000.00 zł`) z widoku *Ulubione* (domyślnie podpowiadana najniższa znana cena brutto).
  - Odświeżanie ofert w tle przy otwarciu zakładki *Alarmy cenowe* i prezentacja aktualnego stanu: `Cena osiągnięta!` (gdy najniższa cena brutto ≤ cena docelowa), `Alarm aktywny, czekam na spadek ceny` lub `Alarm wyłączony`.
  - Możliwość zmiany ceny docelowej, włączania/wyłączania oraz usuwania alarmów.
- **Lokalne zapisywanie stanu**: automatyczny odczyt przy starcie i zapis przy zamknięciu aplikacji (`app.aboutToQuit`) w plikach binarnych `pickle`: `koszyk.pkl`, `ulubione.pkl`, `alarmy.pkl`.

## Stos technologiczny

| Kategoria | Technologia / Biblioteka | Szczegóły z repozytorium |
| :--- | :--- | :--- |
| Język i środowisko | Python 3.10+ | Środowisko `.venv` z Python `3.14.5` (w kodzie użyta składnia unii typów `X \| Y`) |
| Interfejs graficzny i PDF | `PySide6` (`6.12.0`) | Styl `Fusion`, arkusz `style.qss`, `QPdfWriter` i `QTextDocument` |
| Komunikacja HTTP | `requests` (`2.34.2`) | Współdzielona sesja `requests.Session`, `HTTPAdapter(pool_maxsize=16)`, timeout `(10, 30)` s |
| Współbieżność | `threading`, `concurrent.futures` | Wątki daemon + `ThreadPoolExecutor` (`MAX_WATKOW = 6`), sygnały Qt (`Signal`) |
| Trwałość i obliczenia | `pickle`, `decimal.Decimal` | Serializacja koszyka, ulubionych i alarmów; precyzyjne operacje na kwotach |
| Pakowanie (Windows) | `PyInstaller` (`6.22.3`) | Plik `Comp.spec`, tryb okienkowy (`console=False`) |

## Architektura i struktura katalogów

Aplikacja rozdziela odpowiedzialności pomiędzy warstwę prezentacji (`ui`), wątki robocze (`loaders`), integracje zewnętrzne i generowanie dokumentów (`integrations`) oraz czyste modele domenowe (`models`). Komunikacja z serwerem nigdy nie blokuje wątku GUI — wszystkie wywołania `ProduktApi` odbywają się w klasach dziedziczących po `Worker(QObject)`, które przekazują wyniki do interfejsu przez sygnały Qt i weryfikują aktualność żądania za pomocą tokenów.

```mermaid
flowchart LR
    Entry["main.py"] --> MW["MainWindow (QStackedWidget)"]
    Entry <--> PKL["Pliki stanu: koszyk.pkl, ulubione.pkl, alarmy.pkl"]

    subgraph UI["Warstwa UI (PySide6)"]
        HP["HomePage"]
        OP["OffersPage"]
        PD["ProductDetailsPage"]
        CP["CartPage / CartTable"]
        FP["FavoritesPage"]
        AP["AlarmsPage"]
    end

    MW --> UI
    OP --> PL["ProductsLoader"]
    OP & PD & FP & AP --> OL["OffersLoader (ThreadPoolExecutor: 6)"]
    CP --> PRL["PricesLoader (ThreadPoolExecutor: 6)"]

    PL & OL & PRL --> API["ProduktApi (requests.Session)"]
    API <--> SRV["CompServer REST API"]

    CP --> PDF["GeneratorPdf (QPdfWriter)"]
    PDF --> OUT["Plik lista_zakupow.pdf"]
```

### Struktura katalogów

```text
Comp/
├── main.py                      # Punkt wejścia: styl Fusion, style.qss, odczyt/zapis .pkl
├── style.qss                    # Arkusz stylów Qt (paleta kolorów, kafelki, karty, tabele)
├── integrations/
│   ├── Produkt_api.py           # Klient REST API (ProduktApi) oraz wyjątek BladApi
│   └── GeneratorPdf.py          # Generator listy zakupów w formacie PDF (A4)
├── loaders/
│   ├── Worker.py                # Klasa bazowa wątku roboczego z tokenem i anulowaniem
│   ├── ProductsLoader.py        # Pobieranie liczby i strony produktów
│   ├── OffersLoader.py          # Równoległe pobieranie ofert dla listy kodów EAN
│   └── PricesLoader.py          # Równoległe odświeżanie cen pozycji w koszyku
├── models/
│   ├── Produkt.py               # Model produktu z listą ofert i najniższą ceną
│   ├── Oferta.py                # Dataclass Oferta (hurtownia, ceny netto/brutto, jednostka)
│   ├── ProduktWKoszyku.py       # Pozycja koszyka (EAN, hurtownia, ilość, ceny)
│   ├── Koszyk.py                # Zarządzanie pozycjami w koszyku
│   ├── Ulubione.py              # Lista ulubionych produktów
│   ├── Alarm.py                 # Pojedynczy alarm cenowy (cena docelowa, status)
│   └── Alarmy.py                # Kolekcja alarmów cenowych
└── ui/
    ├── MainWindow.py            # Główne okno z QStackedWidget
    ├── HomePage.py              # Ekran startowy z kafelkami nawigacyjnymi
    ├── OffersPage.py            # Katalog produktów z wyszukiwarką, sortowaniem i paginacją
    ├── ProductDetailsPage.py    # Szczegóły produktu i lista ofert hurtowni
    ├── CartPage.py              # Strona koszyka i eksport do PDF
    ├── CartTable.py             # Tabela koszyka z odświeżaniem cen na żywo
    ├── FavoritesPage.py         # Widok ulubionych produktów z tabelami ofert
    ├── AlarmsPage.py            # Widok zarządzania alarmami cenowymi
    ├── OffersTable.py           # Tabela ofert na stronie szczegółów produktu
    ├── ProductCard.py           # Karta produktu na siatce katalogu
    ├── ProductPlaceholder.py    # Animowany szkielet ładowania karty produktu
    ├── FavoriteButton.py        # Przycisk dodawania/usuwania z ulubionych
    ├── AlarmButton.py           # Przycisk ustawiania alarmu cenowego
    └── QuantityChanger.py       # Kontrolka zmiany ilości produktu w koszyku
```

## Wymagania wstępne

- **Python >= 3.10** (projekt rozwijany na wersji `3.14.5`).
- Działająca instancja serwera **CompServer** (domyślnie oczekiwana pod adresem `http://127.0.0.1:8000`).

## Instalacja i konfiguracja

Repozytorium nie zawiera pliku `requirements.txt` ani `pyproject.toml`. Zależności należy zainstalować ręcznie w środowisku wirtualnym:

1. **Sklonuj repozytorium:**
   ```bash
   git clone https://github.com/pieczares/Comp.git
   cd Comp
   ```

2. **Utwórz i aktywuj środowisko wirtualne:**
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - Linux / macOS:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Zainstaluj wymagane pakiety:**
   ```bash
   pip install PySide6 requests
   ```
   Opcjonalnie, jeśli chcesz budować plik wykonywalny `.exe`:
   ```bash
   pip install pyinstaller
   ```

## Konfiguracja (Zmienne środowiskowe)

| Zmienna | Wymagana | Wartość domyślna | Opis |
| :--- | :--- | :--- | :--- |
| `COMP_API_URL` | Nie | `http://127.0.0.1:8000` | Bazowy adres URL backendu `CompServer` używany przez `integrations/Produkt_api.py`. |

### Lokalne pliki danych

Przy zamykaniu okna aplikacja zapisuje stan użytkownika w bieżącym katalogu roboczym (pliki są uwzględnione w `.gitignore`):
- `koszyk.pkl` — zawartość koszyka (`Koszyk`),
- `ulubione.pkl` — lista ulubionych produktów (`Ulubione`),
- `alarmy.pkl` — skonfigurowane alarmy cenowe (`Alarmy`).

## Uruchomienie i przykłady użycia

1. **Upewnij się, że serwer `CompServer` jest uruchomiony** (domyślnie na `http://127.0.0.1:8000`).
2. **Uruchom aplikację kliencką:**
   ```bash
   python main.py
   ```
3. **Uruchomienie z niestandardowym adresem serwera:**
   - Windows (PowerShell):
     ```powershell
     $env:COMP_API_URL="http://192.168.1.10:8000"
     python main.py
     ```
   - Linux / macOS (Bash):
     ```bash
     COMP_API_URL=http://192.168.1.10:8000 python main.py
     ```

### Typowy przepływ pracy w aplikacji

1. Na ekranie głównym wybierz **Przeglądaj ofertę**, wyszukaj interesujące produkty i posortuj je np. według najniższej ceny.
2. Kliknij wybraną kartę produktu, aby przejść do **Szczegółów produktu**, porównać oferty hurtowni i dodać żądaną ilość do koszyka (`QuantityChanger`).
3. Oznacz najważniejsze pozycje ikoną serca (`♥`), a następnie w widoku **Ulubione** ustaw docelową cenę alarmu (`AlarmButton`). Status osiągnięcia progu sprawdzisz w module **Alarmy cenowe**.
4. Przejdź do **Koszyka**, poczekaj na automatyczne pobranie aktualnych cen i kliknij **Generuj listę pdf**, aby zapisać zestawienie zakupów pogrupowane według hurtowni.

### Wykorzystywane endpointy API (`CompServer`)

Klient `ProduktApi` wykonuje żądania `GET` z nagłówkiem `Accept: application/json`:
- `GET /produkty` — lista produktów z parametrami `kod`, `limit`, `offset`, `sort`, `q`.
- `GET /produkty/count` — całkowita liczba produktów pasujących do frazy `q`.
- `GET /produkty/oferta` — oferty dla produktu (`kod`, opcjonalnie `hurtownia_id`).
- `GET /produkty/cena` — aktualna cena produktu dla pary `(hurtownia, kod)`.

## Budowanie pliku wykonywalnego (PyInstaller)

Na Windows można zbudować samodzielny plik `dist/Comp.exe` bez okna konsoli (`console=False`) wraz z dołączonym arkuszem `style.qss`:

- Jeśli masz w katalogu plik `Comp.spec`:
  ```powershell
  pyinstaller Comp.spec
  ```
- Bezpośrednio z linii poleceń (plik `Comp.spec` znajduje się w `.gitignore`):
  - Windows (PowerShell):
    ```powershell
    pyinstaller --onefile --windowed --name Comp --add-data "style.qss;." main.py
    ```
  - Linux / macOS:
    ```bash
    pyinstaller --onefile --windowed --name Comp --add-data "style.qss:." main.py
    ```
