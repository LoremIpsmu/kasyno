# Zabezpieczenia i sprawdzenia

## Zastosowane zabezpieczenia

- Hasła są przetwarzane przez PBKDF2-HMAC-SHA256 z 310 000 iteracji oraz losową, osobną solą. Baza nie przechowuje hasła w zwykłym tekście.
- Identyfikator sesji jest losowy. Przeglądarka dostaje go w ciasteczku `HttpOnly` i `SameSite=Strict`, a baza przechowuje jego hash. Sesja wygasa po 24 godzinach.
- Żądania zmieniające stan wymagają tokenu CSRF przypisanego do sesji.
- Serwer sprawdza login, długość hasła i stawkę. Akceptuje tylko liczbę całkowitą od 1 do 25, która nie przekracza salda.
- Wynik losuje serwer. Saldo oblicza i aktualizuje serwer w transakcji; dane przesłane z przeglądarki nie ustawiają wyniku ani salda.
- Historia jest pobierana na podstawie zalogowanej sesji, bez przyjmowania identyfikatora innego konta.
- Zapytania SQL korzystają z parametrów, a tekst interfejsu jest wyświetlany jako zwykły tekst.
- Serwer nasłuchuje na `127.0.0.1`; aplikacja jest przygotowana do lokalnego uruchomienia.

## Wyniki sprawdzeń

Sprawdzenia wykonano lokalnie na kontach testowych. Po ich zakończeniu konta testowe usunięto z bazy.

| Co sprawdzono | Wynik |
| --- | --- |
| Dostęp do `/api/me` bez logowania | Serwer zwrócił 401. |
| Rejestracja i początkowe saldo | Konto zostało utworzone, a saldo wyniosło 100 tokenów. |
| Hash hasła w bazie | W bazie zapisano hash, nie hasło jawne. |
| Żądanie gry bez tokenu CSRF | Serwer zwrócił 403, saldo się nie zmieniło. |
| Stawki `-1`, `0`, `26` i tekst | Serwer odrzucił wszystkie niepoprawne wartości. |
| Własny wynik i saldo w żądaniu gry | Serwer je zignorował i sam wylosował wynik oraz wyliczył saldo. |
| Historia dwóch kont testowych | Konto B nie otrzymało historii konta A. |
| Poprawne i błędne hasło | Poprawne logowanie zadziałało, błędne hasło zostało odrzucone. |
| Wylogowanie | Sesja została unieważniona. |
| Login zawierający HTML | Serwer odrzucił go podczas walidacji. |

Kontrole są opisane również w tabeli „Testy zabezpieczeń” w głównym pliku README.

