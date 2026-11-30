# Husarz

Husarz prowadzi zadania programistyczne w Codexie. Praca zaczyna się od wymagań, a implementacja od zatwierdzenia planu. Główny agent dobiera subagentów, koordynuje implementację, testy i niezależne review, a postęp zapisuje w repozytorium projektu. Skill `$husarz-development` jest dostępny we wszystkich lokalnych projektach po jednej instalacji.

## Pierwsze zadanie

Zadanie rozpoczyna się w czacie Codexa otwartym dla repozytorium, w którym mają powstać zmiany. Przykładowe polecenie dotyczy eksportu zamówień.

```text
$husarz-development Dodaj eksport zamówień do CSV. Eksport ma uwzględniać aktywne filtry i zachowywać kolejność kolumn z tabeli.
```

Husarz sprawdza obecne zachowanie i przedstawia plan z numerem rewizji oraz kryteriami odbioru. Uwagi prowadzą do korekty planu. Wyraźna akceptacja, np. **„Akceptuję rewizję 1 planu”**, uruchamia implementację. Zmiana uzgodnionego zachowania, zakresu, kryteriów odbioru lub zaakceptowanego ryzyka wymaga zatwierdzenia nowej rewizji.

## Język pracy

Język pierwszego polecenia opisującego zadanie wyznacza język całej rozmowy. Przy poleceniu po polsku Husarz przedstawia plan, zadaje pytania i raportuje wyniki po polsku. Przy poleceniu po angielsku robi to po angielsku. Wybór zapisuje w dzienniku i zachowuje po wznowieniu. Można go zmienić na wyraźną prośbę.

Husarz prowadzi dokumentację zadania i wymianę informacji między agentami po angielsku. Plan w pliku i plan przedstawiony do akceptacji w czacie mają ten sam numer rewizji.

## Instalacja dla wszystkich projektów

Potrzeba lokalnego repozytorium Git, Codexa z obsługą skilli i subagentów oraz narzędzi do zbudowania i przetestowania projektu docelowego. Instalację wykonuje się raz, **z głównego katalogu repozytorium Husarza**. Dowiązanie prowadzi do źródła skilla, dzięki czemu jego aktualizacje są dostępne we wszystkich projektach.

```sh
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/skills/husarz-development" "$HOME/.agents/skills/"
readlink "$HOME/.agents/skills/husarz-development"
```

Jeśli dowiązanie już istnieje, wystarczy ostatnie polecenie. Powinno wskazać katalog `skills/husarz-development` w tym repozytorium. Po instalacji skill `$husarz-development` jest dostępny w nowym czacie projektu docelowego.

Profile trzech subagentów instaluje się z tego samego katalogu. Dowiązania zapewniają dostęp do nich w kolejnych projektach.

```sh
mkdir -p "$HOME/.codex/agents"
for profile in "$PWD"/agents/husarz_*.toml; do
  ln -s "$profile" "$HOME/.codex/agents/"
done
```

Przy aktualizacji starszej instalacji zastępuje się dowiązanie `~/.codex/agents/husarz_robert_kubica.toml` dowiązaniem `~/.codex/agents/husarz_kubica.toml` do pliku `agents/husarz_kubica.toml` w tym repozytorium.

## Subagenci

| Nazwa widoczna w rozmowie i raporcie | Zadania |
|---|---|
| **Kukuczka** | Bada obecne zachowanie, zależności i pokrycie testami. |
| **Kubica** | Wdraża zaakceptowany plan, uruchamia testy i poprawia zgłoszone problemy. |
| **Kopernik** | Niezależnie ocenia zmiany i sprawdza poprawki względem kryteriów akceptacji. |

Husarz prowadzi rozmowę i dobiera model do zadania. W każdym języku do oznaczania subagentów używa się samych nazwisk.

## Przebieg zadania

| Etap | Co robi Husarz |
|---|---|
| 1. Wymagania | Ustala cel i kryteria odbioru. Tworzy lokalny dziennik zadania. |
| 2. Analiza repozytorium | Śledzi istniejące zachowanie, zależności i testy. |
| 3. Planowanie | Wiąże każdy element zakresu ze zmianą w kodzie i sposobem sprawdzenia. |
| 4. Ryzyka | Analizuje możliwe awarie i wskazuje kwestie wymagające decyzji produktowej. |
| 5. Akceptacja | Przedstawia plan z numerem rewizji i czeka na jego akceptację. |
| 6. Implementacja | Zleca wykonawcy zmiany w zatwierdzonym zakresie. |
| 7. Testowanie | Wykonawca buduje projekt, przygotowuje potrzebne testy i zapisuje wyniki uruchomionych sprawdzeń. |
| 8. Review | Osobny agent porównuje zmiany i wyniki testów z kryteriami akceptacji. |
| 9. Poprawki | Wykonawca usuwa przyczyny zgłoszonych problemów, ponawia testy i przekazuje zmiany do ponownego review. |
| 10. Zakończenie | Husarz porządkuje zmieniony kod. Jeśli wprowadzi poprawki formatowania, weryfikuje końcowe zmiany przed podsumowaniem wyników. |

## Modele i poziom rozumowania

| Zadanie | Domyślny wybór |
|---|---|
| Prowadzenie zadania, plan i ryzyka | Astra 6.2 `medium` |
| Analiza repozytorium | Sol 6.2 `medium`. Luna 6 `low` wystarcza do wąskiego wyszukiwania. |
| Implementacja i testy | Sol 6.2 `medium` przy lokalnej refaktoryzacji i innych rutynowych zmianach. Sol 6.2 `high` przy jasno określonej zmianie wymagającej obsługi starszych danych lub kilku ścieżek błędu. Przy zmianach mechanicznych Sol 6.2 `low`. |
| Niezależne review | Astra 6.2 `medium` przy lokalnej refaktoryzacji i innych rutynowych zmianach. Astra 6.2 `high` przy zmianach zachowania widocznego dla użytkownika, kontraktu API lub operacji zapisu. Przy zmianach mechanicznych Sol 6.2 `low`. |

Przy trudnej logice lub poważnych skutkach błędu pierwszeństwo ma Astra 6.2 `high`. **Pułap dla wszystkich agentów to `xhigh`.** Husarz wybiera go dla konkretnego pytania, które łączy wyjątkową trudność analizy z poważnymi skutkami błędu. Przykładem jest ustalenie, czy równoległe ponowienia po częściowym zapisie mogą dwukrotnie obciążyć klienta. Powód wyboru trafia do dziennika. Dozwolone poziomy to `low`, `medium`, `high` i `xhigh`.

## Zapis i wznowienie

Dokumentacja powstaje w projekcie, w którym trwa zadanie. Każde zadanie ma osobny katalog z datą rozpoczęcia i krótką nazwą.

```text
.husarz/tasks/30-11-2026-order-export/
├── progress.md
├── plan.md
├── report.html
└── report-version.js
```

- **`progress.md`** powstaje na początku. Zawiera etap, stan Git, wersję skilla, decyzje, wyniki, pracę w toku i najbliższą czynność. [Wzór dziennika](skills/husarz-development/assets/progress.md)
- **`plan.md`** powstaje przy planowaniu. Zawiera kryteria odbioru, sposób weryfikacji, ryzyka i rewizję zaakceptowaną przez użytkownika. [Wzór planu](skills/husarz-development/assets/plan.md)

Husarz sprawdza wykluczenie `.husarz/tasks/` z Git przed pierwszym zapisem. W razie potrzeby dodaje regułę do lokalnego `.git/info/exclude`. Jeśli Git już śledzi dokumenty zadania, Husarz zgłasza konflikt. Plany i dzienniki pozostają w lokalnej kopii projektu.

**Po przekroczeniu 60% okna kontekstu prowadzącego wznowienie następuje automatycznie.** Pomiar wykonuje się po zakończeniu operacji, również przy zapisie raportu. Pod uwagę bierze się ostatnie raportowane zajęcie okna modelu. Przy dokładnie 60% praca trwa w tym samym czacie.

Po przekroczeniu progu kończy się rozpoczęte operacje i zapisuje checkpoint w `progress.md`. Nowy czat otwiera się w tej samej kopii roboczej i podejmuje zapisany krok. Identyfikator czatu zapisuje się przy checkpoincie. Oczekująca decyzja nadal wymaga odpowiedzi, a zaakceptowana rewizja zachowuje akceptację.

Do automatycznego przejścia potrzebne są dane o kontekście prowadzącego i obsługa tworzenia czatów w danej kopii roboczej. W klientach wymagających wyraźnego polecenia można dodać do opisu zadania „Po przekroczeniu 60% kontekstu automatycznie wznawiaj to zadanie w nowym czacie”. Przy braku pomiaru kolejną próbę podejmuje się po następnej operacji. Jeśli klient nie może otworzyć czatu, w odpowiedzi pojawia się polecenie ręcznego wznowienia z checkpointu.

Przerwane zadanie można też wznowić w nowym czacie tego samego projektu, podając nazwę istniejącego katalogu.

```text
$husarz-development Wznów zadanie 30-11-2026-order-export.
```

Husarz odczyta zapis, porówna go z bieżącą gałęzią, commitem i plikami, a następnie ustali pierwszy niedokończony krok. Zachowa akceptację tej samej rewizji planu. Jeśli przerwa nastąpiła przed decyzją, ponownie przedstawi plan. Jeśli brakuje wyniku testów, powtórzy odpowiednie sprawdzenie.

## Lokalny raport zadania

Husarz podaje w czacie odnośnik do pliku `report.html` w lokalnym katalogu zadania. Plik otwiera się dwuklikiem w przeglądarce. Strona pokazuje stan każdego z dziesięciu etapów, obecną czynność, kolejny krok i aktualną rewizję planu. Przy decyzjach, zmianach zakresu i jawnie przyjętych ryzykach widoczny jest etap, na którym je odnotowano.

Raport korzysta z wydzielonych tabel Markdown w plikach `progress.md` i `plan.md`. Ich treść przeznaczona dla odbiorcy jest zapisywana w języku zadania. Techniczna część dziennika pozostaje angielska. Na stronę trafiają wyłącznie podsumowania przeznaczone do raportu.

Husarz aktualizuje raport przy każdym zapisie postępu. Otwarta karta przeglądarki sprawdza lokalny plik `report-version.js` co około 2,5 sekundy. Oba wygenerowane pliki powinny leżeć w tym samym katalogu. Do generowania wystarcza Python 3. Do oglądania wystarcza przeglądarka. Raport działa bez serwera i połączenia z siecią. Przy wznowieniu starszego zadania Husarz uzupełnia tabele na podstawie zapisanego przebiegu.

Podczas ręcznej edycji plików Markdown można włączyć ciągłą aktualizację. Polecenie uruchamia się z katalogu projektu, podstawiając nazwę zadania:

```sh
python3 "$HOME/.agents/skills/husarz-development/scripts/report.py" --watch ".husarz/tasks/dd-mm-yyyy-task-name"
```

## Decyzje podczas planowania

Husarz przedstawia możliwe decyzje w czacie jako klikalne odpowiedzi, gdy klient udostępnia odpowiedni formularz. Zalecany wariant ma krótkie uzasadnienie. Akceptacja dotyczy wskazanej rewizji planu i wymaga wysłania odpowiedzi. W klientach bez formularzy dostępne są numerowane opcje.

Przełączenie sesji w natywny Plan mode zależy od klienta Codexa. Jeśli steruje nim użytkownik, tryb można wybrać przed planowaniem, np. poleceniem `/plan` w Codex CLI. W trybie ograniczającym zapis aktualizacja plików i raportu następuje po powrocie do trybu umożliwiającego edycję.

## Skille i narzędzia

Repozytorium dostarcza skill sterujący `husarz-development`. Poszczególne etapy korzystają również ze skilli i narzędzi dostępnych w środowisku Codexa.

| Zastosowanie | Skill lub narzędzie |
|---|---|
| Dobór scenariuszy testowych dla .NET | `$test-case-designer` |
| Implementacja produkcyjna C#/.NET | `$dotnet-implementation` |
| Pisanie i weryfikacja testów jednostkowych C# | `$unit-test-writer`, następnie `$verify-simplify-unit-tests` |
| Końcowe formatowanie zmian w kodzie | `$clean-code-separations` |
| Zakres zmian i komunikacja | `$ponytail` w trybie `full` oraz `$caveman` zgodnie z preferencjami użytkownika |
| Skracanie wyników poleceń | RTK zgodnie z lokalnym `RTK.md` |

## Wersjonowanie

Pierwsze wydanie skilla `husarz-development` jest przygotowywane jako `0.1.0`. Do czasu publikacji kolejne zmiany zapisuje się w sekcji `Unreleased`, zachowując numer `0.1.0` w polu `metadata.version`. Numer zwiększa się dopiero przy kolejnych wydaniach. PATCH oznacza zgodną poprawkę, MINOR zgodne rozszerzenie, a MAJOR niekompatybilną zmianę zachowania lub formatu wznowienia. Numer rewizji planu dotyczy jednego zadania i jest niezależny od wersji skilla. [Definicja husarz-development](skills/husarz-development/SKILL.md) · [Historia wydań](skills/husarz-development/CHANGELOG.md)
