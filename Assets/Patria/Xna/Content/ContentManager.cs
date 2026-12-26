using System;
using System.Collections.Generic;
using System.IO;
using Microsoft.Xna.Framework.Audio;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework.Media;
using Patria.Xna;

namespace Microsoft.Xna.Framework.Content
{
    public class ContentLoadException : Exception
    {
        public ContentLoadException(string message) : base(message) { }
        public ContentLoadException(string message, Exception inner) : base(message, inner) { }
    }

    /// <summary>
    /// Loads by asset name as MonoGame's did, from the content root: pictures from their PNG with the pipeline's processing (colour key,
    /// premultiply, mipmaps as Content.mgcb said), fonts from MonoGame's own .xnb, sounds from their WAV, effects by name.
    /// </summary>
    public class ContentManager : IDisposable
    {
        private readonly Dictionary<string, object> loaded = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase);
        private static HashSet<string> mipmapped;
        private static HashSet<string> prebuilt;

        /// <summary>Every picture asked for that is not in the content, once each: the slice's art is a subset.</summary>
        public static readonly HashSet<string> Missing = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        public ContentManager(IServiceProvider serviceProvider)
            : this(serviceProvider, string.Empty)
        {
        }

        public ContentManager(IServiceProvider serviceProvider, string rootDirectory)
        {
            ServiceProvider = serviceProvider;
            RootDirectory = rootDirectory;
        }

        public IServiceProvider ServiceProvider { get; }
        public string RootDirectory { get; set; }

        private GraphicsDevice Device
        {
            get
            {
                var service = ServiceProvider?.GetService(typeof(IGraphicsDeviceService)) as IGraphicsDeviceService;
                return service?.GraphicsDevice ?? GraphicsDeviceManager.Current?.GraphicsDevice;
            }
        }

        public virtual T Load<T>(string assetName)
        {
            string key = Normalise(assetName);

            if (loaded.TryGetValue(key, out object cached) && cached is T hit)
            {
                return hit;
            }

            object made = Read(typeof(T), key);
            loaded[key] = made;
            return (T)made;
        }

        public virtual T LoadLocalized<T>(string assetName)
        {
            return Load<T>(assetName);
        }

        public virtual void Unload()
        {
            foreach (object asset in loaded.Values)
            {
                (asset as IDisposable)?.Dispose();
            }

            loaded.Clear();
        }

        public virtual void UnloadAsset(string assetName)
        {
            string key = Normalise(assetName);

            if (loaded.TryGetValue(key, out object asset))
            {
                (asset as IDisposable)?.Dispose();
                loaded.Remove(key);
            }
        }

        public void Dispose()
        {
            Unload();
        }

        /// <summary>Content-relative, forward slashes, no extension.</summary>
        private static string Normalise(string assetName)
        {
            string name = assetName.Replace('\\', '/');

            while (name.Contains("//"))
            {
                name = name.Replace("//", "/");
            }

            return name.TrimStart('/');
        }

        private static string Full(string key, string extension)
        {
            return Path.Combine(Backend.ContentRoot, key.Replace('/', Path.DirectorySeparatorChar) + extension);
        }

        private object Read(Type type, string key)
        {
            if (type == typeof(Texture2D))
            {
                return ReadPicture(key);
            }

            if (type == typeof(SpriteFont))
            {
                return Xnb.ReadFont(Device, Full(FontKey(key), ".xnb"));
            }

            if (type == typeof(Effect))
            {
                return new Effect(Device, Path.GetFileName(key));
            }

            if (type == typeof(SoundEffect))
            {
                string wav = Full(key, ".wav");
                return File.Exists(wav) ? SoundEffect.FromFile(wav) : SoundEffect.Silent(key);
            }

            if (type == typeof(Song))
            {
                return new Song(key, Full(key, ".mp3"));
            }

            throw new ContentLoadException("No reader for " + type.Name + ": " + key);
        }

        //--- The game names them fonts\Score; the folder is Fonts.
        private static string FontKey(string key)
        {
            return key.StartsWith("fonts/", StringComparison.OrdinalIgnoreCase) ? "Fonts/" + key.Substring(6) : key;
        }

        private Texture2D ReadPicture(string key)
        {
            string path = Full(key, ".png");

            if (!File.Exists(path))
            {
                lock (Missing)
                {
                    Missing.Add(key);
                }

                return new Texture2D(Device, 1, 1) { Name = key };
            }

            PictureCache.Stored stored = Picture(key, path, out Png.Image image);
            Texture2D picture = stored != null
                ? new Texture2D(Device, Mipmapped(key), stored) { Name = key }
                : new Texture2D(Device, image.Width, image.Height, Mipmapped(key), image.Pixels) { Name = key };
            Backend.Graphics.TextureLoaded(picture);
            return picture;
        }

        /// <summary>A picture's final pixels: left in Backend.PictureCache when it holds them (or may grow to), otherwise decoded from the PNG.</summary>
        private static PictureCache.Stored Picture(string key, string path, out Png.Image image)
        {
            bool process = !Listed(ref prebuilt, "prebuilt.txt").Contains(key);
            string pix = Backend.PictureCache == null ? null : Path.Combine(Backend.PictureCache, key.Replace('/', Path.DirectorySeparatorChar) + ".pix");
            PictureCache.Stored stored = pix == null ? null : PictureCache.Open(pix, path, process, Backend.PictureCacheGrows);
            image = null;

            if (stored != null)
            {
                return stored;
            }

            image = Png.Read(path);

            if (process)
            {
                Process(image.Pixels);
            }

            if (pix != null && Backend.PictureCacheGrows)
            {
                PictureCache.Write(pix, path, process, image);
                return PictureCache.Open(pix, path, process, true);
            }

            return null;
        }

        /// <summary>Fills Backend.PictureCache with every picture in the content that it lacks, for a player's build.</summary>
        public static int CachePictures()
        {
            string root = Path.GetFullPath(Backend.ContentRoot);
            string[] files = Directory.GetFiles(Path.Combine(root, "Images"), "*.png", SearchOption.AllDirectories);
            Listed(ref prebuilt, "prebuilt.txt");

            System.Threading.Tasks.Parallel.ForEach(files, new System.Threading.Tasks.ParallelOptions { MaxDegreeOfParallelism = 6 }, file =>
            {
                Picture(Path.ChangeExtension(file.Substring(root.Length + 1), null).Replace('\\', '/'), file, out _);
            });

            return files.Length;
        }

        /// <summary>
        /// MonoGame's TextureProcessor as Content.mgcb sets it for every picture, in its own float steps so the bytes come out the same:
        /// to Vector4, magenta to zero, Color.FromNonPremultiplied, back to Vector4, and to Color again.
        /// </summary>
        public static void Process(Color[] pixels)
        {
            var key = new Vector4(1f, 0f, 1f, 1f);

            for (int i = 0; i < pixels.Length; i++)
            {
                Vector4 v = pixels[i].ToVector4();

                if (v == key)
                {
                    pixels[i] = Color.Transparent;
                    continue;
                }

                Color premultiplied = Color.FromNonPremultiplied(v);
                pixels[i] = new Color(premultiplied.ToVector4());
            }
        }

        private static bool Mipmapped(string key)
        {
            return Listed(ref mipmapped, "mipmapped.txt").Contains(key);
        }

        /// <summary>A list in Images by asset name: mipmapped.txt (Content.mgcb's GenerateMipmaps), prebuilt.txt (PNGs holding MonoGame's built pixels).</summary>
        private static HashSet<string> Listed(ref HashSet<string> set, string file)
        {
            if (set == null)
            {
                var made = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                string list = Path.Combine(Backend.ContentRoot, "Images", file);

                if (File.Exists(list))
                {
                    foreach (string line in File.ReadAllLines(list))
                    {
                        if (line.Trim().Length > 0)
                        {
                            made.Add(line.Trim());
                        }
                    }
                }

                set = made;
            }

            return set;
        }
    }

    /// <summary>MonoGame's built fonts, read from their .xnb as SpriteFontReader reads them.</summary>
    internal static class Xnb
    {
        public static SpriteFont ReadFont(GraphicsDevice device, string path)
        {
            using (var reader = new BinaryReader(File.OpenRead(path)))
            {
                byte[] magic = reader.ReadBytes(3);

                if (magic[0] != 'X' || magic[1] != 'N' || magic[2] != 'B')
                {
                    throw new ContentLoadException("Not an XNB: " + path);
                }

                reader.ReadByte();
                reader.ReadByte();
                byte flags = reader.ReadByte();

                if ((flags & 0xC0) != 0)
                {
                    throw new ContentLoadException("Compressed XNB not read: " + path);
                }

                reader.ReadUInt32();
                int readers = Read7Bit(reader);

                for (int i = 0; i < readers; i++)
                {
                    reader.ReadString();
                    reader.ReadInt32();
                }

                Read7Bit(reader);
                Read7Bit(reader);
                Texture2D texture = ReadTexture(device, reader);
                List<Rectangle> glyphs = ReadRectangles(reader);
                List<Rectangle> cropping = ReadRectangles(reader);
                Read7Bit(reader);
                int count = reader.ReadInt32();
                var characters = new List<char>(count);

                for (int i = 0; i < count; i++)
                {
                    characters.Add(reader.ReadChar());
                }

                int lineSpacing = reader.ReadInt32();
                float spacing = reader.ReadSingle();
                Read7Bit(reader);
                int kernings = reader.ReadInt32();
                var kerning = new List<Vector3>(kernings);

                for (int i = 0; i < kernings; i++)
                {
                    kerning.Add(new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle()));
                }

                char? defaultCharacter = null;

                if (reader.ReadBoolean())
                {
                    defaultCharacter = reader.ReadChar();
                }

                return new SpriteFont(texture, glyphs, cropping, characters, lineSpacing, spacing, kerning, defaultCharacter);
            }
        }

        private static Texture2D ReadTexture(GraphicsDevice device, BinaryReader reader)
        {
            Read7Bit(reader);
            var format = (SurfaceFormat)reader.ReadInt32();
            int width = (int)reader.ReadUInt32();
            int height = (int)reader.ReadUInt32();
            int levels = (int)reader.ReadUInt32();
            byte[] data = null;

            for (int level = 0; level < levels; level++)
            {
                int size = (int)reader.ReadUInt32();
                byte[] bytes = reader.ReadBytes(size);

                if (level == 0)
                {
                    data = bytes;
                }
            }

            byte[] rgba;

            switch (format)
            {
                case SurfaceFormat.Dxt1: rgba = DxtUtil.DecompressDxt1(data, width, height); break;
                case SurfaceFormat.Dxt3: rgba = DxtUtil.DecompressDxt3(data, width, height); break;
                case SurfaceFormat.Dxt5: rgba = DxtUtil.DecompressDxt5(data, width, height); break;
                case SurfaceFormat.Color: rgba = data; break;
                default: throw new ContentLoadException("Font texture format not read: " + format);
            }

            var pixels = new Color[width * height];

            for (int i = 0; i < pixels.Length; i++)
            {
                pixels[i] = new Color(rgba[i * 4], rgba[(i * 4) + 1], rgba[(i * 4) + 2], rgba[(i * 4) + 3]);
            }

            return new Texture2D(device, width, height, false, pixels);
        }

        private static List<Rectangle> ReadRectangles(BinaryReader reader)
        {
            Read7Bit(reader);
            int count = reader.ReadInt32();
            var list = new List<Rectangle>(count);

            for (int i = 0; i < count; i++)
            {
                list.Add(new Rectangle(reader.ReadInt32(), reader.ReadInt32(), reader.ReadInt32(), reader.ReadInt32()));
            }

            return list;
        }

        private static int Read7Bit(BinaryReader reader)
        {
            int result = 0;
            int shift = 0;

            while (true)
            {
                byte b = reader.ReadByte();
                result |= (b & 0x7F) << shift;

                if ((b & 0x80) == 0)
                {
                    return result;
                }

                shift += 7;
            }
        }
    }
}
