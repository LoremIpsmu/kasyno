# Opis projektu

## Cel

Kasyno tokenowe pozwala zagrać w prostą grę losową za wirtualne tokeny. Tokenów nie można kupić, sprzedać ani wymienić na prawdziwe pieniądze lub nagrody.

## Użytkownik i przykład użycia

Użytkownik zakłada konto, otrzymuje 100 tokenów i może rzucić kostką. Wybiera stawkę od 1 do 25 tokenów. Serwer losuje liczbę od 1 do 6. Przy wyniku 6 użytkownik dostaje łącznie pięć razy postawioną stawkę, a w innym przypadku traci postawione tokeny. Saldo i poprzednie rundy można zobaczyć po zalogowaniu.

## Główne funkcje

1. Rejestracja, logowanie i wylogowanie.
2. Wyświetlanie salda tokenów.
3. Rozgrywanie rundy w rzucie kostką.
4. Wyświetlanie historii rund przypisanej do zalogowanego konta.
5. Walidacja formularzy i komunikaty o błędach.

## Technologie

- Python 3 obsługuje żądania i logikę aplikacji.
- SQLite przechowuje konta, sesje i historię rund.
- HTML, CSS i JavaScript tworzą interfejs.

Serwer korzysta ze standardowych modułów Pythona. Nie trzeba instalować dodatkowych bibliotek.

## Baza danych

- `users` – login, sól, hash hasła i saldo tokenów.
- `sessions` – hash identyfikatora sesji, identyfikator konta, token CSRF i termin wygaśnięcia.
- `games` – konto, stawka, wylosowany wynik, zmiana salda i saldo po rundzie.

Baza tworzy się lokalnie w `data/kasyno.db`. Pliki bazy są wykluczone z Git.
