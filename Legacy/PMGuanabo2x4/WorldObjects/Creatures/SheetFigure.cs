using System;
using System.Collections.Generic;
using Microsoft.Xna.Framework;
using Microsoft.Xna.Framework.Graphics;
using PMGuanabo2x4.Models;
using PMGuanabo2x4.Services.Sheets;
using PMGuanabo2x4.Sprites;

namespace PMGuanabo2x4.Creatures
{
    /// <summary>A figure drawn from a sheet's Stand, Walk and Run rows in one ink, or any other row played once: the companions, the watchers. A stand-in until Fabio draws them.</summary>
    public sealed class SheetFigure
    {
        private const int CellHeight = 160;

        /// <summary>Where the feet are in a cell, up from its bottom.</summary>
        private const float FootPad = 10.0f;

        private readonly SheetPages pages;
        private readonly List<SpriteSheetState> rows;
        private readonly int walkRow;
        private readonly int standRow;
        private readonly int runRow;

        /// <summary>The row being played once and held on its last frame, or -1 for the walk and stand; and each of its frames.</summary>
        private int onceRow = -1;
        private float onceFrameSeconds;

        private int row;
        private float clock;
        private int frame;

        public SheetFigure(SheetPages pages)
        {
            this.pages = pages;
            rows = pages?.Rows;

            if (rows != null)
            {
                walkRow = Math.Max(0, rows.FindIndex(r => r.State == SpriteState.Walk));
                standRow = Math.Max(0, rows.FindIndex(r => r.State == SpriteState.Stand));
                runRow = rows.FindIndex(r => r.State == SpriteState.Run);
                runRow = runRow < 0 ? walkRow : runRow;
                row = standRow;
            }
        }

        /// <summary>True when the sheet has a row for that.</summary>
        public bool Has(SpriteState state)
        {
            return rows != null && rows.FindIndex(r => r.State == state) >= 0;
        }

        /// <summary>The frames in that row, or 0 without it.</summary>
        public int Length(SpriteState state)
        {
            int k = rows?.FindIndex(r => r.State == state) ?? -1;
            return k >= 0 ? rows[k].FrameLength : 0;
        }

        /// <summary>True once a row played once has reached its last frame.</summary>
        public bool Done
        {
            get { return onceRow < 0 || frame >= rows[onceRow].FrameLength - 1; }
        }

        /// <summary>Plays that row once from its first frame and holds its last, until Release.</summary>
        public void Play(SpriteState state, float frameSeconds = 0.07f)
        {
            onceRow = rows?.FindIndex(r => r.State == state) ?? -1;
            onceFrameSeconds = frameSeconds;
            frame = 0;
            clock = 0.0f;
        }

        /// <summary>Holds one frame of that row, until Release: a pose taken from the middle of a move.</summary>
        public void Hold(SpriteState state, int at)
        {
            onceRow = rows?.FindIndex(r => r.State == state) ?? -1;
            onceFrameSeconds = float.MaxValue;
            frame = onceRow >= 0 ? Math.Min(at, rows[onceRow].FrameLength - 1) : 0;
            clock = 0.0f;
        }

        public void Release()
        {
            onceRow = -1;
            frame = 0;
            clock = 0.0f;
        }

        /// <summary>Stands, walks or runs; pace quickens the walk, and the run where the sheet has none.</summary>
        public void Update(float elapsed, bool walking, float pace = 1.0f, bool running = false)
        {
            if (onceRow >= 0)
            {
                row = onceRow;
                clock += elapsed;

                while (clock >= onceFrameSeconds)
                {
                    clock -= onceFrameSeconds;
                    frame = rows[onceRow].Loop ? (frame + 1) % rows[onceRow].FrameLength : Math.Min(frame + 1, rows[onceRow].FrameLength - 1);
                }

                return;
            }

            int now = running ? runRow : walking ? walkRow : standRow;

            if (now != row)
            {
                row = now;
                frame = 0;
            }

            //--- A run row longer than ten frames plays faster, so a stride still takes 0.8s.
            float runFrame = Math.Min(0.08f, 0.8f / Math.Max(1, rows?[runRow].FrameLength ?? 10));
            float perFrame = (running && runRow != walkRow ? runFrame : walking || running ? 0.075f / Math.Max(0.1f, pace) : SheetPages.StandFrameSeconds / Math.Max(0.1f, pace));
            clock += elapsed;

            while (clock >= perFrame)
            {
                clock -= perFrame;
                frame = (frame + 1) % Math.Max(1, rows?[row].FrameLength ?? 1);
            }
        }

        public void Draw(SpriteBatch batch, Vector2 feet, float scale, bool facingLeft, Color ink, float depth)
        {
            Draw(batch, feet, new Vector2(scale), facingLeft, ink, depth, 0.0f);
        }

        /// <summary>Drawn turned about its feet and scaled apart in x and y: a sleeper laid at a slant into the plane, his breath.</summary>
        public void Draw(SpriteBatch batch, Vector2 feet, Vector2 scale, bool facingLeft, Color ink, float depth, float rotation)
        {
            if (rows == null)
            {
                return;
            }

            SpriteSheetState shown = rows[row];
            int f = frame % Math.Max(1, shown.FrameLength);
            Texture2D sheet = pages.Cell(shown, row, f, shown.FrameWidth, CellHeight, out Rectangle source, out Point pad);
            //--- A row widened for its art (Body) keeps the middle of its old cell; the extra columns are on the right.
            float middle = shown.HipX > 0 ? shown.HipX : (shown.Body > 0 ? shown.Body : shown.FrameWidth) / 2.0f;
            float hip = facingLeft ? shown.FrameWidth - middle : middle;
            //--- Art past the cell is drawn around it; facing left the image is mirrored, so its left columns fall behind.
            Vector2 origin = new Vector2(hip + (facingLeft ? 0 : pad.X), CellHeight - FootPad + pad.Y) * pages.Density;

            batch.Draw(sheet, feet, source, pages.InkOf(ink), rotation, origin, scale / pages.Density, facingLeft ? SpriteEffects.FlipHorizontally : SpriteEffects.None, depth);
        }
    }
}
