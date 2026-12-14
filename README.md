# Tokenowe Kasyno

**Autorzy:** Bartłomiej Andrzejewski, Michał Gajewski  
**Przedmiot:** Technologie webowe – projekt semestralny

## O projekcie

To prosta aplikacja szkolna, w której można zagrać w rzut kostką za wirtualne tokeny. Tokeny nie są pieniędzmi: nie można ich kupić, sprzedać ani wymienić na prawdziwą nagrodę. Każde nowe konto dostaje 100 tokenów testowych.

Użytkownik może założyć konto, zalogować się, sprawdzić saldo, zagrać i zobaczyć swoje ostatnie rundy. Przy stawce od 1 do 25 tokenów wygrana jest wtedy, gdy kostka pokaże 6. W takim przypadku konto otrzymuje 5 razy stawkę, razem ze zwrotem postawionych tokenów.

## Technologie

- Python 3 – serwer i obsługa żądań.
- SQLite – lokalna baza kont, sesji i historii gry.
- HTML, CSS i JavaScript – prosty interfejs.

Aplikacja używa standardowych modułów Pythona, więc nie trzeba instalować dodatkowych pakietów.

## Uruchomienie

1. Zainstaluj Python 3.10 lub nowszy.
2. Sklonuj repozytorium i przejdź w terminalu do jego folderu.
3. Uruchom:

   ```powershell
   python server.py
   ```

4. Otwórz w przeglądarce adres `http://127.0.0.1:8000`.
5. Zatrzymaj serwer skrótem `Ctrl+C`.

Przy pierwszym uruchomieniu aplikacja utworzy folder `data` i bazę `kasyno.db`. Baza jest lokalna i nie trafia do Git.

## Zabezpieczenia

- Hasła są zapisywane jako hashe PBKDF2-HMAC-SHA256 z osobną, losową solą. Hasło nie jest przechowywane w bazie jako zwykły tekst.
- Serwer sprawdza login, długość hasła i stawkę. Sama walidacja w formularzu nie wystarcza do obejścia tych kontroli.
- Podstrona gry i historia wymagają zalogowanej sesji. Losowy identyfikator sesji jest przechowywany w ciasteczku `HttpOnly` i w bazie zapisywany jako hash.
- Zmiany wymagają tokenu CSRF przypisanego do sesji. Ciasteczko sesji ma ustawienia `SameSite=Strict` i `HttpOnly`.
- Wynik losuje serwer, a saldo wylicza i zapisuje serwer w transakcji. Przeglądarka nie wysyła wyniku ani nowego salda.
- Historia jest pobierana tylko dla zalogowanego konta. Zapytania do bazy korzystają z parametrów, a tekst z interfejsu jest dodawany jako zwykły tekst.
- Serwer działa domyślnie tylko na `127.0.0.1`. To wersja do uruchomienia lokalnie, a nie gotowa usługa internetowa.
- Hasła, baza danych i lokalne pliki konfiguracyjne są wykluczone z repozytorium.

## Testy zabezpieczeń

Testy poniżej są ręcznym planem do wykonania na lokalnej aplikacji i kontach testowych. Wynik należy wpisać po wykonaniu testu.

| Zabezpieczenie | Jak sprawdzić | Wynik |
| --- | --- | --- |
| Blokada dostępu | Bez logowania otworzyć `/api/me` i spróbować wykonać grę. Serwer powinien odmówić dostępu. | Do uzupełnienia |
| Walidacja serwera | Zalogować się i wysłać stawkę `-1`, `0`, `26` oraz tekst zamiast liczby, pomijając formularz. Serwer powinien odrzucić niepoprawne wartości. | Do uzupełnienia |
| Ochrona sesji CSRF | Wykonać żądanie gry bez nagłówka `X-CSRF-Token`. Serwer powinien zwrócić odmowę i nie zmienić salda. | Do uzupełnienia |
| Prywatność historii | Zalogować się na konto A i sprawdzić, czy można odczytać historię konta B przez zmianę danych żądania. Aplikacja nie przyjmuje identyfikatora konta w tym żądaniu. | Do uzupełnienia |
| Wynik liczony po stronie serwera | Spróbować wysłać własne pole wyniku albo salda. Serwer powinien losować wynik samodzielnie i nie przyjąć nowego salda z przeglądarki. | Do uzupełnienia |
| Bezpieczne wyświetlanie | Zarejestrować login zawierający znaki HTML (powinien zostać odrzucony) i sprawdzić, że tekst interfejsu jest dodawany jako zwykły tekst. | Do uzupełnienia |

## Plan pracy

1. Przygotować repozytorium i opisać pomysł.
2. Dodać rejestrację, logowanie i sesje.
3. Dodać grę, saldo tokenów i historię rund.
4. Sprawdzić walidację, dostęp do danych i pozostałe zabezpieczenia.
5. Uzupełnić wyniki testów i przygotować prezentację.

Projekt wykonujemy w parze. Bartłomiej odpowiada za [uzupełnij], a Michał za [uzupełnij].

## Status

Podstawowa aplikacja działa lokalnie. Wyniki testów zabezpieczeń w tabeli trzeba uzupełnić po ich wykonaniu.
