# Uruchomienie, testy i build — skrót

Krótka ścieżka od czystego checkoutu. Szczegóły, pułapki Windowsa i historia: [README.md](../README.md) sekcje 1–3, 5, 8 i 9.

## 0. Bez Unity: testy logiki (każdy system z .NET 8)

```bash
dotnet test Tools/LogicTests
```

Kompiluje logikę gry (Core, Meta, Narrative, modele kuchni) i 25 plików testów EditMode ze zwykłym .NET, z małą podmianą UnityEngine w `Tools/LogicTests/Shim/`. Oczekiwany wynik (15.12.2026): **235 zaliczonych, 7 pominiętych, 0 błędów**. Pominięte potrzebują bazy assetów Unity (`AssetDatabase`) i liczą się tylko w Unity. To samo robi workflow `Logic tests` na każdym push i PR, bez sekretów.

Nie zastępuje to testów Unity: nie ma tu scen, fizyki, renderingu, wejścia dotykowego ani dokładnego `Mathf.PerlinNoise`/`JsonUtility` Unity (podmiana je naśladuje). Nowy test czystej logiki dopisz w `Assets/Tests/EditMode/` i dodaj jego plik do listy w `Tools/LogicTests/LogicTests.csproj`.

## 1. Edytor Unity

1. Unity Hub z wersją z `ProjectSettings/ProjectVersion.txt` (`6000.6.3f1`) i modułem **Android Build Support** (OpenJDK, SDK, NDK).
2. `git lfs install` przed klonem (obrazy i dźwięki są w Git LFS lub jako zwykłe bloby po odtworzeniu z 5.12.2026).
3. Unity Hub → **Add project from disk** → otwórz projekt. Pierwszy import pobiera pakiety.
4. Sceny i zawartość są już w repo. **Zmywak → Setup → Run All** uruchamiaj tylko świadomie: przebudowuje sceny i assety z generatorów (README sekcja 3, ryzyko z TASK-018).
5. Otwórz scenę `Assets/_Project/Scenes/Boot.unity` → **Play**. Pętla gry: menu → hub (scena dnia) → kuchnia (zmiana) → karta wyniku → hub, następny dzień.

## 2. Testy Unity

- Edytor: **Window → General → Test Runner → EditMode / PlayMode → Run All**.
- Linia komend (PowerShell, projekt zamknięty w Edytorze): README sekcja 9, kroki 3 i 4 (`-runTests -testPlatform EditMode|PlayMode -testResults ...`). Kod wyjścia 0 oznacza sukces; liczby są w atrybutach `test-run` pliku XML.
- Ostatni pełny wynik w dokumentacji: 771/771 EditMode i 42/42 celowanych PlayMode (16.10.2026, TASK-001). Zmian z 15.12.2026 nie sprawdzono jeszcze w Unity (patrz [ROADMAP_PROGRESS_2026-12.md](ROADMAP_PROGRESS_2026-12.md)).

## 3. Build testowego APK (Android)

Lokalnie (Windows, projekt zamknięty w Edytorze):

```powershell
powershell -ExecutionPolicy Bypass -File Tools\build_android.ps1            # -> Builds\Android\Zmywak-dev.apk
powershell -ExecutionPolicy Bypass -File Tools\build_android.ps1 -Install   # + instalacja i start na telefonie (adb)
```

Development build, IL2CPP, ARM64, min. API 26, tylko pion. Emulator x86_64 potrzebuje buildu `-Emulator` (ARMv7), README 8.0.

W chmurze: workflow **Android** (`.github/workflows/android.yml`) buduje APK po testach EditMode. Wymaga sekretów repo `UNITY_EMAIL`, `UNITY_PASSWORD` i `UNITY_LICENSE` (albo `UNITY_SERIAL` po scaleniu draftu PR #9). Na 15.12.2026 sekrety są puste, więc joby Unity nie przechodzą. Instrukcja dodania: README 8.5.

## 4. Na telefonie (ręcznie)

Smoke: menu → nowa gra → pierwsza zmiana z prowadzonym talerzem → wynik → hub → dzień 2. Potem przerwania (minimalizacja w kuchni, gest wstecz, zabicie aplikacji i ponowne wczytanie). `Tools\phone_check.ps1` robi zrzuty i zbiera błędy z logu. Test na urządzeniu wpisuj do raportu tylko, jeśli naprawdę się odbył.

Do sprawdzenia po zmianach z 15.12.2026:
- wyjście z menu pauzy w trakcie prowadzonego talerza w dniu 1 → w dniu 2 lekcja wraca;
- dzień 3: wyjście przy zepsutej zmywarce → w dniu 4 awaria samouczkowa wraca; po naprawie już nie;
- inspekcja zakończona przed czasem → karta wyniku pisze „kontrola przerwana”, bez premii i bez licznika awansu.

## 5. Wydanie

Podpisany AAB, keystore, identyfikator aplikacji i iOS: README 8.1–8.3. Roadmapa (FAZA 7) wymaga wcześniej zamkniętych bramek bety.
