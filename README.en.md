# ZMYWAK: Zielona Wyspa (Kitchen Porter)

[Polski](README.md) · **English**

Kuba arrives in Dublin in May 2004 with €20 and a job offer from an agency that seems to have vanished. His first real shift starts at a kitchen sink. By the end of the week, the player has to decide whether to pay rent, send money home or buy shoes that will keep Kuba on his feet through Sunday brunch.

**ZMYWAK** is a portrait-mode Unity game about working in a restaurant kitchen and building a life abroad. In a three-minute shift, the player scrapes, rinses, scrubs and stacks dishes while orders come in. Between shifts, the same character deals with bills, homesickness and conversations in a language he is still learning.

[Run the project](#run-the-project) · [Play the first shift](#play-the-first-shift) · [Explore the code](#explore-the-code) · [Run tests](#run-tests) · [Build for mobile](#build-for-mobile)

This English guide covers gameplay, development and testing. The [Polish README](README.md) also contains the full story walkthrough, design history and dated build notes. The game uses Polish menus and includes English dialogue.

## Run the project

### Quick check without Unity

From the repository root, run the following command with the **.NET 8 SDK**.

```bash
dotnet test Tools/LogicTests
```

This runs the NUnit tests for the core rules, life simulation, dialogue and kitchen models against a small stand-in for UnityEngine. The [logic test guide](Tools/LogicTests/README.md) explains the differences from Unity. Tests that require Unity's asset database are skipped.

### Open the game in Unity

1. Install Git LFS and run `git lfs install` before cloning. For an existing checkout, run `git lfs pull` from the repository root to fetch any missing LFS assets.
2. Install Unity **6000.6.3f1** in Unity Hub, matching [ProjectVersion.txt](ProjectSettings/ProjectVersion.txt). For Android, add Android Build Support, OpenJDK and Android SDK & NDK Tools.
3. Choose **Add project from disk** in Unity Hub. Select the directory containing `Assets`, `Packages` and `ProjectSettings`. The first import downloads the packages listed in [manifest.json](Packages/manifest.json).
4. If Unity asks for TextMeshPro Essentials, import them. Under **Edit → Project Settings → Player**, check that **Active Input Handling** uses **Input System Package (New)**. Restart the editor if prompted.
5. Open [Boot.unity](Assets/_Project/Scenes/Boot.unity) and press **Play**. Select **Rozpocznij grę** (start game) and choose an empty save slot.

The repository already includes the scenes and generated content. **Zmywak → Setup → Run All (1-8)** rebuilds scenes and assets. Use it only when you intend to regenerate content. Save your changes first and inspect the resulting diff. The [setup code](Assets/_Project/Editor/VerticalSliceSetup.cs) also exposes individual steps for narrower changes.

On Windows, a checkout outside a synchronized directory avoids conflicts with the Unity `Library` cache and Gradle intermediates. If a repeat Android build fails at `mergeDebugNativeLibs` with `AccessDeniedException`, check for synchronized read-only directories.

## Play the first shift

From the home screen, finish the opening dialogue and choose **Idź do pracy** (go to work). The first plate has an eight-step tutorial. The kitchen waits while the player learns the gestures. In the editor, use the mouse in place of a finger.

| Step | Gesture | Result |
| --- | --- | --- |
| Pick up | Tap an exposed dish in the pile | It moves to the sink and turns its opening toward the player. |
| Scrape | Swipe across the leftovers | The solid food comes off. |
| Rinse | Hold for about a second | Water runs over the dish. |
| Scrub | Choose a tool and rub across each dirty area | Each stroke cleans the part of the surface it touches. |
| Rack | Lift your finger, grab the clean dish again and drag it to an open space | The dish settles into the rack. A miss returns it to the sink. |
| Wash | Select **Uruchom zmywarkę** (start dishwasher) | The normal cycle takes about 20 seconds. |

A scrub gesture stays a scrub even when the last stain disappears. Release and pick the dish up again to move it. This prevents a final cleaning stroke from throwing a plate across the kitchen.

### Match the tool to the stain

| Dish | What to do |
| --- | --- |
| Plate | Use **Gąbka** (sponge) on sauce. |
| Frying pan | Remove the burnt layer with **Druciak** (scourer), then use **Płyn** (dish soap) on grease. |
| Bowl | Use **Odstaw do moczenia** (set aside to soak) to loosen dried porridge. |
| Mug | Clean the coffee ring with soap or a sponge. |
| Pot | Remove burnt residue and grease. Leave a 3 × 3 space on the rack. |
| Glass | Wash off the grease with soap. When **Pod światło!** appears, use the light to spot the streaks. |

The rack has 6 × 4 cells. A glass takes one cell, a plate 2 × 2 and a frying pan 4 × 2. Run a cycle before the next large item arrives if the remaining spaces are too small.

The large dishwasher is a separate option. **Do dużej zmywarki** transfers a dirty dish before scrubbing. It holds up to 40 items. Once started, the 30-minute real-time cycle continues after closing the game. Choose **Wypakuj** (unload) during a later shift to receive credit for the cleaned dishes.

### Keep up with service

- The dish pile uses physics. Reaching for buried dishes can disturb the stack, and a collapse or a breakage hurts the score.
- Five shift types, service waves and a day-based shuffle change what arrives and how quickly. The same day uses a repeatable sequence.
- A yellow banner shows an urgent request from the chef. Rack the requested dish before the timer expires to build a Flow streak. Breaking a dish or missing a request breaks the streak.
- When the dishwasher stops and the indicator flashes red, select **Napraw zmywarkę!** (repair the dishwasher). Clear the filter, free the spray arm or reset the breaker. The shift clock keeps running.
- The end-of-shift card shows the result, damage and pay. Scores range from 0 to 100 with grades D through S. Volume, tool choice, rack placement, Flow and urgent orders all matter. Poor output reduces pay, while bonuses and tips reward good shifts.

Weddings bring waves of extra dishes. Inspections require a full shift without breakages or a collapsed pile. On some Sundays, washing the oversized lasagne tray by hand earns an extra reward.

## Life between shifts

The home screen shows the date, wallet and three stats. **Energia** (energy) affects rinsing and scrubbing speed. **Tęsknota** (homesickness) and **Integracja** (integration) influence daily life and the mood of the room.

| Polish menu item | Action |
| --- | --- |
| **Zadzwoń do mamy** | Call home once that evening to ease homesickness and recover some energy. |
| **Pub z ekipą** | Spend time with the team at the cost of money and energy. |
| **Wyślij 20 EUR do domu** | Send money home using the exchange rate for the in-game year. |
| **Słownik slangu** | Review unlocked phrases with Polish explanations. |
| **Mapa** | Explore places connected to Kuba's current home. |
| **Ustawienia** | Adjust text size, graphics, sound, vibration, color accessibility and tilt controls. |

The game reserves money for accrued bills before allowing some purchases. Sleep restores part of the energy used during a shift. A shortfall at the end of the week can carry over into the next day's performance.

### Story and language

Five chapters of six scenes each lead into a five-scene epilogue. The story spans 2004 to 2010. The first weeks cover finding a home, getting paid and earning the crew's trust. Later chapters follow the economic boom and the crash. Earlier choices can open different conversations and change where Kuba lives. After day 35, shifts and evenings continue in the chosen location.

Unknown English words appear blurred while retaining their approximate outline. As Kuba learns, the same words become readable. The [vocabulary tracker](Assets/_Project/Scripts/Narrative/LanguageBarrier/VocabularyTracker.cs) and [word formatter](Assets/_Project/Scripts/Narrative/LanguageBarrier/WordBlurFormatter.cs) handle the effect.

### Save and resume

The menu offers three save slots. Each shows the day, date, place, wallet and story progress. The first slot preserves compatibility with `zmywak_save.json`. [SaveSystem](Assets/_Project/Scripts/Core/Save/SaveSystem.cs) writes to a temporary file before replacing the main save and maintains a backup. A corrupt primary file should leave the good backup intact.

To check persistence, finish a shift and note the day, balance, learned words and story choices. Stop Play mode, reopen the same slot and compare. Test interruption separately by pausing or backgrounding the game mid-shift. A forced close during a shift can return the player to the pre-shift checkpoint.

## Explore the code

| Area | Entry points | What to inspect |
| --- | --- | --- |
| Scene flow | [Boot](Assets/_Project/Scenes/Boot.unity), [MainMenu](Assets/_Project/Scenes/MainMenu.unity), [MetaHub](Assets/_Project/Scenes/MetaHub.unity), [Kitchen_Shift](Assets/_Project/Scenes/Kitchen_Shift.unity) | Startup, slot selection, evenings at home and the kitchen |
| Input and washing | [DishInputRouter](Assets/_Project/Scripts/Kitchen/Input/DishInputRouter.cs), [DishInstance](Assets/_Project/Scripts/Kitchen/Dishes/DishInstance.cs), [DirtCanvas](Assets/_Project/Scripts/Kitchen/Dishes/DirtCanvas.cs) | Pointer gestures, tool choice, contact with the actual mesh and stain removal |
| Kitchen pace | [DishPileController](Assets/_Project/Scripts/Kitchen/Pile/DishPileController.cs), [ShiftSchedule](Assets/_Project/Scripts/Core/Data/ShiftSchedule.cs), [ServiceWaves](Assets/_Project/Scripts/Core/Data/ServiceWaves.cs) | Pile physics, shift selection and how arrivals speed up or slow down |
| Scoring | [ShiftScoring](Assets/_Project/Scripts/Core/Data/ShiftScoring.cs), [ShiftResultCalculator](Assets/_Project/Scripts/Kitchen/Shifts/ShiftResultCalculator.cs) | Grade, wages, penalties and bonuses |
| Life and career | [LifeLedger](Assets/_Project/Scripts/Meta/Progress/LifeLedger.cs), [Career](Assets/_Project/Scripts/Core/Data/Career.cs) | Bills, energy, promotions and long-term progress |
| Narrative | [DialogueSession](Assets/_Project/Scripts/Narrative/Dialogue/DialogueSession.cs), [first chapter](Assets/_Project/Editor/Chapter1Content.cs), [epilogue](Assets/_Project/Editor/Chapter6Content.cs) | Dialogue graphs, player choices and callbacks to earlier decisions |
| Persistence | [SaveMigrations](Assets/_Project/Scripts/Core/Save/SaveMigrations.cs), [TutorialProgress](Assets/_Project/Scripts/Core/Save/TutorialProgress.cs) | Save upgrades and the rules for resuming lessons |
| Rendering | [KitchenArt](Assets/_Project/Editor/KitchenArt.cs), [BakedLighting](Assets/_Project/Editor/BakedLighting.cs), [QualityGovernor](Assets/_Project/Scripts/Core/Graphics/QualityGovernor.cs) | Generated scenery, baked illumination and runtime quality changes |

### Art, audio and performance

The kitchen uses generated meshes and materials with a long-lens perspective camera. The game updates a dish's surface as the player scrubs it. Grease looks glossy, burnt patches have more relief and droplets appear on the exposed surface. Pools of reusable textures and pixel buffers limit allocation during a shift. The graphics settings change the resolution of the dirt masks.

The room mixes baked lighting with moving headlights. The kitchen uses recorded sound effects with synthesized fallbacks. Some music, UI art and props are still provisional. [CREDITS.md](CREDITS.md) lists the sources. The [asset restoration notes](Documentation/ASSET_RESTORE_2026-12.md) describe what was recovered and where to check it.

The kitchen targets 30 FPS on Low and 60 FPS on Medium and High. Menus, the home scene, dialogues and pause target 30 FPS. The development overlay shows the current frame rate, frame time and quality tier. These are targets. Actual performance depends on the device and scene.

## Run tests

| Test suite | How to run it | Coverage |
| --- | --- | --- |
| [.NET logic tests](Tools/LogicTests/) | `dotnet test Tools/LogicTests` | Pure C# rules and selected EditMode tests with a small UnityEngine shim |
| [EditMode](Assets/Tests/EditMode/) | **Window → General → Test Runner → EditMode → Run All** | Unity data, game rules, save compatibility and asset-dependent tests |
| [PlayMode](Assets/Tests/PlayMode/) | **Window → General → Test Runner → PlayMode → Run All** | Scene behavior, simulated input, game flow and UI |
| Device checks | Install a development APK on a physical Android phone | Touch, tilt, audio, haptics, screen insets, interruptions and sustained performance |

The [logic workflow](.github/workflows/logic-tests.yml) runs without a Unity license. To include a new pure logic test, add it under `Assets/Tests/EditMode/` and list the file in [LogicTests.csproj](Tools/LogicTests/LogicTests.csproj). The shim approximates parts of Unity, including serialization and noise. Scene behavior, physics and rendering need the engine.

### What the recorded runs establish

- **15 December 2026** — The documented .NET run passed 235 tests, skipped 7 asset-dependent tests and reported 0 failures. That round covered the final scrubbing stroke, inspection outcomes, tutorial recovery and the first dishwasher repair. The [December progress notes](Documentation/ROADMAP_PROGRESS_2026-12.md) identify the remaining Unity and phone checks.
- **16 October 2026** — The [checkpoint and dialogue report](Documentation/TASK_001_IMPLEMENTATION.md) records 771 passing EditMode tests and 42 passing targeted PlayMode tests. The targeted result covers only that subset and predates the December changes.

For current workflow results, see [GitHub Actions](https://github.com/Pawel123j/PowerWash-Simulator/actions).

### Regression checks to repeat in Unity

1. Scrub the last bit of sauce with a sponge. The game should credit the tool used for the final stroke even though the stain has just disappeared.
2. Exit an inspection before the full shift ends. The result should read **kontrola przerwana** (inspection interrupted), with no inspection bonus or promotion credit.
3. Interrupt the guided plate on day one from the pause menu. The lesson should return on day two.
4. Leave the first scripted dishwasher breakdown unrepaired on day three. The lesson should recur on the next shift. Completing a repair should clear it.

### Batch tests on Windows

Close this project in the Unity editor first. Run PowerShell from the repository root with an active Unity license. Adjust the editor path if Unity Hub installed it elsewhere. The following commands wait for each Unity process to finish and write XML results and logs under `Logs`.

```powershell
$unity = "C:\Program Files\Unity\Hub\Editor\6000.6.3f1\Editor\Unity.exe"
$projectRoot = (Get-Location).Path
$logDir = Join-Path $projectRoot "Logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null

foreach ($suite in @("EditMode", "PlayMode")) {
    $resultFile = Join-Path $logDir "$suite.xml"
    $logFile = Join-Path $logDir "$suite.log"
    $arguments = @(
        "-batchmode", "-projectPath", ('"{0}"' -f $projectRoot),
        "-runTests", "-testPlatform", $suite,
        "-testResults", ('"{0}"' -f $resultFile),
        "-logFile", ('"{0}"' -f $logFile)
    )
    if ($suite -eq "EditMode") { $arguments += "-nographics" }
    $process = Start-Process -FilePath $unity -ArgumentList $arguments -Wait -PassThru
    if ($process.ExitCode -ne 0) { throw "$suite failed. See $logFile" }
    [xml]$report = Get-Content -LiteralPath $resultFile -Raw
    $report.'test-run' | Select-Object total, passed, failed, skipped
}
```

Keep graphics enabled for PlayMode tests that render screenshots or depend on camera projection. The standard test run skips tests marked `Explicit`. The [editor soak test](Assets/Tests/PlayMode/SoakPlayModeTests.cs) runs repeated shifts and evenings to track frame times, memory and resource counts. Set `ZMYWAK_SOAK_MINUTES` to change its duration.

## Build for mobile

### Android development APK

On Windows, close the project in Unity and run [build_android.ps1](Tools/build_android.ps1) from the repository root in PowerShell.

```powershell
.\Tools\build_android.ps1
```

The script locates the pinned editor, checks Android Build Support and calls the [Android build script](Assets/_Project/Editor/AndroidBuildScript.cs). The normal output is `Builds\Android\Zmywak-dev.apk`. Check `Logs\build_android.log` for details. The development build uses IL2CPP, ARM64, minimum API 26 and portrait orientation.

| Goal | Command or editor menu |
| --- | --- |
| Build, install and launch on one connected test phone with USB debugging authorized | `.\Tools\build_android.ps1 -Install` |
| Build the ARMv7 variant for a compatible emulator with 32-bit ARM translation | `.\Tools\build_android.ps1 -Emulator` |
| Build inside Unity | **Zmywak → Build → Build Android (Development APK)** |
| Generate the Xcode project | **Zmywak → Build → Generate iOS Xcode Project (Development)** |
| Build a Windows executable | **Zmywak → Build → Build Windows (EXE)** |

The emulator package is `Builds\Android\Zmywak-dev-emulator.apk`. The project notes describe an earlier Android 11 x86-64 emulator run with ARM translation. Physical-device checks remain separate.

### Validate on a phone

Run a complete day first. Start a new game, finish the plate tutorial, complete the shift, check the results screen and reach day two. Then try the following checks.

- Rotate the phone, use the back gesture and switch apps during a shift. Check the portrait lock, pause state, audio and return to the game.
- Try short taps, scrubbing close to the rim of a dish, dropping dishes onto a crowded rack and inspecting a glass by tilting the phone.
- Turn vibration and sound off and on. Check the strongest haptic response on a breakage and listen for clicks at the ends of audio loops.
- Increase text size and check the dialogue box, timer, repair screen and buttons near screen cutouts. Fixed-size fields limit text enlargement.
- Watch for frame drops as the pile grows, especially on Low with repeated scrubbing. Compare a full shift with a longer session after the device warms up.

With one authorized Android test device connected, [phone_check.ps1](Tools/phone_check.ps1) installs and starts the development APK, captures screenshots and collects logs. [phone_soak.ps1](Tools/phone_soak.ps1) expects the development APK to be installed already. It starts autoplay and collects frame rate, memory, battery and thermal information. Leave the phone untouched during the soak run.

```powershell
.\Tools\phone_check.ps1
.\Tools\phone_soak.ps1 -Minutes 15
```

Look under `Logs\phone_*` for the first check and `Logs\soak_*` for the second. The latter includes `thermal.csv`, `soak_lines.txt` and the gameplay log. Record the device model, OS version, quality tier and length of the run with any findings.

### CI and release builds

The [Android workflow](.github/workflows/android.yml) uses GameCI. It references `UNITY_EMAIL`, `UNITY_PASSWORD` and `UNITY_LICENSE` through GitHub Actions secrets. Keep credentials and signing files outside version control. The APK job depends on EditMode. PlayMode reports separately. On a successful build, the workflow uploads `Zmywak-dev-apk` for seven days. Documentation-only pushes are excluded from this workflow.

For a signed Android App Bundle, review the product and application identifiers, version, target SDK, architecture and signing configuration in Player Settings. Select the Android App Bundle option and use the release keystore intended for this app. The development APK is for testing.

The [iOS generator](Assets/_Project/Editor/IosBuildScript.cs) writes an Xcode project to `Builds/iOS/Xcode`. Compilation and signing take place with Xcode on macOS. The [Windows builder](Assets/_Project/Editor/WindowsBuildScript.cs) provides a separate desktop target.

## Further reading

The following project documents are in Polish.

- [Build and run guide](Documentation/BUILD_AND_RUN.md) covers editor setup, test commands and a phone checklist.
- [Gameplay overview](Documentation/GAME_OVERVIEW.md) and [feature inventory](Documentation/FEATURE_INVENTORY.md) describe the systems and design decisions.
- [QA status](Documentation/QA_STATUS.md) and [project status report](Documentation/PROJECT_STATUS_REPORT.md) record earlier results and limitations.
- [Prioritized backlog](Documentation/PRIORITIZED_BACKLOG.md) and [December progress](Documentation/ROADMAP_PROGRESS_2026-12.md) distinguish completed work from checks still needed.

## License

© 2026 Paweł Jankowicz. All rights reserved. See [LICENSE](LICENSE) for permissions and restrictions and [CREDITS.md](CREDITS.md) for asset attribution.
