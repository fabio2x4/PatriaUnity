using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Services;
using PMGuanabo2x4.Services.Presentation;

namespace PMGuanabo2x4
{
    /// <summary>The jolongo in play: an item or a page taken, the line it shows, and the fade a reaction asks for.</summary>
    public partial class Level
    {
        //--- Kept as written, in Spanish; put into the language in force when drawn, the count after it.
        private string captionText;
        private string captionCount;
        private float captionSeconds;
        private float captionClock;
        private Voice captionVoice;

        /// <summary>The top of his head in design units, as last drawn: where his thought cloud hangs.</summary>
        private Vector2 thoughtHead;

        private float fadeSeconds;
        private float fadeHold;
        private float fadeClock = -1.0f;

        /// <summary>A diary line written into the landscape: its words, its point in the world once first drawn, its clock and length.</summary>
        private sealed class Written
        {
            public string Text;
            public float Clock;
            public float Seconds;
        }

        private readonly List<Written> written = new List<Written>();

        /// <summary>A line for a while: narration into the jolongo's log only, the diary on a paper strip low in the view, the rest as his thought.</summary>
        public void ShowCaption(string text, float seconds = 4.0f, string count = null, Voice voice = Voice.Hint)
        {
            if (string.IsNullOrWhiteSpace(text))
            {
                return;
            }

            if (voice == Voice.Narration)
            {
                //--- Fabio, 2026-12-10: narration is never shown in play, only kept in the log.
                if (Game2x4.CurrentRun.Note(Chapter?.Place ?? string.Empty, text))
                {
                    Game2x4.Trace?.WriteLine("    log: " + text);
                }

                return;
            }

            if (voice == Voice.Diary && Player != null && fadeClock < 0.0f)
            {
                //--- An older line still showing gives way quickly; the new one shows whole at once.
                foreach (Written w in written)
                {
                    w.Seconds = Math.Min(w.Seconds, w.Clock + Caption.FadeOut * 0.6f);
                }

                written.Add(new Written { Text = text, Seconds = Math.Max(seconds, Caption.ReadSeconds(text) + 3.0f) + Caption.FadeOut });
                Game2x4.Trace?.WriteLine("    caption (Diary, written): " + text);
                return;
            }

            captionText = text;
            captionCount = count;
            captionSeconds = seconds > 0.0f ? seconds : 4.0f;
            captionClock = 0.0f;
            captionVoice = voice;
            Game2x4.Trace?.WriteLine("    caption (" + voice + "): " + text + count);
        }

        /// <summary>Lays him down on the floor where he stands, for the night.</summary>
        public void LayPlayerDown()
        {
            Player.LieDown();
        }

        /// <summary>Sits him down on the ground where he is for the rest of the chapter: the end under L14's ceiba.</summary>
        public void SitPlayerDown()
        {
            Player.SitDown();
        }

        /// <summary>Stands him where he is for the rest of the chapter: the end on L13's balcony.</summary>
        public void StandPlayerStill()
        {
            Player.StandStill();
        }

        /// <summary>Stands him still, his arms raised to the crowd once.</summary>
        public void HailPlayer()
        {
            Player.Hail();
        }

        /// <summary>Holds him in an embrace for those seconds, his middle put at x, facing side.</summary>
        public void EmbracePlayer(float seconds, float x, int side)
        {
            Player.Embrace(seconds, x, side);
        }

        /// <summary>Up from where he lay, for the morning after a night in the middle of a chapter.</summary>
        public void WakePlayer()
        {
            Player.GetUp();
        }

        /// <summary>Puts a thing into his hand; what he held lies at his feet.</summary>
        public void PutInHand(string kind)
        {
            Player.TakeInHand(kind);
            if (string.Equals(kind, RunState.Leaves, System.StringComparison.OrdinalIgnoreCase))
            {
                Gathered(RunState.Leaves);
            }
        }

        /// <summary>One more of a kind gathered, counted under the bottle, which comes up to show it.</summary>
        public void Gathered(string kind)
        {
            Game2x4.CurrentRun.Gather(kind);
            Menu.Show(StatusShowingType.Player);
        }

        /// <summary>Puts him somewhere at once: the far shore of a passage by sea, the entrance of a street he was seen in.</summary>
        public void PutPlayer(Vector2 where)
        {
            Game2x4.Trace?.WriteLine("    put at " + (int)where.X + "," + (int)where.Y);
            Player.PutBack(where);
        }

        /// <summary>True while a fade holds the screen at negro, so what changes then is never seen changing.</summary>
        public bool ScreenDark
        {
            get { return fadeClock >= fadeSeconds && fadeClock <= fadeSeconds + fadeHold; }
        }

        /// <summary>To negro over seconds, held, and back over the same.</summary>
        public void FadeScreen(float seconds, float hold)
        {
            fadeSeconds = System.Math.Max(0.05f, seconds);
            fadeHold = System.Math.Max(0.0f, hold);
            fadeClock = 0.0f;
        }

        /// <summary>Into the jolongo. A kept thing says its name the first time; a spent one says how many each time. False when it did not fit.</summary>
        public bool GrantItem(string id)
        {
            if (string.IsNullOrWhiteSpace(id) || !Game2x4.CurrentRun.Give(id))
            {
                return false;
            }

            Gathered(RunState.Things);
            ItemModel item = Backpack.Item(id);
            int count = Game2x4.CurrentRun.Count(id);
            Game2x4.Trace?.WriteLine("    jolongo: " + id + (item != null && item.Spent ? " x" + count : string.Empty));
            ShowCaption(item == null ? id : item.Name, 4.0f, item != null && item.Spent ? "  ×" + count : null, Voice.Item);
            return true;
        }

        /// <summary>One of a spent thing out of the jolongo, used. False when there was none.</summary>
        public bool SpendItem(string id)
        {
            if (string.IsNullOrWhiteSpace(id) || !Game2x4.CurrentRun.Spend(id))
            {
                return false;
            }

            Game2x4.Trace?.WriteLine("    spent: " + id + ", " + Game2x4.CurrentRun.Count(id) + " left");
            return true;
        }

        /// <summary>A diary page kept, and read out the first time it is found.</summary>
        public void FindPage(string id)
        {
            if (string.IsNullOrWhiteSpace(id) || Game2x4.CurrentRun.Pages.Contains(id))
            {
                return;
            }

            Game2x4.CurrentRun.Pages.Add(id);
            Game2x4.Trace?.WriteLine("    page: " + id);
            ShowCaption(Backpack.Page(id)?.Text ?? id, 5.0f, null, Voice.Diary);
        }

        /// <summary>On real time, as the card is, so a hitstop does not hold a line on screen.</summary>
        private void UpdateOverlays(float elapsed)
        {
            for (int i = written.Count - 1; i >= 0; i--)
            {
                written[i].Clock += elapsed;
                if (written[i].Clock >= written[i].Seconds)
                {
                    written.RemoveAt(i);
                }
            }

            if (captionText != null)
            {
                captionClock += elapsed;

                if (captionClock >= captionSeconds)
                {
                    captionText = null;
                }
            }

            if (fadeClock >= 0.0f)
            {
                fadeClock += elapsed;

                if (fadeClock >= (fadeSeconds * 2.0f) + fadeHold)
                {
                    fadeClock = -1.0f;
                }

                //--- The HUD is its own component and draws over the chapter, so under a fade it goes.
                Menu.Visible = fadeClock < 0.0f;
            }
        }

        /// <summary>The fade over the chapter, then the line over the fade, so a line can be read in the dark.</summary>
        private void DrawOverlays(SpriteBatch spriteBatch, Texture2D flat, Rectangle view)
        {
            if (fadeClock >= 0.0f)
            {
                float dark = fadeClock < fadeSeconds ? fadeClock / fadeSeconds
                    : fadeClock < fadeSeconds + fadeHold ? 1.0f
                    : 1.0f - ((fadeClock - fadeSeconds - fadeHold) / fadeSeconds);

                spriteBatch.Draw(flat, view, new Color(20, 17, 14) * MathHelper.Clamp(dark, 0.0f, 1.0f));
            }

            //--- Over the fade, so a line written as the chapter goes dark stays to be read.
            foreach (Written w in written)
            {
                Caption.DrawSubtitle(spriteBatch, flat, view, Strings.World(w.Text), w.Clock, w.Seconds);
            }

            if (captionText != null)
            {
                //--- His thought, by his head; over a fade, where he is not seen, the band low on the screen.
                string line = Strings.World(captionText) + captionCount;
                if (Player != null && fadeClock < 0.0f)
                {
                    Caption.DrawThought(spriteBatch, flat, view, thoughtHead, line, captionClock, captionSeconds, captionVoice);
                }
                else
                {
                    Caption.Draw(spriteBatch, flat, view, line, Caption.Alpha(captionClock, captionSeconds), captionVoice);
                }
            }

            //--- Over his thought, so a line never hides what the hands can do.
            if (fadeClock < 0.0f)
            {
                DrawPrompt(spriteBatch, view);
            }
        }
    }
}
