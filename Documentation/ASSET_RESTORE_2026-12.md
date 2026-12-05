# Odtworzenie plików Git LFS (5.12.2026)

164 plików binarnych (Git LFS) nigdy nie trafiło na GitHub: w repo były tylko wskaźniki, a oryginały
zostały usunięte z dysku. Checkout z LFS kończył się błędem 404, więc build Androida w CI nie startował.
Pliki odtworzono tak wiernie, jak się dało, z tego, co jest w repo.

| Grupa | Pliki | Jak odtworzone | Zgodność z oryginałem |
|---|---|---|---|
| Tekstury kuchni i pokoju, efekty, UI, ikony, mapy | 66 PNG | Te same generatory co w Unity (`KitchenArt`, `FxArt`, `UiArt`, `RoomArt`), skompilowane poza Unity z zastępczymi typami `UnityEngine` | Ten sam kod i ziarna losowości. `Mathf.PerlinNoise` jest odtworzony (klasyczny szum Perlina), więc ziarno w kilku teksturach może się minimalnie różnić |
| Paleta resztek jedzenia | 1 PNG | `BlenderArt.EnsurePalette` z zapisanych `Art/Source/Leftovers*.json` | Ten sam algorytm |
| Dźwięki gry i kuchni | 66 WAV | `GameSoundsBake.Bake` i `RecordedSounds.Bake` z tymi samymi plikami z paczek CC0 (Kenney, rubberduck, patrz CREDITS.md); syntetyczne przez `GameSynth` | Ta sama obróbka; długości zgadzają się z oryginałami (różnice rzędu milisekund z dekodera Vorbis) |
| Portrety postaci | 19 PNG | **Nowe**, stylizowane portrety 2D: `Tools/Portraits2D/paint_portraits.py`, według opisów postaci z `Tools/Blender/portrait_catalogue.py` | Inny wygląd niż rendery z Blendera. Skrypty modelu (`portrait_model.py` itd.) nigdy nie były w repo, więc renderów nie da się powtórzyć |
| Lightmapy i sondy odbić (3 sceny) | 12 EXR | Neutralne zastępstwa: równe światło odbite, prosty „studyjny” gradient w sondach | **Tymczasowe.** Po „Run All” w Unity (`BakedLighting.Bake`) zostaną wypieczone od nowa i nadpisane |

Źródła paczek CC0 pobrano z publicznych kopii na GitHubie, bo kenney.nl i opengameart.org były niedostępne
z maszyny, na której pracowano. Dwa pliki sprawdzono sumą SHA-256 z innym, niezależnym źródłem.

## Co zrobić w Unity

1. Otwórz projekt, uruchom **Run All**. Lightmapy i sondy odbić wypieką się od nowa.
2. Obejrzyj portrety w dialogach. Jeśli wolisz rendery 3D, trzeba odtworzyć skrypty modelu postaci dla Blendera.
3. Pliki są w repo jako zwykłe pliki Gita, nie LFS (reguły na końcu `.gitattributes`), bo z chmury nie dało się wysłać
   obiektów LFS. Jeśli chcesz wrócić do LFS: usuń te trzy reguły i uruchom
   `git lfs migrate import --include="Assets/_Project/**"` na komputerze z Git LFS.
