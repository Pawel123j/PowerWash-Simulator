using System.Collections.Generic;

namespace Zmywak.Core.Save
{
    /// <summary>
    /// Which of the kitchen's lessons Kuba has had - the guided first plate, the first-time cards (the glass, the soak, the
    /// chef's urgent call...) - kept in the save so each is taught once per life (a new save slot teaches again). Read and
    /// written straight through the save file, touching only its own list, like every persistent part of the game.
    /// </summary>
    public static class TutorialProgress
    {
        /// <summary>The guided first plate (the first shift's opening).</summary>
        public const string FirstDish = "first_dish";

        /// <summary>The guided first plate was walked out of before its end (TASK-007): it comes back on the next shift.</summary>
        public const string FirstDishInterrupted = "first_dish_interrupted";

        /// <summary>
        /// Whether a scheduled shift on <paramref name="day"/> opens on the guided first plate: on its own day (the first),
        /// and on any later day after it was walked out of, until it is done. A save that never started it stays as it was.
        /// </summary>
        public static bool FirstDishDue(int day, int firstDishDay, ICollection<string> seenTips)
        {
            bool done = seenTips != null && seenTips.Contains(FirstDish);
            bool interrupted = seenTips != null && seenTips.Contains(FirstDishInterrupted);
            return !done && (day == firstDishDay || (interrupted && day > firstDishDay));
        }

        /// <summary><see cref="FirstDishDue"/> for the save on disk.</summary>
        public static bool FirstDishDueNow(int day, int firstDishDay) => FirstDishDue(day, firstDishDay, SaveSystem.Load()?.seenTips);

        public static bool Has(string tip)
        {
            SaveData data = SaveSystem.Load();
            return data?.seenTips != null && data.seenTips.Contains(tip);
        }

        public static void Mark(string tip)
        {
            if (string.IsNullOrEmpty(tip))
            {
                return;
            }

            SaveData data = SaveSystem.Load() ?? new SaveData();
            data.seenTips ??= new List<string>();
            if (data.seenTips.Contains(tip))
            {
                return;
            }

            data.seenTips.Add(tip);
            SaveSystem.Save(data);
        }
    }
}
