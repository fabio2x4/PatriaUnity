using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace PMGuanabo2x4.Services
{
    /// <summary>A thing carried in the jolongo from chapter to chapter: what the world asks for by Id.</summary>
    public sealed class ItemModel
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public string Line { get; set; }
        public string Icon { get; set; }

        /// <summary>Used up, and counted: a hacho, an orange. Absent, it is kept for ever, as a tool is.</summary>
        public bool Spent { get; set; }

        /// <summary>The most of a spent thing the jolongo holds. Zero takes three.</summary>
        public int Most { get; set; }

        public int MostCarried { get { return Most > 0 ? Most : 3; } }

        /// <summary>The thing in the hand D takes out of the jolongo when there is nothing to stoop for: an orange to throw.</summary>
        public string Hand { get; set; }
    }

    /// <summary>A thing he holds in his hand and throws with D: a stone, an orange, a lit hacho, an armful of dry leaves.</summary>
    public sealed class HeldModel
    {
        public string Id { get; set; }

        /// <summary>Its picture in the hand, flying and lying. Absent draws the chapter's pebble, tinted by Tint.</summary>
        public string Texture { get; set; }

        /// <summary>"#RRGGBB" over the pebble while it has no picture of its own.</summary>
        public string Tint { get; set; }

        /// <summary>Seconds it burns, in the hand or lying, before it is ash. Zero never burns; water puts out what burns.</summary>
        public float Burns { get; set; }

        /// <summary>How far round it its light lifts the dark while it burns. Zero gives none.</summary>
        public float Glow { get; set; }

        /// <summary>The "#RRGGBB" its light lays on what it lights. Absent is firelight.</summary>
        public string GlowColor { get; set; }

        /// <summary>Flames this tall at FlameAt, in its picture's pixels, while it burns: a torch's head.</summary>
        public float Flame { get; set; }
        public int[] FlameAt { get; set; }

        /// <summary>How he carries it, the sheet rows of that Carry: "High" in a raised fist, "Arms" hugged to him. Absent is low, in the fist as it is.</summary>
        public string Carry { get; set; }

        /// <summary>Where his hand takes it, [x, y] in its picture. Absent is its middle, seven tenths down.</summary>
        public int[] Grip { get; set; }

        /// <summary>Degrees it leans ahead of him in his fist.</summary>
        public float Tilt { get; set; }

        /// <summary>Share of a stone's throw it flies, 0 to 1. Zero takes 1.</summary>
        public float Throw { get; set; }

        /// <summary>True for what a thrown stone is to a trigger that wants one: something hard that knocks.</summary>
        public bool Knocks { get; set; }
    }

    /// <summary>A line of the diary found on the way, kept with the day it was written.</summary>
    public sealed class PageModel
    {
        public string Id { get; set; }
        public GameLevel? Chapter { get; set; }
        public string Date { get; set; }
        public string Text { get; set; }
        public bool Verify { get; set; }
    }

    /// <summary>Content/Items.json: every item and page there is. What he has is in RunState.</summary>
    public static class Backpack
    {
        private sealed class CatalogueFile
        {
            public List<ItemModel> Items { get; set; }
            public List<PageModel> Pages { get; set; }
            public List<HeldModel> Held { get; set; }
        }

        private static CatalogueFile catalogue;

        public static IReadOnlyList<ItemModel> Items { get { return Load().Items; } }
        public static IReadOnlyList<PageModel> Pages { get { return Load().Pages; } }
        public static IReadOnlyList<HeldModel> Held { get { return Load().Held; } }

        public static HeldModel Hand(string id)
        {
            return Load().Held.FirstOrDefault(h => string.Equals(h.Id, id, StringComparison.OrdinalIgnoreCase));
        }

        public static ItemModel Item(string id)
        {
            return Load().Items.FirstOrDefault(i => string.Equals(i.Id, id, StringComparison.OrdinalIgnoreCase));
        }

        public static PageModel Page(string id)
        {
            return Load().Pages.FirstOrDefault(p => string.Equals(p.Id, id, StringComparison.OrdinalIgnoreCase));
        }

        /// <summary>Read once; an unreadable file leaves an empty catalogue and says so on the console.</summary>
        private static CatalogueFile Load()
        {
            if (catalogue != null)
            {
                return catalogue;
            }

            try
            {
                var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };
                options.Converters.Add(new JsonStringEnumConverter());
                catalogue = JsonSerializer.Deserialize<CatalogueFile>(ContentPaths.ReadText("Items.json"), options);
            }
            catch (Exception e)
            {
                Game2x4.SecondaryConsole = "Items.json: " + e.Message;
            }

            catalogue ??= new CatalogueFile();
            catalogue.Items ??= new List<ItemModel>();
            catalogue.Pages ??= new List<PageModel>();
            catalogue.Held ??= new List<HeldModel>();
            return catalogue;
        }
    }
}
