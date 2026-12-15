# Bezpieczeństwo aplikacji

## Zakres

Kasyno działa lokalnie i używa Pythona oraz SQLite. Domyślnie serwer nasłuchuje tylko na `127.0.0.1`. Testy tego etapu wykonano na oddzielnej bazie `data/etap5-test.db`, bez danych osobowych. Pliki `.db` nie są dodawane do repozytorium.

## Zabezpieczenia i weryfikacja

| Zagrożenie | Zabezpieczenie | Sposób weryfikacji | Status |
| --- | --- | --- | --- |
| Niepoprawne dane | Formularze sprawdzają typ i format, a serwer ponownie sprawdza login, hasło, stawkę i JSON. Żądanie ma limit 4096 bajtów. | Błędny JSON, login zawierający HTML i stawka `0` zostały odrzucone kodem 400. | Wdrożono |
| SQL Injection | Wartości przekazywane do zapytań SQL są parametrami. | Próba logowania z tekstem `' OR 1=1 --` została odrzucona kodem 400; zapytania używają parametrów. | Wdrożono |
| Nieuprawniony dostęp | Dane konta i gry wymagają aktywnej sesji. Losowy identyfikator sesji jest w bazie przechowywany jako hash. Ciasteczko ma ustawienia `HttpOnly` i `SameSite=Strict`. | Żądanie `GET /api/me` bez sesji otrzymało 401. | Wdrożono |
| Dostęp do cudzej historii | Serwer pobiera historię na podstawie identyfikatora konta z sesji. | Konto A rozegrało rundę; historia konta B pozostała pusta. | Wdrożono |
| Hasła | Hasła są haszowane przez PBKDF2-HMAC-SHA256 z osobną, losową solą. | Dla konta testowego porównano wartość w bazie z obliczonym hashem; hasło nie było zapisane jako tekst. | Wdrożono |
| CSRF | Zmiany wymagają tokenu `X-CSRF-Token` przypisanego do sesji. | Próba gry bez tokenu otrzymała 403, a saldo nie uległo zmianie. | Wdrożono |
| XSS | Login jest ograniczony do liter, cyfr i `_`; interfejs wyświetla dane przez `textContent`. Serwer wysyła też CSP. | Login zawierający znacznik `<script>` został odrzucony kodem 400. | Wdrożono |
| Zgadywanie haseł | Po pięciu nieudanych próbach dla pary adres IP i login serwer blokuje logowanie na 15 minut. Klucz limitu jest przechowywany jako hash. | Cztery błędne logowania zwróciły 401, piąte i poprawne hasło podczas blokady zwróciły 429. | Wdrożono |
| Szczegóły błędów | Niepoprawne żądania dostają krótki komunikat. Nieoczekiwany wyjątek zwraca ogólne 500, bez treści błędu SQL. Log nie zapisuje haseł ani treści formularzy. | Błędny JSON zwrócił 400, nieznana ścieżka 404, a błąd bazy na osobnej bazie testowej 500 z komunikatem ogólnym. | Wdrożono |
| Nagłówki przeglądarki | Serwer wysyła CSP, `X-Content-Type-Options`, `X-Frame-Options` i `Referrer-Policy`. | Nagłówki sprawdzono w odpowiedzi strony głównej. | Wdrożono |
| Sekrety i dane bazy | Aplikacja nie używa kluczy API ani zewnętrznych usług. Bazy i pliki `.env` są wykluczone przez `.gitignore`. | Lista śledzonych plików Git nie zawiera bazy ani pliku `.env`. | Wdrożono |
| Biblioteki | Aplikacja korzysta wyłącznie ze standardowej biblioteki Pythona; nie ma zewnętrznych zależności do aktualizacji. | Sprawdzono importy i pliki zależności projektu. | Wdrożono |
| Konto bazy danych | SQLite jest plikiem lokalnym i nie ma osobnych kont ani haseł bazy danych. Dostęp do pliku kontrolują uprawnienia systemu, na którym uruchomiono aplikację. | Aplikacja działa lokalnie, a plik bazy nie jest publikowany w Git. | Nie dotyczy osobnego konta SQL |
| Przesyłanie plików | Aplikacja nie ma funkcji wysyłania plików. | Endpoint `/api/upload` nie istnieje i zwraca 404. | Nie dotyczy |

## Uruchomienie do wzajemnego testowania

Żeby nie używać lokalnej bazy z innymi kontami, uruchom PowerShell w folderze projektu i ustaw osobny plik bazy:

```powershell
$env:KASINO_DB_PATH = "data\etap5-test.db"
$env:KASINO_HOST = "127.0.0.1"
$env:PORT = "8765"
python server.py
```

Otwórz `http://127.0.0.1:8765` i załóż konto przez rejestrację. Nie ma stałego konta testowego ani prawdziwych danych w repozytorium. Zmianę `KASINO_HOST` na adres dostępny z innych komputerów wykonuj tylko w odizolowanej sieci wskazanej przez nauczyciela. Nie używaj tej wersji jako usługi produkcyjnej.
