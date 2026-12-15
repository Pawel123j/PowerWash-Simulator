# Postęp roadmapy — grudzień 2026

Runda z 15.12.2026, gałąź `finish/powerwash-simulator-roadmap`. Dotyczy zadań FAZY 0–1 z [PRIORITIZED_BACKLOG.md](PRIORITIZED_BACKLOG.md).

**Granica pewności.** Środowisko tej rundy nie ma Unity ani licencji (repozytorium nie ma sekretów `UNITY_*`, więc workflow Android też ich nie ma). Zmiany sprawdzono tylko testami logiki w zwykłym .NET (`Tools/LogicTests`). Pełnego Unity EditMode, PlayMode, builda APK ani telefonu **nie uruchomiono**. Nic tu nie przesuwa ocen etapów A–F.

## Co zrobiono

| Zadanie | Stan | Zmiana | Dowód |
|---|---|---|---|
| TASK-005 / CODE-003: ostatni ruch szorowania | wdrożone | `DishInstance.LastStrokeToolSuited` liczone **przed** zdjęciem brudu; ShiftController (WashAccuracy) i haptyka KitchenFx czytają je zamiast `ToolSuits` po ruchu. | `RoadmapPhase0Tests`: ostatni ruch gąbką dla dt 1/30 i 1/60, stalowa wełna dalej jest złym narzędziem. Po przywróceniu starej kolejności test pada (sprawdzone). |
| TASK-006 / CODE-004: zaliczenie inspekcji | wdrożone | Jedna reguła `SpecialShifts.InspectionPassed`: cała zmiana i brak stłuczek/zawalenia. Używają jej wynik zmiany, premia Declana (0 przy przerwanej), ekran wyniku („kontrola przerwana”) i kariera (`CareerRecord` sprawdza też pełny czas). | Macierz wcześnie/do końca × czysto/stłuczka/zawalenie + round-trip zapisu. |
| TASK-007 / CODE-005: przerwana pierwsza lekcja | częściowo | Wyjście ze zmiany w trakcie prowadzonego talerza zapisuje `first_dish_interrupted`; lekcja wraca na kolejnej zmianie, aż zostanie ukończona. Zapisy bez znacznika działają jak dawniej (dzień 1). | Test reguły `TutorialProgress.FirstDishDue`. |
| TASK-008 / CODE-006: pierwsza naprawa | wdrożone | `DishwasherController.Repairs` → `ShiftResult.Repairs`; `LifeLedger` kończy naukę po naprawie, nie po samej awarii. | Wyjście przy zepsutej maszynie → awaria scenariuszowa wraca; po naprawie nie wraca; stary zapis z flagą zostaje. |
| Testy bez Unity | nowe | `Tools/LogicTests`: kod Core/Meta/Narrative i modele kuchni + 25 plików testów EditMode, skompilowane z małą podmianą UnityEngine (`Shim/`). Workflow `.github/workflows/logic-tests.yml` na każdym push i PR, bez sekretów. | 235 zaliczonych, 7 pominiętych (potrzebują bazy assetów Unity), 0 błędów. |
| Nieaktualne testy EditMode | poprawione | Testy odtworzone z DLL (17.11.2026) oczekiwały zapisu v2 i rozmycia słów podkreśleniami. Kod jest już na v3 i rozmywa słowa fontem, więc w Unity te 3 testy też by padły. | `SaveSystemTests` używa `SaveMigrations.CurrentVersion`; `DialogueSessionTests` sprawdza, że nieznane słowa są nieczytelne. |

## Decyzje do potwierdzenia przez właściciela

1. **Inspekcja (TASK-006):** przyjęto rekomendację backlogu, czyli pełny czas + brak błędów. Przerwana inspekcja nie jest ani zaliczona, ani oblana i nie daje premii.
2. **Pierwsza lekcja (TASK-007):** przerwana lekcja zużywa dzień (wypłata za przepracowany czas jak dotąd), ale wraca następnego dnia. Pominięcia lekcji jeszcze nie ma.

## Co zostaje (kolejność wg roadmapy)

- **Uruchomić Unity EditMode i PlayMode** na tej gałęzi (lokalnie: [BUILD_AND_RUN.md](BUILD_AND_RUN.md), albo w chmurze po dodaniu sekretów Unity, por. draft PR #9). Dopiero wtedy TASK-005/006/008 można uznać za potwierdzone.
- TASK-007: przycisk „pomiń lekcję” i informacja o konsekwencjach wyjścia w menu pauzy (zmiana sceny `Kitchen_Shift` w Edytorze) oraz test PlayMode „wyjście w trakcie lekcji → lekcja w dniu 2”.
- TASK-002 (status zapisu i retry w UI), TASK-003 (runner QA w repo, `final_regression.ps1` zaginął), TASK-004 (katalog testów Explicit), TASK-013 (PlayMode jako bramka APK; dziś PlayMode tylko raportuje, bo nie ma jeszcze żadnego przebiegu w chmurze), TASK-017 (referencja TMP).
- FAZY 2–7 wymagają telefonu, testerów i decyzji właściciela (lista w [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md)), nie samego kodu.
