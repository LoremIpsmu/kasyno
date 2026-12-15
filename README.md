# Tokenowe Kasyno

**Autorzy:** Bartłomiej Andrzejewski, Michał Gajewski  
**Przedmiot:** Technologie webowe – projekt semestralny

## O projekcie

To prosta aplikacja, w której można zagrać w rzut kostką za wirtualne tokeny. Tokeny nie są pieniędzmi: nie można ich kupić, sprzedać ani wymienić na prawdziwą nagrodę. Każde nowe konto dostaje 100 tokenów testowych.

Użytkownik może założyć konto, zalogować się, sprawdzić saldo, zagrać, odebrać bonus dzienny i zobaczyć historię rund oraz bonusów. Przy stawce od 1 do 25 tokenów wygrana jest wtedy, gdy kostka pokaże 6. W takim przypadku konto otrzymuje 5 razy stawkę, razem ze zwrotem postawionych tokenów. Bonus dzienny wynosi 20 tokenów i można go odebrać raz na 24 godziny.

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

4. Otwórz w przeglądarce adres `http://127.0.0.1:8765`.
5. Zatrzymaj serwer skrótem `Ctrl+C`.

Przy pierwszym uruchomieniu aplikacja utworzy folder `data` i bazę `kasyno.db`. Baza jest lokalna i nie trafia do Git.

## Środowisko testowe

Aby uruchomić pustą bazę do testów i nie używać własnych danych, ustaw w PowerShell:

```powershell
$env:KASINO_DB_PATH = "data\etap5-test.db"
$env:KASINO_HOST = "127.0.0.1"
$env:PORT = "8765"
python server.py
```

Załóż testowe konto przez formularz rejestracji. Baza testowa jest wykluczona z Git tak samo jak pozostałe pliki `.db`. Domyślny adres serwera to `127.0.0.1`. Zmianę `KASINO_HOST` na adres dostępny z innych komputerów stosuj tylko w odizolowanej sieci wskazanej przez nauczyciela.

## Zabezpieczenia

- Hasła są zapisywane jako hashe PBKDF2-HMAC-SHA256 z osobną, losową solą. Hasło nie jest przechowywane w bazie jako zwykły tekst.
- Serwer sprawdza login, długość hasła i stawkę. Sama walidacja w formularzu nie wystarcza do obejścia tych kontroli.
- Podstrona gry i historia wymagają zalogowanej sesji. Losowy identyfikator sesji jest przechowywany w ciasteczku `HttpOnly` i w bazie zapisywany jako hash.
- Zmiany wymagają tokenu CSRF przypisanego do sesji. Ciasteczko sesji ma ustawienia `SameSite=Strict` i `HttpOnly`.
- Wynik losuje serwer, a saldo wylicza i zapisuje serwer w transakcji. Przeglądarka nie wysyła wyniku ani nowego salda.
- Bonus jest przyznawany przez serwer zalogowanemu użytkownikowi. Serwer sprawdza przerwę 24 godzin i zapisuje saldo oraz historię bonusu w jednej transakcji.
- Po pięciu nieudanych próbach z tego samego adresu i loginu logowanie jest blokowane na 15 minut.
- Historia jest pobierana tylko dla zalogowanego konta. Zapytania do bazy korzystają z parametrów, a tekst z interfejsu jest dodawany jako zwykły tekst.
- Serwer działa domyślnie tylko na `127.0.0.1`. To wersja do uruchomienia lokalnie, a nie gotowa usługa internetowa.
- Hasła, baza danych i lokalne pliki konfiguracyjne są wykluczone z repozytorium.

Szczegółowa lista zabezpieczeń i wyników ich sprawdzenia znajduje się w [SECURITY.md](SECURITY.md).

## Testy zabezpieczeń

Sprawdziłem poniższe przypadki na lokalnych kontach testowych. Po sprawdzeniu konta testowe zostały usunięte z lokalnej bazy.

| Zabezpieczenie | Jak sprawdzić | Wynik |
| --- | --- | --- |
| Blokada dostępu | Bez logowania otworzyć `/api/me` i spróbować wykonać grę. Serwer powinien odmówić dostępu. | Zaliczone: niezalogowane konto otrzymało 401. |
| Walidacja serwera | Wysłać stawkę `-1`, `0`, `26` oraz tekst zamiast liczby, pomijając formularz. | Zaliczone: wszystkie niepoprawne stawki zostały odrzucone. |
| Ochrona sesji CSRF | Wykonać żądanie gry bez nagłówka `X-CSRF-Token` i sprawdzić saldo. | Zaliczone: serwer zwrócił 403, saldo pozostało bez zmian. |
| Prywatność historii | Zagrać na koncie A, a potem sprawdzić historię konta B. | Zaliczone: konto B nie otrzymało historii konta A. |
| Wynik liczony po stronie serwera | Wysłać własne pole wyniku i saldo razem ze stawką. | Zaliczone: serwer zignorował te pola, wylosował wynik i sam obliczył saldo. |
| Bezpieczne wyświetlanie | Spróbować założyć konto z loginem zawierającym HTML. | Zaliczone: serwer odrzucił taki login. Interfejs dodaje tekst przez `textContent`. |
| Hasła | Założyć konto testowe i sprawdzić wartość zapisaną w bazie. | Zaliczone: w bazie był hash, nie hasło w zwykłym tekście. |
| Logowanie i wylogowanie | Zalogować się poprawnym hasłem, sprawdzić błędne hasło, a potem wylogować konto. | Zaliczone: poprawne logowanie działa, błędne hasło jest odrzucane, wylogowanie unieważnia sesję. |

## Plan pracy

1. Przygotować repozytorium i opisać pomysł.
2. Dodać rejestrację, logowanie i sesje.
3. Dodać grę, saldo tokenów i historię rund.
4. Sprawdzić walidację, dostęp do danych i pozostałe zabezpieczenia.
5. Uzupełnić wyniki testów i przygotować prezentację.

## Status

Podstawowa aplikacja działa lokalnie. Wykonałem kontrole z tabeli na kontach testowych.
