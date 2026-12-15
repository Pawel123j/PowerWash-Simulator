using System.Collections.Generic;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using Zmywak.Core.Data;
using Zmywak.Core.Save;
using Zmywak.Kitchen.Dishes;
using Zmywak.Meta.Economy;
using Zmywak.Meta.Progress;

namespace Zmywak.Tests
{
    /// <summary>
    /// Regressions for the roadmap's FAZA 0-1 fixes (Documentation/PRIORITIZED_BACKLOG.md): TASK-005 the last stroke's tool,
    /// TASK-006 one rule for a passed inspection, TASK-007 the guided first plate coming back, TASK-008 the first repair.
    /// Pure logic: they run in Unity's EditMode and in Tools/LogicTests (plain .NET, no Unity licence).
    /// </summary>
    public class RoadmapPhase0Tests
    {
        private DirtTypeDefinition _sauce;
        private ToolDefinition _sponge;
        private ToolDefinition _steelWool;
        private DishDefinition _plate;

        [SetUp]
        public void SetUp()
        {
            _sauce = ScriptableObject.CreateInstance<DirtTypeDefinition>();
            Set(_sauce, "id", "dried_sauce");
            Set(_sauce, "scrubDifficulty", 1.2f);
            _sponge = Tool("sponge", _sauce);
            _steelWool = Tool("steel_wool", null);
            _plate = ScriptableObject.CreateInstance<DishDefinition>();
            var so = new SerializedObject(_plate);
            so.FindProperty("id").stringValue = "plate";
            SerializedProperty layers = so.FindProperty("dirtLayers");
            layers.arraySize = 1;
            layers.GetArrayElementAtIndex(0).FindPropertyRelative("dirtType").objectReferenceValue = _sauce;
            layers.GetArrayElementAtIndex(0).FindPropertyRelative("coverage").floatValue = 0.7f;
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        [TearDown]
        public void TearDown()
        {
            Object.DestroyImmediate(_plate);
            Object.DestroyImmediate(_sponge);
            Object.DestroyImmediate(_steelWool);
            Object.DestroyImmediate(_sauce);
        }

        // ---------------------------------------------------------------- TASK-005 / CODE-003

        [TestCase(1f / 30f)]
        [TestCase(1f / 60f)]
        public void TheStrokeThatTakesTheLastDirtOff_WasMadeWithTheRightTool(float deltaTime)
        {
            DishInstance dish = ScrapedAndRinsed();
            bool finished = false;
            for (int pass = 0; pass < 400 && !finished; pass++)
            {
                for (float v = 0.05f; v <= 0.95f && !finished; v += 0.06f)
                {
                    for (float u = 0.05f; u <= 0.95f && !finished; u += 0.06f)
                    {
                        if (!dish.ScrubAt(_sponge, new Vector2(u, v), deltaTime))
                        {
                            continue;
                        }

                        Assert.IsTrue(dish.LastStrokeToolSuited, "A sponge stroke on dried sauce was scored as the wrong tool");
                        finished = dish.Stage != WashStage.AwaitingScrub;
                    }
                }
            }

            Assert.IsTrue(finished, "The plate never came clean");
            Assert.IsFalse(dish.ToolSuits(_sponge), "Setup: after the last stroke nothing is left for the sponge");
            Assert.IsTrue(dish.LastStrokeToolSuited, "The final stroke must keep the verdict it was made with");
        }

        [Test]
        public void TheWrongTool_IsStillTheWrongTool()
        {
            DishInstance dish = ScrapedAndRinsed();
            bool moved = false;
            for (int i = 0; i < 50 && !moved; i++)
            {
                moved = dish.ScrubAt(_steelWool, new Vector2(0.5f, 0.5f), 0.1f);
            }

            Assert.IsTrue(moved, "Setup: steel wool should still scrub, slowly");
            Assert.IsFalse(dish.LastStrokeToolSuited, "Steel wool on dried sauce must count as the wrong tool");
        }

        [Test]
        public void AStrokeOnADishNotBeingScrubbed_SuitsNothing()
        {
            var dish = new DishInstance(_plate, 3);
            Assert.IsFalse(dish.ScrubAt(_sponge, new Vector2(0.5f, 0.5f), 0.1f));
            Assert.IsFalse(dish.LastStrokeToolSuited);
        }

        // ---------------------------------------------------------------- TASK-006 / CODE-004

        [TestCase(false, 0, false, false, TestName = "Inspection_EarlyExit_Clean_IsNotPassed")]
        [TestCase(false, 1, false, false, TestName = "Inspection_EarlyExit_Broken_IsNotPassed")]
        [TestCase(false, 0, true, false, TestName = "Inspection_EarlyExit_Collapse_IsNotPassed")]
        [TestCase(true, 0, false, true, TestName = "Inspection_Whole_Clean_IsPassed")]
        [TestCase(true, 1, false, false, TestName = "Inspection_Whole_Broken_IsNotPassed")]
        [TestCase(true, 0, true, false, TestName = "Inspection_Whole_Collapse_IsNotPassed")]
        public void AnInspection_PassesOnlyWorkedToTheEnd_WithNothingBroken(bool whole, int broken, bool collapsed, bool passed)
        {
            Assert.AreEqual(passed, SpecialShifts.InspectionPassed(broken, collapsed, whole));

            ShiftResult result = Inspection(whole ? 180f : 0f, passed);
            var record = new CareerRecord();
            record.Record(result);
            Assert.AreEqual(passed ? 1 : 0, record.inspectionsPassed);
            Assert.AreEqual(!whole, result.InspectionAbandoned);
        }

        [Test]
        public void TheCareer_DoesNotCountAnInspectionWalkedOutOf_EvenIfTheResultSaysPassed()
        {
            // An older caller (or a save replayed) may still mark it passed: the record checks the time itself.
            var record = new CareerRecord();
            record.Record(Inspection(elapsed: 0f, passed: true));
            record.Record(Inspection(elapsed: 120f, passed: true));
            Assert.AreEqual(0, record.inspectionsPassed, "A 0-second or cut-short inspection was counted");

            record.Record(Inspection(elapsed: 180f, passed: true));
            Assert.AreEqual(1, record.inspectionsPassed, "A whole, clean inspection counts once");
        }

        [Test]
        public void APassedInspection_IsKeptOnce_ThroughASaveRoundTrip()
        {
            var ledger = new LifeLedger(LifeRules.Default, null);
            ledger.CompleteShift(Inspection(elapsed: 180f, passed: true));
            var data = new SaveData();
            ledger.WriteTo(data);
            var reloaded = new LifeLedger(LifeRules.Default, null);
            reloaded.LoadFrom(data);
            Assert.AreEqual(1, reloaded.WorkRecord.inspectionsPassed);
        }

        // ---------------------------------------------------------------- TASK-007 / CODE-005

        [Test]
        public void TheGuidedFirstPlate_ComesBack_AfterItWasWalkedOutOf_UntilItIsDone()
        {
            const int first = 1;
            var tips = new List<string>();
            Assert.IsTrue(TutorialProgress.FirstDishDue(first, first, tips), "A new life opens on the guided plate");
            Assert.IsFalse(TutorialProgress.FirstDishDue(2, first, tips), "A save that never started the lesson is left as it was");

            tips.Add(TutorialProgress.FirstDishInterrupted);
            Assert.IsTrue(TutorialProgress.FirstDishDue(2, first, tips), "Walked out of on day 1: the lesson comes back on day 2");
            Assert.IsTrue(TutorialProgress.FirstDishDue(5, first, tips), "...and on any later day until it is done");

            tips.Add(TutorialProgress.FirstDish);
            Assert.IsFalse(TutorialProgress.FirstDishDue(2, first, tips), "Done is done");
            Assert.IsFalse(TutorialProgress.FirstDishDue(first, first, tips));
            Assert.IsTrue(TutorialProgress.FirstDishDue(first, first, null), "No save yet: the first day teaches");
        }

        // ---------------------------------------------------------------- TASK-008 / CODE-006

        [Test]
        public void ABreakdownWalkedOutOf_IsNotTheFirstRepair_AndTheScriptedOneComesAgain()
        {
            LifeLedger ledger = LedgerOnTheBreakdownsDay();
            Assert.IsTrue(ledger.PlanShift(SpecialShift.None).TutorialBreakdown, "Setup: the breakdowns' day scripts one");

            ledger.CompleteShift(Shift(breakdowns: 1, repairs: 0));
            Assert.IsFalse(ledger.BreakdownTutorialDone, "Leaving the machine broken is not having fixed it");
            Assert.IsTrue(ledger.LastShiftBrokeDown);
            Assert.IsTrue(ledger.PlanShift(SpecialShift.None).TutorialBreakdown, "The first repair is still to be learned");

            ledger.CompleteShift(Shift(breakdowns: 1, repairs: 1));
            Assert.IsTrue(ledger.BreakdownTutorialDone, "A fixed machine ends the lesson");
            Assert.IsFalse(ledger.PlanShift(SpecialShift.None).TutorialBreakdown, "...and it is not taught again");

            ledger.CompleteShift(Shift(breakdowns: 1, repairs: 0));
            Assert.IsTrue(ledger.BreakdownTutorialDone, "A later unfixed breakdown does not undo the lesson");
        }

        [Test]
        public void AnOldSave_WithTheLessonMarkedDone_KeepsIt()
        {
            var data = new SaveData();
            new LifeLedger(LifeRules.Default, null).WriteTo(data);
            data.breakdownTutorialDone = true;
            var reloaded = new LifeLedger(LifeRules.Default, null);
            reloaded.LoadFrom(data);
            Assert.IsTrue(reloaded.BreakdownTutorialDone);
        }

        // ---------------------------------------------------------------- helpers

        private static LifeLedger LedgerOnTheBreakdownsDay()
        {
            var ledger = new LifeLedger(LifeRules.Default, null);
            while (ledger.DayNumber < MechanicUnlocks.DayOf(Mechanic.Breakdowns))
            {
                ledger.CompleteShift(Shift(breakdowns: 0, repairs: 0));
            }

            return ledger;
        }

        private static ShiftResult Shift(int breakdowns, int repairs) => new ShiftResult
        {
            PlannedSeconds = 180f, ElapsedSeconds = 180f, Wage = 40f, Breakdowns = breakdowns, Repairs = repairs
        };

        private static ShiftResult Inspection(float elapsed, bool passed) => new ShiftResult
        {
            PlannedSeconds = 180f, ElapsedSeconds = elapsed, Special = SpecialShift.Inspection, InspectionPassed = passed, DishesCleaned = 5
        };

        private DishInstance ScrapedAndRinsed()
        {
            var dish = new DishInstance(_plate, 11);
            dish.Scrape();
            dish.Rinse(2f);
            Assert.AreEqual(WashStage.AwaitingScrub, dish.Stage);
            return dish;
        }

        private static ToolDefinition Tool(string id, DirtTypeDefinition effectiveAgainst)
        {
            ToolDefinition tool = ScriptableObject.CreateInstance<ToolDefinition>();
            var so = new SerializedObject(tool);
            so.FindProperty("id").stringValue = id;
            so.FindProperty("cleanPower").floatValue = 1f;
            so.FindProperty("ineffectivePower").floatValue = 0.15f;
            so.FindProperty("brushRadiusScale").floatValue = 1f;
            so.FindProperty("residueFloor").floatValue = 0f;
            SerializedProperty list = so.FindProperty("effectiveAgainst");
            list.arraySize = effectiveAgainst != null ? 1 : 0;
            if (effectiveAgainst != null)
            {
                list.GetArrayElementAtIndex(0).objectReferenceValue = effectiveAgainst;
            }

            so.ApplyModifiedPropertiesWithoutUndo();
            return tool;
        }

        private static void Set(Object target, string property, object value)
        {
            var so = new SerializedObject(target);
            SerializedProperty prop = so.FindProperty(property);
            if (value is string s)
            {
                prop.stringValue = s;
            }
            else if (value is float f)
            {
                prop.floatValue = f;
            }

            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
