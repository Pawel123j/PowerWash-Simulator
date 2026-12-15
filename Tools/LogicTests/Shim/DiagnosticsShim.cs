// Stand-in for Zmywak.Core.Diagnostics.StartupTimeline (the real one needs Unity's profiler).
using System;

namespace Zmywak.Core.Diagnostics
{
    public static class StartupTimeline
    {
        private sealed class Nothing : IDisposable { public void Dispose() { } }
        private static readonly Nothing None = new Nothing();
        public static IDisposable Measure(string name) => None;
        public static void Mark(string name) { }
    }
}
