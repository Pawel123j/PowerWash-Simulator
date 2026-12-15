// The one piece of DishMeshFactory the dirt logic needs (the rest builds meshes, which plain .NET cannot).
// Copied verbatim from Assets/_Project/Scripts/Kitchen/Dishes/DishMeshFactory.cs; ShimDriftTests fails if the two differ.
using UnityEngine;
using Zmywak.Core.Data;

namespace Zmywak.Kitchen.Dishes
{
    public static class DishMeshFactory
    {
        public static Vector2? WallBand(DishShape shape)
        {
            switch (shape)
            {
                case DishShape.Pan:
                    return new Vector2(0.4f, 0.45f);
                case DishShape.Glass:
                    return new Vector2(0.38f, 0.5f);
                case DishShape.Bowl:
                    return new Vector2(0.36f, 0.48f); // only the steep upper wall: the lower curve is near flat from above
                case DishShape.Pot:
                    return new Vector2(0.42f, 0.47f);
                case DishShape.Mug:
                    return new Vector2(0.38f, 0.43f);
                case DishShape.Roaster:
                    return new Vector2(0.41f, 0.46f);
                default:
                    return null;
            }
        }
    }
}
