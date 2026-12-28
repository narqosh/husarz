# Plain Polish

Use the words a Polish reader would use to describe the task. Write complete sentences with Polish diacritics. Read the result aloud. If it sounds like an official notice or a literal translation, look for the person, the action and the result.

## Write README headings and prose

Prefer short topic names. Use “Ręczna analiza” for “Zleć analizę ręcznie” and “Konfiguracja” for “Skonfiguruj usługi”. Add the component name when needed, as in “Konfiguracja Keycloak”.

Polish verbs can address the reader even without “ty”. Prefer “Panel pokazuje wynik w sekcji **Historia**” to “Wynik znajdziesz w sekcji **Historia**”. Describe a manual action with its actor or control, as in “Administrator uruchamia analizę przyciskiem **Uruchom**”. Avoid repeated “należy”, “można” and “wykonujemy”.

## Choose the right subject

- When a direct instruction is clearer, use a plain verb, as in “Przed uruchomieniem sprawdź nazwę bazy”. Keep the voice consistent within the procedure.
- For automatic behavior, name the component. “Po 30 sekundach serwer zamyka połączenie” makes clear that the reader does nothing.
- If the project requires an impersonal style, describe the requirement or state directly. “Program wymaga połączenia z internetem” is shorter than “W celu korzystania z programu konieczne jest posiadanie połączenia z internetem”.
- For a participle such as “klikając”, check who performs both actions. Rewrite “Klikając Zapisz, plik zostanie utworzony” as “Po kliknięciu **Zapisz** aplikacja tworzy plik”.

## Replace heavy phrasing with actions

Treat these as examples. Choose the revision that fits the actual behavior.

| Draft | Revision |
|---|---|
| Przed przystąpieniem do instalacji należy dokonać weryfikacji wersji systemu. | Przed instalacją sprawdź wersję systemu. |
| W przypadku wystąpienia błędu zapisu aplikacja dokonuje ponowienia próby. | Jeśli zapis się nie uda, aplikacja spróbuje ponownie. |
| Istnieje możliwość dokonania zmiany nazwy raportu. | Nazwę raportu można zmienić. |
| Warto zaznaczyć, że aplikacja domyślnie przechowuje logi przez okres 7 dni. | Aplikacja domyślnie przechowuje logi przez 7 dni. |
| W celu wyeksportowania danych konieczne jest posiadanie uprawnienia `export`. | Eksport danych wymaga uprawnienia `export`. |

Keep useful nouns such as “instalacja” and “eksport”. Break up chains of nouns when they hide the action. “Ustaw, jak często aplikacja tworzy kopie zapasowe” is easier to follow than “Dokonaj konfiguracji częstotliwości tworzenia kopii zapasowych”.

Remove claims like “intuicyjna obsługa” and “sprawne zarządzanie danymi” when they tell readers nothing about the task. If the source lists the available actions, name them. For example, “Karta **Zamówienia** zawiera filtr daty i przycisk eksportu do CSV”.

## Use familiar technical terms

Prefer “domyślnie”, “pobierz” and “uruchom ponownie” to “defaultowo”, “ściągnij” and “zrestartuj” when they express the intended meaning. Watch for literal translations. “The job is running” means “Zadanie jest w toku”. “Eventually” usually means “w końcu”, while “ewentualnie” suggests an option.

Keep established names such as API, Git and Docker. Use a short description when an unfamiliar term matters to the task. Match the interface language, even in a Polish guide. For an English interface, write “Wybierz **Save**”.

Inflect the surrounding noun and leave a literal identifier intact. Write “w pliku `config.yml`” or “w tabeli `Orders`”. Use the same Polish term for a concept throughout. Check the project's vocabulary before treating “konto”, “użytkownik” and “profil” as interchangeable.

## Keep the meaning precise

- Keep “musi”, “może” and “powinien” distinct. “Możesz usunąć plik” gives a choice. “Usuń plik” directs the reader to act.
- Place “tylko” next to the restriction. “Tylko administrator może usunąć wersję roboczą” limits who can act. “Administrator może usunąć tylko wersję roboczą” limits what can be deleted.
- Put the condition first. “Jeśli token wygasł, zaloguj się ponownie” lets readers decide whether the step applies.
- Use natural Polish numbers and units in prose, such as “1 plik”, “2 pliki”, “5 plików” and “1,5 sekundy”. Preserve the exact syntax in code, such as `timeout: 1.5`.
