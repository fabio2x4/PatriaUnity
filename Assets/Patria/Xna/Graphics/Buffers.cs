using System;

namespace Microsoft.Xna.Framework.Graphics
{
    /// <summary>Vertices kept on the CPU and handed to the backend with each draw.</summary>
    public class VertexBuffer : GraphicsResource
    {
        public VertexBuffer(GraphicsDevice graphicsDevice, VertexDeclaration vertexDeclaration, int vertexCount, BufferUsage bufferUsage)
        {
            GraphicsDevice = graphicsDevice;
            VertexDeclaration = vertexDeclaration;
            VertexCount = vertexCount;
            BufferUsage = bufferUsage;
        }

        public VertexBuffer(GraphicsDevice graphicsDevice, Type type, int vertexCount, BufferUsage bufferUsage)
            : this(graphicsDevice, VertexDeclaration.FromType(type), vertexCount, bufferUsage)
        {
        }

        public VertexDeclaration VertexDeclaration { get; }
        public int VertexCount { get; }
        public BufferUsage BufferUsage { get; }
        internal Array Data { get; private set; }

        public void SetData<T>(T[] data) where T : struct
        {
            SetData(data, 0, data.Length);
        }

        public void SetData<T>(T[] data, int startIndex, int elementCount) where T : struct
        {
            var copy = new T[elementCount];
            Array.Copy(data, startIndex, copy, 0, elementCount);
            Data = copy;
        }
    }

    public class IndexBuffer : GraphicsResource
    {
        public IndexBuffer(GraphicsDevice graphicsDevice, IndexElementSize indexElementSize, int indexCount, BufferUsage usage)
        {
            GraphicsDevice = graphicsDevice;
            IndexElementSize = indexElementSize;
            IndexCount = indexCount;
            BufferUsage = usage;
        }

        public IndexBuffer(GraphicsDevice graphicsDevice, Type indexType, int indexCount, BufferUsage usage)
            : this(graphicsDevice, indexType == typeof(short) ? IndexElementSize.SixteenBits : IndexElementSize.ThirtyTwoBits, indexCount, usage)
        {
        }

        public IndexElementSize IndexElementSize { get; }
        public int IndexCount { get; }
        public BufferUsage BufferUsage { get; }
        internal Array Data { get; private set; }

        public void SetData<T>(T[] data) where T : struct
        {
            SetData(data, 0, data.Length);
        }

        public void SetData<T>(T[] data, int startIndex, int elementCount) where T : struct
        {
            var copy = new T[elementCount];
            Array.Copy(data, startIndex, copy, 0, elementCount);
            Data = copy;
        }
    }
}
