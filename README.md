# Husarz

Husarz prowadzi zadania programistyczne w Codexie od ustalenia wymagań po weryfikację zmian. Główny agent przedstawia plan do akceptacji, zleca implementację i testy, a następnie koordynuje dwa niezależne przeglądy zmian. Postęp zapisuje w lokalnej kopii repozytorium projektu.

## Instalacja i aktualizacja

Husarz działa w Codexie na **Windows i macOS**. Do instalacji na koncie użytkownika potrzebne są Git, Python 3.9 lub nowszy oraz Codex z obsługą skilli i subagentów. Repozytorium klonuje się do katalogu, który pozostanie na komputerze.

**Windows (PowerShell)**

```powershell
git clone https://github.com/narqosh/husarz.git
cd husarz
.\husarz.cmd install
```

**macOS (Terminal)**

```sh
git clone https://github.com/narqosh/husarz.git
cd husarz
./husarz install
```

Instalator umieszcza sześć skilli w `~/.agents/skills` i cztery profile w katalogu `agents` użytkownika Codexa (domyślnie `~/.codex/agents`). Po ustawieniu `CODEX_HOME` profile trafiają do jego podkatalogu `agents`. Instalacja w Windows działa bez WSL, trybu deweloperskiego i uprawnień administratora.

### Opcjonalne dodatki

Husarz działa również bez dodatków. Podczas instalacji sprawdza się lokalnie obecność RTK, Ponytail i Caveman. Jeśli któregoś brakuje, instalator wyświetla zalecenie i linki do repozytoriów brakujących dodatków. Każdy z nich można zainstalować samodzielnie. Przy komplecie dodatków lub przy uruchomieniu bez interaktywnego terminala instalacja kończy się automatycznie.

### Aktualizacja

Na obu systemach aktualizację można uruchomić z dowolnego katalogu:

```text
husarz update
```

Polecenie pobiera zmiany ze śledzonej gałęzi zachowanego klonu i odświeża skille oraz profile w lokalizacji zapisanej podczas instalacji. Zmiany lokalne w klonie należy najpierw uporządkować. Przy konflikcie instalator wskazuje plik lub katalog. Aby zachować własną wersję skilla albo profilu, przed ponowieniem polecenia można przenieść ją do osobnej lokalizacji. Po przeniesieniu klonu ponownie uruchamia się polecenie instalacyjne z jego nowej lokalizacji.

Jeżeli powłoka nie znajduje polecenia `husarz`, do zmiennej użytkownika `PATH` dodaje się katalog wskazany przez instalator. Na macOS z domyślną powłoką zsh służy do tego wpis `export PATH="$HOME/.local/bin:$PATH"` w `~/.zprofile`. W Windows w oknie **Edytuj zmienne środowiskowe dla konta** dodaje się katalog `%USERPROFILE%\.local\bin` jako nowy wpis zmiennej `Path`. Po zmianie otwiera się nowy terminal.

## Pierwsze zadanie

Po instalacji zadanie rozpoczyna się w nowym czacie Codexa otwartym w repozytorium projektu. W poniższym przykładzie celem jest eksport zamówień.

```text
$husarz-development Dodaj eksport zamówień do CSV. Eksport ma uwzględniać aktywne filtry i zachowywać kolejność kolumn z tabeli.
```

Po sprawdzeniu obecnego zachowania Husarz przedstawia w czacie pełny `Plan v1`. Plan zaczyna się od krótkiego podsumowania (TL;DR). Osobno wymienia wymagania użytkownika, ustalenia ze wskazaniem źródeł oraz założenia, które można skorygować. Określa też kroki, sposób ich weryfikacji, kryteria odbioru i ryzyka.

Wyraźna akceptacja bieżącej wersji, np. **„Akceptuję Plan v1”**, pozwala rozpocząć implementację. Jeśli uwagi do pierwszej wersji wymagają zmiany planu, do akceptacji trafia `Plan v2`. Ponownego zatwierdzenia wymaga także późniejsza zmiana uzgodnionego zachowania, zakresu, kryteriów odbioru, zaakceptowanego ryzyka lub obowiązków związanych z utrzymaniem projektu.

## Język pracy

Język pierwszego polecenia opisującego zadanie wyznacza język rozmowy, planu i raportu. Wybór zapisuje się w dzienniku i zachowuje po wznowieniu zadania. Język można zmienić na wyraźną prośbę.

Plan w pliku, czacie i raporcie ma tę samą treść. Techniczne wpisy w dzienniku oraz wiadomości między agentami powstają po angielsku.

## Subagenci

| Nazwa w rozmowie i raporcie | Zadania |
|---|---|
| **Kubica** | Bada obecne zachowanie, zależności i pokrycie testami. |
| **Pudzian** | Wdraża zaakceptowany plan, uruchamia testy i usuwa zgłoszone błędy. |
| **Kopernik** | Ocenia zmiany względem kryteriów odbioru i weryfikuje poprawki. |
| **Małysz** | Niezależnie ocenia te same zmiany i poprawki. Szuka zwłaszcza regresji, problemów z obsługą błędów i luk w testach. |

W każdym języku subagentów oznacza się tymi samymi nazwiskami.

## Przebieg zadania

| Etap | Przebieg |
|---|---|
| 1. Wymagania | Ustalenie celu, ograniczeń i kryteriów odbioru. Utworzenie lokalnego dziennika zadania. |
| 2. Analiza repozytorium | Sprawdzenie istniejącego zachowania, zależności i testów. |
| 3. Planowanie | Powiązanie wymagań z proponowanymi zmianami i sposobem ich weryfikacji. |
| 4. Analiza ryzyka | Określenie możliwych skutków błędów i wskazanie kwestii wymagających decyzji użytkownika. |
| 5. Akceptacja | Przedstawienie pełnego planu w czacie. Implementacja wymaga wyraźnej akceptacji tej wersji. |
| 6. Implementacja | Pudzian wprowadza zmiany w zatwierdzonym zakresie. |
| 7. Testowanie | Pudzian przygotowuje potrzebne testy, buduje projekt i uruchamia odpowiednie sprawdzenia. Wskazuje, co zweryfikowano i co pozostało do sprawdzenia. |
| 8. Niezależny przegląd | Kopernik i Małysz równolegle oceniają tę samą wersję zmian według tych samych kryteriów. Husarz porównuje obie opinie, łączy powtarzające się uwagi i rozstrzyga rozbieżności na podstawie kodu lub testów. W raporcie przypisuje każdą uwagę jej autorom i uzasadnia decyzję. |
| 9. Poprawki | Jeśli potrzebne są poprawki, Pudzian je wprowadza i ponawia testy. Obaj recenzenci równolegle weryfikują zmiany. |
| 10. Zakończenie | Końcowe formatowanie obejmuje zmieniony kod z wyłączeniem plików Markdown. Jeśli formatowanie zmieni kod, ponawia się budowanie projektu i odpowiednie sprawdzenia, a obaj recenzenci weryfikują końcowe zmiany. |

Przy zmianach w .NET obaj recenzenci sprawdzają, czy dostawca EF Core potrafi przetłumaczyć zapytanie LINQ odpowiadające nowemu lub zmienionemu zapytaniu SQL. W przypadku metryk opartych na statusach weryfikują również jawne, nazwane listy statusów w C# i agregację po stronie bazy danych.

## Modele i poziomy rozumowania

| Zadanie | Dobór modelu |
|---|---|
| Prowadzenie zadania, plan i analiza ryzyka | Domyślnie Astra 6.2 na poziomie `medium`. |
| Analiza repozytorium | Zwykle Sol 6.2 na poziomie `medium`. Do odszukania pojedynczej informacji wystarcza Luna 6 na poziomie `low`, a do analizy obejmującej kilka usług stosuje się model Astra 6.2 na poziomie `medium`. |
| Implementacja i testy | Sol 6.2 na poziomie `medium` przy lokalnej refaktoryzacji i innych rutynowych zmianach. Poziom `high` stosuje się przy jasno określonej zmianie wymagającej obsługi starszych danych lub kilku ścieżek błędu, a `low` przy zmianach mechanicznych. |
| Przegląd prowadzony przez Kopernika | Astra 6.2 na poziomie `medium` przy rutynowych zmianach lub `high` przy zmianach zachowania widocznego dla użytkownika, kontraktu API lub operacji zapisu. Przy zmianach mechanicznych stosuje się model Sol 6.2 na poziomie `low`. |
| Przegląd prowadzony przez Małysza | Sol 6.2 na poziomie `xhigh` w każdej rundzie, również przy weryfikacji poprawek. Niedostępność tego ustawienia blokuje przegląd Małysza. |

Poza przeglądami Małysza przy złożonej logice lub poważnych skutkach błędu zaleca się model Astra 6.2 na poziomie `high`. Najwyższy poziom, `xhigh`, rezerwuje się wówczas dla pytań, które są wyjątkowo trudne i dotyczą błędów o poważnych konsekwencjach. Przykładem jest ustalenie, czy równoległe ponowienia płatności po częściowym zapisie mogą dwukrotnie obciążyć klienta. Uzasadnienie wyboru zapisuje się w dzienniku.

## Zapis i wznowienie

Każde zadanie ma w projekcie własny katalog. Jego nazwa zawiera lokalną datę rozpoczęcia i krótki opis po angielsku. Poniżej pokazano podstawowe pliki zadania po utworzeniu planu i raportu.

```text
.husarz/tasks/30-11-2026-order-export/
├── progress.md
├── plan.md
├── report.html
└── report-version.js
```

- **`progress.md`** powstaje na etapie ustalania wymagań. Zawiera m.in. bieżący etap, stan repozytorium, wersję skilla, decyzje, wyniki i następny krok. [Wzór dziennika](skills/husarz-development/assets/progress.md)
- **`plan.md`** powstaje na etapie planowania. Zawiera aktualny `Plan vN`, status akceptacji oraz pełną treść planu przedstawianą użytkownikowi. [Wzór planu](skills/husarz-development/assets/plan.md)

Przed pierwszym zapisem Husarz sprawdza, czy Git ignoruje pliki zadania. W razie potrzeby dodaje regułę `/.husarz/tasks/` do lokalnego pliku wykluczeń wskazanego przez `git rev-parse --git-path info/exclude`. Jeśli Git już śledzi dokumenty zadania, Husarz zgłasza konflikt.

### Przekazanie do nowego czatu

Husarz sprawdza wykorzystanie okna kontekstu głównego agenta na początku zadania oraz po zakończonych operacjach, np. po edycji pliku lub wykonaniu testów. Jednorazowe uruchomienie generatora raportu w czacie z ustawioną zmienną `CODEX_THREAD_ID` również obejmuje ten pomiar. Procedurę przekazania uruchamia dopiero wynik **powyżej 60%** dostępnego okna kontekstu. Pierwsza kontrola uwzględnia ostatni dostępny pomiar. Kolejne wykrywają także przekroczenie progu między kontrolami, nawet jeśli w międzyczasie skompaktowano kontekst.

Jeśli po przekroczeniu progu pozostała praca, Husarz zbiera wyniki rozpoczętych operacji i zapisuje w `progress.md` punkt wznowienia z identyfikatorem czatu źródłowego. Automatyczne przekazanie wymaga obsługi tworzenia czatów w tej samej kopii roboczej. Jeśli klient wymaga wyraźnej zgody, można jej udzielić w opisie zadania, np. „Po przekroczeniu 60% kontekstu automatycznie wznawiaj to zadanie w nowym czacie”.

Nowy czat przejmuje zadanie od zapisanego kroku. Wcześniejsza akceptacja planu zachowuje ważność, a otwarte pytania nadal wymagają odpowiedzi. Jeśli utworzenie czatu jest niemożliwe, Husarz podaje instrukcję ręcznego wznowienia. Gdy brakuje pomiaru kontekstu, praca trwa w bieżącym czacie, a kolejny odczyt następuje po następnej operacji. [Procedura przekazania zadania](skills/husarz-development/references/context-handoff.md)

### Wznowienie przerwanego zadania

Przerwane zadanie można wznowić w nowym czacie tej samej kopii roboczej, podając nazwę istniejącego katalogu.

```text
$husarz-development Wznów zadanie 30-11-2026-order-export.
```

Husarz sprawdza, który czat odpowiada za zadanie, jeśli wcześniej rozpoczęto jego przekazanie. Porównuje zapis w dzienniku z bieżącą gałęzią, rewizją i stanem plików. Powtarza sprawdzenia, których wyników brakuje lub których dane wejściowe się zmieniły. Plan oczekujący na akceptację przedstawia ponownie. Przy tłumaczeniu starszego planu lub dostosowaniu go do obecnego wzoru zachowuje się jego numer i wcześniejszą akceptację.

## Lokalny raport zadania

Na początku zadania Husarz zapisuje raport i próbuje otworzyć go w domyślnej przeglądarce. W czacie pojawia się odnośnik do lokalnego pliku `report.html`, nawet jeśli nie uda się otworzyć przeglądarki. Przy wznowieniu zadania odnośnik podaje się ponownie.

Raport pokazuje tytuł, cel i stan każdego z dziesięciu etapów. Gdy powstanie plan, w nagłówku zwiniętej sekcji widać jego numer i status akceptacji. Po rozwinięciu można przeczytać cały plan, począwszy od TL;DR. Odświeżenie strony zachowuje stan rozwinięcia.

Decyzje i zmiany zakresu lub planu mają wspólną numerację chronologiczną. Przy każdej decyzji, zmianie i jawnie zaakceptowanym ryzyku widać etap, na którym je odnotowano. Sekcja przeglądu jest widoczna od początku. Zgłoszone uwagi są uporządkowane według priorytetu. Przy każdej widać jej stan i wynik, np. zweryfikowaną poprawkę lub powód pominięcia.

Przy każdym zapisie postępu Husarz uruchamia generator raportu. Widoczna karta przeglądarki sprawdza lokalny plik `report-version.js` co około 2,5 sekundy i odświeża stronę po wykryciu nowej wersji. Pliki `report.html` i `report-version.js` przechowuje się razem. Jeśli plan zawiera ilustrację PNG, jej plik również musi pozostać w tym katalogu. Raport działa bez serwera i bez połączenia z siecią. Przy wznowieniu starszego zadania brakujące tabele raportu uzupełnia się na podstawie zapisów w dzienniku. [Format raportu](skills/husarz-development/references/report.md)

Podczas ręcznej edycji dziennika lub planu można włączyć ciągłe generowanie raportu. Poniższe polecenie uruchamia się z głównego katalogu projektu po podstawieniu nazwy zadania.

```sh
python3 "$HOME/.agents/skills/husarz-development/scripts/report.py" --watch ".husarz/tasks/dd-mm-yyyy-task-name"
```

W PowerShellu zamiast `python3` używa się `py -3` lub polecenia `python` wskazującego Python 3.9+.

## Decyzje użytkownika

Jeśli plan zmienia architekturę, przed akceptacją pokazuje się, które komponenty się zmienią i jak będą współpracować. Służy do tego schemat tekstowy lub podpisana ilustracja. Wybraną formę zachowuje się w pliku planu, czacie i raporcie.

Wybór wpływający na zakres, zachowanie produktu, kryteria odbioru lub akceptowane ryzyko rozstrzyga się przed zatwierdzeniem planu. Dotyczy to również nowych obowiązków, takich jak utrzymywanie własnej wersji zależności lub publikowanie dodatkowego pakietu. Jeśli taka potrzeba pojawi się podczas implementacji lub przeglądu, prace wymagające decyzji wstrzymuje się do czasu odpowiedzi.

Na każdym etapie pytania pojawiają się w formularzu klienta, a gdy formularz jest niedostępny, w czacie. Przy pytaniach z opcjami można wybrać wariant lub wpisać własną odpowiedź. Przy zatwierdzaniu planu najpierw przedstawia się w czacie pełną treść danej wersji. Następnie można ją zaakceptować albo zgłosić zmiany. Pytanie pozostaje otwarte do czasu odpowiedzi.

Sposób włączenia trybu planowania zależy od klienta Codexa. Jeśli klient udostępnia wybór trybu użytkownikowi, tryb planowania można włączyć przed analizą wymagań. W trybie ograniczającym zapis aktualizacja plików i raportu następuje po przywróceniu możliwości edycji.

## Skille i narzędzia

Repozytorium dostarcza skill `husarz-development`, pięć skilli pomocniczych, profile subagentów i skrypty raportowania. RTK, Ponytail i Caveman instaluje się opcjonalnie.

| Zastosowanie | Skill lub narzędzie |
|---|---|
| Dobór scenariuszy testowych dla .NET | `$test-case-designer` |
| Implementacja kodu produkcyjnego w C#/.NET | `$dotnet-implementation` |
| Pisanie i weryfikacja testów jednostkowych w C# | `$unit-test-writer`, następnie `$verify-simplify-unit-tests` |
| Końcowe formatowanie zmian w kodzie | `$clean-code-separations` |
| Ograniczanie zakresu zmian w kodzie | `$ponytail` w trybie `full` |
| Styl komunikacji | `$caveman` zgodnie z preferencjami użytkownika |
| Skracanie wyników poleceń | RTK zgodnie z lokalnym plikiem `RTK.md` |

## Wersjonowanie

Każdy skill dostarczany w repozytorium ma własną wersję w polu `metadata.version` i plik `CHANGELOG.md` w swoim katalogu. Do pierwszego wydania obowiązuje wersja `0.1.0`. Zmiany zapisuje się w sekcji `Unreleased`. W kolejnych wydaniach zwiększa się numer PATCH przy poprawkach zgodnych wstecznie, MINOR przy zgodnych rozszerzeniach, a MAJOR przy zmianach zrywających zgodność zachowania lub formatu wznowienia. Plany numeruje się osobno dla każdego zadania, niezależnie od wersji skilla. [Definicja skilla](skills/husarz-development/SKILL.md) · [Historia zmian](skills/husarz-development/CHANGELOG.md)
