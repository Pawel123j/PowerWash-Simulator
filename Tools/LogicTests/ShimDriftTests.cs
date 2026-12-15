using System.IO;
using System.Text.RegularExpressions;
using NUnit.Framework;

namespace Zmywak.LogicTests
{
    /// <summary>The shim copies DishMeshFactory.WallBand (the rest of that file builds meshes): the copy must stay the same.</summary>
    public class ShimDriftTests
    {
        [Test]
        public void TheShimsWallBand_IsTheGamesWallBand()
        {
            string root = Path.GetFullPath(Path.Combine(TestContext.CurrentContext.TestDirectory, "../../../../.."));
            string game = File.ReadAllText(Path.Combine(root, "Assets/_Project/Scripts/Kitchen/Dishes/DishMeshFactory.cs"));
            string shim = File.ReadAllText(Path.Combine(root, "Tools/LogicTests/Shim/DishMeshFactoryShim.cs"));
            Assert.AreEqual(WallBand(game), WallBand(shim), "Copy WallBand from DishMeshFactory.cs into Shim/DishMeshFactoryShim.cs");
        }

        private static string WallBand(string source)
        {
            Match m = Regex.Match(source, @"public static Vector2\? WallBand\(DishShape shape\)\s*\{.*?\n        \}", RegexOptions.Singleline);
            Assert.IsTrue(m.Success, "WallBand not found");
            return m.Value.Replace("\r\n", "\n");
        }
    }
}
