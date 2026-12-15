// Stand-ins for UnityEngine.TestTools.LogAssert and UnityEditor.AssetDatabase.
// LogAssert.Expect checks nothing here; AssetDatabase loads nothing (tests that need real assets
// are left to Unity: see Tools/LogicTests/README.md).
using System.Text.RegularExpressions;

namespace UnityEngine
{
    public enum LogType { Error, Assert, Warning, Log, Exception }
}

namespace UnityEngine.TestTools
{
    public static class LogAssert
    {
        public static bool ignoreFailingMessages;
        public static void Expect(LogType type, string message) { }
        public static void Expect(LogType type, Regex message) { }
        public static void NoUnexpectedReceived() { }
    }
}

namespace UnityEditor
{
    public static class AssetDatabase
    {
        public static T LoadAssetAtPath<T>(string path) where T : UnityEngine.Object =>
            throw new NUnit.Framework.IgnoreException("Needs the Unity asset database: " + path);
        public static string[] FindAssets(string filter, string[] folders = null) =>
            throw new NUnit.Framework.IgnoreException("Needs the Unity asset database");
    }
}

namespace UnityEditor
{
    using System;
    using System.Collections;
    using System.Reflection;

    /// <summary>Reflection stand-in for the editor's SerializedObject: tests use it to set serialized fields.</summary>
    public class SerializedObject
    {
        private readonly object _target;
        public SerializedObject(UnityEngine.Object target) { _target = target; }
        public SerializedProperty FindProperty(string name) => SerializedProperty.Field(() => _target, _ => { }, name);
        public bool ApplyModifiedPropertiesWithoutUndo() => true;
        public bool ApplyModifiedProperties() => true;
        public void Update() { }
    }

    public class SerializedProperty
    {
        private const BindingFlags Any = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        private readonly Func<object> _get;
        private readonly Action<object> _set;
        private readonly Type _type;

        private SerializedProperty(Func<object> get, Action<object> set, Type type) { _get = get; _set = set; _type = type; }

        internal static SerializedProperty Field(Func<object> owner, Action<object> writeOwnerBack, string name)
        {
            object o = owner();
            FieldInfo f = null;
            for (Type t = o.GetType(); t != null && f == null; t = t.BaseType)
            {
                f = t.GetField(name, Any | BindingFlags.DeclaredOnly);
            }
            if (f == null)
            {
                return null;
            }
            return new SerializedProperty(() => f.GetValue(owner()), v =>
            {
                object current = owner();
                f.SetValue(current, v);
                writeOwnerBack(current); // a struct element is a copy: put it back
            }, f.FieldType);
        }

        private object Value { get => _get(); set => _set(value); }

        public string stringValue { get => (string)Value; set => Value = value; }
        public float floatValue { get => Convert.ToSingle(Value); set => Value = Convert.ChangeType(value, _type); }
        public int intValue { get => Convert.ToInt32(Value); set => Value = _type.IsEnum ? Enum.ToObject(_type, value) : Convert.ChangeType(value, _type); }
        public int enumValueIndex { get => Convert.ToInt32(Value); set => Value = Enum.ToObject(_type, value); }
        public bool boolValue { get => (bool)Value; set => Value = value; }
        public UnityEngine.Object objectReferenceValue { get => (UnityEngine.Object)Value; set => Value = value; }

        private Type ElementType => _type.IsArray ? _type.GetElementType() : _type.GetGenericArguments()[0];

        public int arraySize
        {
            get => Value is ICollection c ? c.Count : 0;
            set
            {
                Type e = ElementType;
                object old = Value;
                if (_type.IsArray)
                {
                    Array a = Array.CreateInstance(e, value);
                    for (int i = 0; i < value; i++)
                    {
                        a.SetValue(old is Array o && i < o.Length ? o.GetValue(i) : NewElement(e), i);
                    }
                    Value = a;
                }
                else
                {
                    var list = (IList)(old ?? Activator.CreateInstance(_type));
                    while (list.Count > value) list.RemoveAt(list.Count - 1);
                    while (list.Count < value) list.Add(NewElement(e));
                    Value = list;
                }
            }
        }

        private static object NewElement(Type e) =>
            e.IsValueType ? Activator.CreateInstance(e) :
            typeof(UnityEngine.Object).IsAssignableFrom(e) || e == typeof(string) ? null : Activator.CreateInstance(e, true);

        public SerializedProperty GetArrayElementAtIndex(int i) =>
            new SerializedProperty(() => ((IList)Value)[i], v => ((IList)Value)[i] = v, ElementType);

        public SerializedProperty FindPropertyRelative(string name) => Field(_get, _set, name);
    }
}
