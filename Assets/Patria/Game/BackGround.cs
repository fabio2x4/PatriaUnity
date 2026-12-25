using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using Microsoft.Xna.Framework.Graphics;
using Microsoft.Xna.Framework;

namespace PMGuanabo2x4
{
    public partial class BackGround
    {
        private int _X;
        private int _Y;
        private Texture2D _Texture2D;

        public BackGround(Texture2D texture2D, int x, int y)
        {
            this.Texture2D = texture2D;
            this.X = x;
            this.Y = y;
        }

        public BackGround(GraphicsDevice graphicsDevice, int width, int height)            
        {
            this.Texture2D = new Texture2D(graphicsDevice, width, height);
        }

        public BackGround(Texture2D texture2D)
        {
            this.Texture2D = texture2D;
        }

        public int Width
        {
            get { return this.Texture2D.Width; }
        }

        public int Height
        {
            get { return this.Texture2D.Height; }
        }

        public int X
        {
            get { return _X; }
            set { _X = value; }
        }

        public int Y
        {
            get { return _Y; }
            set { _Y = value; }
        }

        public Texture2D Texture2D
        {
            get { return _Texture2D; }
            set { _Texture2D = value; }
        }

        public Point Position
        {
            get { return new Point(X, Y); }
            set { X = value.X; Y = value.Y; }
        }
    }
}
