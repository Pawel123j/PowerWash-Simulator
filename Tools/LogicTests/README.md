# Logic tests (no Unity)

`dotnet test Tools/LogicTests` compiles the game's plain-C# logic and the EditMode tests that need no scene or asset
database, against a small stand-in for UnityEngine (`Shim/`), and runs them with NUnit on .NET 8.

- Covered: Core (Data, Save, Settings, Telemetry, Services, Events), Meta, Narrative, and the kitchen models
  (`DishInstance`, `DirtCanvas`, `ShiftResultCalculator`, `ShiftTimer`, `Fatigue`, `DishwasherRepair`).
- Not covered: MonoBehaviours in scenes, physics, rendering, input, audio, PlayMode. Unity stays the authority.
- The shim imitates `JsonUtility` (fields only), `PlayerPrefs` (in memory), `Mathf.PerlinNoise` (Ken Perlin's improved
  noise, not bit-identical to Unity's) and `SerializedObject` (reflection). Tests that load assets are skipped.
- `Shim/DishMeshFactoryShim.cs` copies `DishMeshFactory.WallBand`; `ShimDriftTests` fails if the copy drifts.

Adding a pure-logic EditMode test: put it in `Assets/Tests/EditMode/` as usual and list its file in `LogicTests.csproj`.
