# Tokenowe Kasyno

**Autor:** Bartłomiej Andrzejewski, Michał Gajewski  
**Przedmiot:** Technologie webowe – projekt semestralny

## Pomysł na projekt

Chcę przygotować prostą aplikację kasyna, w której można zagrać w gry losowe za wirtualne tokeny. Tokeny nie są pieniędzmi: nie można ich kupić, sprzedać ani wymienić na prawdziwą nagrodę. Projekt ma charakter edukacyjny i służy do ćwiczenia tworzenia bezpiecznej aplikacji webowej.

## Cel aplikacji

Aplikacja jest dla osób, które chcą sprawdzić proste gry losowe w bezpiecznym, demonstracyjnym środowisku. Rozwiązuje problem braku jednego miejsca, w którym można zobaczyć saldo tokenów, wybrać grę i sprawdzić historię rozgrywek. Przykład użycia: użytkownik loguje się, wybiera ruletkę, stawia określoną liczbę tokenów, a po zakończeniu rundy widzi wynik i zaktualizowane saldo.

## Planowane funkcje

1. Użytkownik zakłada konto i loguje się.
2. Użytkownik widzi swoje saldo tokenów i historię rozgrywek.
3. Użytkownik wybiera grę, wpisuje stawkę w tokenach i rozpoczyna rundę.
4. Aplikacja losuje wynik po stronie serwera i aktualizuje saldo.
5. Użytkownik może sprawdzić zasady każdej gry.
6. Administrator może zarządzać kontami testowymi lub przyznawać tokeny demonstracyjne.

Saldo początkowe będzie testowe. Użytkownik nie będzie mógł samodzielnie przesłać wyniku gry ani ustawić sobie dowolnego salda.

## Technologie i dane

- **Interfejs:** React i CSS.
- **Serwer:** Node.js z Express.
- **Baza danych:** SQLite na potrzeby projektu szkolnego.
- **Dane:** konta, bezpiecznie zapisane hashe haseł, saldo tokenów oraz historia gier.
- **Obsługa danych:** serwer będzie sprawdzał uprawnienia, poprawność danych i wynik rundy, a potem zapisywał zmiany w bazie.

Technologie są propozycją na etap planowania. Mogą zostać dopasowane po konsultacji z nauczycielem.

## Zagrożenia i zabezpieczenia

| Zagrożenie | Planowane zabezpieczenie |
| --- | --- |
| Użytkownik próbuje zmienić saldo albo wynik, wysyłając własne dane do serwera. | Wynik losuje serwer. Serwer sam oblicza zmianę salda i nie przyjmuje salda ani wyniku od przeglądarki. |
| Użytkownik próbuje odczytać historię innego konta przez zmianę identyfikatora. | Serwer sprawdza, czy żądane dane należą do zalogowanego użytkownika. |
| Ktoś wpisuje stawkę ujemną, zerową, tekst zamiast liczby albo większą niż saldo. | Walidacja po stronie serwera: dozwolona liczba całkowita i limit do dostępnego salda. |
| Użytkownik wpisuje kod HTML lub skrypt w polu tekstowym. | Dane są wyświetlane jako zwykły tekst, a serwer sprawdza ich długość i format. |
| Zwykły użytkownik próbuje wywołać funkcję administratora. | Serwer sprawdza rolę konta przy każdej operacji administracyjnej. Ukrycie przycisku w interfejsie nie będzie jedyną ochroną. |
| Hasła lub klucze trafiają przypadkiem do repozytorium. | Hasła będą przechowywane jako hashe, a sekrety i lokalne pliki konfiguracyjne zostaną wykluczone z Git. |

## Planowane testy zabezpieczeń

Testy wykonam na własnych kontach i danych testowych, gdy aplikacja będzie gotowa. Na razie są to plany, a nie wyniki wykonanych testów.

| Zabezpieczenie | Test | Wynik |
| --- | --- | --- |
| Kontrola dostępu do danych | Z konta A spróbuję odczytać lub zmienić historię konta B przez zmianę identyfikatora żądania. | Do uzupełnienia po teście. |
| Walidacja po stronie serwera | Wyślę stawkę ujemną, tekst zamiast liczby oraz stawkę większą od salda, pomijając formularz. | Do uzupełnienia po teście. |
| Bezpieczne wyświetlanie treści | W polu tekstowym wpiszę `<b>Próba</b>` i sprawdzę, czy znaczniki pokażą się dosłownie. | Do uzupełnienia po teście. |
| Ochrona administratora | Zwykłym kontem spróbuję wysłać żądanie przyznania tokenów. | Do uzupełnienia po teście. |
| Wynik i saldo liczone przez serwer | Spróbuję wysłać z przeglądarki własny wynik albo saldo. | Do uzupełnienia po teście. |

## Plan pracy

1. Przygotowanie repozytorium, opisu projektu i makiet ekranów.
2. Utworzenie struktury aplikacji oraz połączenie interfejsu z serwerem.
3. Rejestracja, logowanie i zapis kont testowych.
4. Pierwszy działający scenariusz gry od rozpoczęcia rundy do zapisania wyniku i salda.
5. Dodanie pozostałych gier, historii oraz panelu administratora.
6. Dodanie zabezpieczeń i testów z tabeli.
7. Sprawdzenie instrukcji uruchomienia, uzupełnienie wyników testów i przygotowanie prezentacji.

Projekt wykonuję samodzielnie. Jeśli dołączy druga osoba, dopiszemy tutaj jej imię oraz podział zadań.

## Uruchomienie

Aplikacja nie została jeszcze zaimplementowana, więc instrukcja uruchomienia zostanie dodana po przygotowaniu kodu. Nie należy dodawać prawdziwych haseł, kluczy ani danych prywatnych do repozytorium.

## Status projektu

Na tym etapie repozytorium zawiera opis pomysłu i plan. Kod aplikacji oraz wyniki testów zabezpieczeń zostaną dodane w kolejnych etapach.
