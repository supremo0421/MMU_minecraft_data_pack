using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Threading;
using System.Threading.Tasks;

struct V3
{
    public double X;
    public double Y;
    public double Z;

    public V3(double x, double y, double z)
    {
        X = x; Y = y; Z = z;
    }

    public static V3 operator +(V3 a, V3 b) { return new V3(a.X + b.X, a.Y + b.Y, a.Z + b.Z); }
    public static V3 operator -(V3 a, V3 b) { return new V3(a.X - b.X, a.Y - b.Y, a.Z - b.Z); }
    public static V3 operator *(V3 a, double s) { return new V3(a.X * s, a.Y * s, a.Z * s); }
    public static double Dot(V3 a, V3 b) { return a.X * b.X + a.Y * b.Y + a.Z * b.Z; }
    public static V3 Cross(V3 a, V3 b)
    {
        return new V3(
            a.Y * b.Z - a.Z * b.Y,
            a.Z * b.X - a.X * b.Z,
            a.X * b.Y - a.Y * b.X);
    }
}

struct Triangle
{
    public V3 A;
    public V3 B;
    public V3 C;

    public Triangle(V3 a, V3 b, V3 c)
    {
        A = a; B = b; C = c;
    }
}

sealed class LocalStats
{
    public long Tests;
    public long Hits;
}

static class Program
{
    const double SatEpsilon = 1e-10;

    static int Main(string[] args)
    {
        try
        {
            if (args.Length < 2)
            {
                Console.Error.WriteLine("Usage: GlbSurfaceVoxelizer triangles.bin voxels.bin [targetLength=240] [noiseThreshold=4]");
                return 2;
            }

            string inputPath = args[0];
            string outputPath = args[1];
            int targetLength = args.Length >= 3 ? int.Parse(args[2], CultureInfo.InvariantCulture) : 240;
            int noiseThreshold = args.Length >= 4 ? int.Parse(args[3], CultureInfo.InvariantCulture) : 4;

            Triangle[] triangles = ReadTriangles(inputPath);
            if (triangles.Length == 0)
                throw new InvalidDataException("Triangle stream is empty.");

            V3 minimum;
            V3 maximum;
            GetBounds(triangles, out minimum, out maximum);
            V3 extent = maximum - minimum;
            double longest = Math.Max(extent.X, Math.Max(extent.Y, extent.Z));
            double pitch = longest / targetLength;
            int nx = Math.Max(1, (int)Math.Ceiling(extent.X / pitch));
            int ny = Math.Max(1, (int)Math.Ceiling(extent.Y / pitch));
            int nz = Math.Max(1, (int)Math.Ceiling(extent.Z / pitch));
            long cellCount64 = (long)nx * ny * nz;
            if (cellCount64 > int.MaxValue)
                throw new InvalidOperationException("Voxel grid is too large for this diagnostic implementation.");
            int cellCount = (int)cellCount64;

            int[] surface = new int[cellCount];
            long candidateTests = 0;
            long intersections = 0;
            int yz = ny * nz;

            var ranges = Partitioner.Create(0, triangles.Length, 1024);
            Parallel.ForEach(
                ranges,
                delegate { return new LocalStats(); },
                delegate(Tuple<int, int> range, ParallelLoopState state, LocalStats local)
                {
                    for (int triangleIndex = range.Item1; triangleIndex < range.Item2; triangleIndex++)
                    {
                        Triangle world = triangles[triangleIndex];
                        Triangle gridTriangle = new Triangle(
                            (world.A - minimum) * (1.0 / pitch),
                            (world.B - minimum) * (1.0 / pitch),
                            (world.C - minimum) * (1.0 / pitch));

                        double minX = Math.Min(gridTriangle.A.X, Math.Min(gridTriangle.B.X, gridTriangle.C.X));
                        double minY = Math.Min(gridTriangle.A.Y, Math.Min(gridTriangle.B.Y, gridTriangle.C.Y));
                        double minZ = Math.Min(gridTriangle.A.Z, Math.Min(gridTriangle.B.Z, gridTriangle.C.Z));
                        double maxX = Math.Max(gridTriangle.A.X, Math.Max(gridTriangle.B.X, gridTriangle.C.X));
                        double maxY = Math.Max(gridTriangle.A.Y, Math.Max(gridTriangle.B.Y, gridTriangle.C.Y));
                        double maxZ = Math.Max(gridTriangle.A.Z, Math.Max(gridTriangle.B.Z, gridTriangle.C.Z));

                        int x0 = Math.Max(0, (int)Math.Floor(minX - SatEpsilon));
                        int y0 = Math.Max(0, (int)Math.Floor(minY - SatEpsilon));
                        int z0 = Math.Max(0, (int)Math.Floor(minZ - SatEpsilon));
                        int x1 = Math.Min(nx - 1, (int)Math.Floor(maxX + SatEpsilon));
                        int y1 = Math.Min(ny - 1, (int)Math.Floor(maxY + SatEpsilon));
                        int z1 = Math.Min(nz - 1, (int)Math.Floor(maxZ + SatEpsilon));

                        for (int x = x0; x <= x1; x++)
                        for (int y = y0; y <= y1; y++)
                        for (int z = z0; z <= z1; z++)
                        {
                            local.Tests++;
                            if (!TriangleIntersectsUnitBox(gridTriangle, x, y, z))
                                continue;
                            surface[x * yz + y * nz + z] = 1;
                            local.Hits++;
                        }
                    }
                    return local;
                },
                delegate(LocalStats local)
                {
                    Interlocked.Add(ref candidateTests, local.Tests);
                    Interlocked.Add(ref intersections, local.Hits);
                });

            byte[] raw = new byte[cellCount];
            int rawCount = 0;
            for (int i = 0; i < cellCount; i++)
            {
                if (surface[i] == 0) continue;
                raw[i] = 1;
                rawCount++;
            }

            List<int> componentSizes;
            int removedComponents;
            int cleanCount;
            byte[] cleaned = RemoveTinyComponents(
                raw, nx, ny, nz, noiseThreshold,
                out componentSizes, out removedComponents, out cleanCount);

            WriteVoxelResult(
                outputPath, cleaned, nx, ny, nz, pitch, minimum, maximum,
                triangles.Length, candidateTests, intersections, rawCount, cleanCount,
                componentSizes, removedComponents, noiseThreshold);

            Console.Error.WriteLine("triangles={0:N0}", triangles.Length);
            Console.Error.WriteLine("bbox_min={0:R},{1:R},{2:R}", minimum.X, minimum.Y, minimum.Z);
            Console.Error.WriteLine("bbox_max={0:R},{1:R},{2:R}", maximum.X, maximum.Y, maximum.Z);
            Console.Error.WriteLine("pitch={0:R}", pitch);
            Console.Error.WriteLine("grid={0}x{1}x{2}", nx, ny, nz);
            Console.Error.WriteLine("candidate_tests={0:N0}", candidateTests);
            Console.Error.WriteLine("triangle_voxel_hits={0:N0}", intersections);
            Console.Error.WriteLine("raw_surface_voxels={0:N0}", rawCount);
            Console.Error.WriteLine("clean_surface_voxels={0:N0}", cleanCount);
            Console.Error.WriteLine("components={0:N0}; removed_lt_{1}={2:N0}", componentSizes.Count, noiseThreshold, removedComponents);
            return 0;
        }
        catch (Exception exception)
        {
            Console.Error.WriteLine(exception.ToString());
            return 1;
        }
    }

    static Triangle[] ReadTriangles(string path)
    {
        using (FileStream stream = File.OpenRead(path))
        using (BinaryReader reader = new BinaryReader(stream))
        {
            string magic = new string(reader.ReadChars(4));
            if (magic != "TRI1")
                throw new InvalidDataException("Unexpected triangle-stream magic.");
            long count64 = reader.ReadInt64();
            if (count64 < 0 || count64 > int.MaxValue)
                throw new InvalidDataException("Invalid triangle count.");
            Triangle[] triangles = new Triangle[(int)count64];
            for (int i = 0; i < triangles.Length; i++)
            {
                V3 a = new V3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                V3 b = new V3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                V3 c = new V3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                triangles[i] = new Triangle(a, b, c);
            }
            return triangles;
        }
    }

    static void GetBounds(Triangle[] triangles, out V3 minimum, out V3 maximum)
    {
        double minX = double.PositiveInfinity, minY = double.PositiveInfinity, minZ = double.PositiveInfinity;
        double maxX = double.NegativeInfinity, maxY = double.NegativeInfinity, maxZ = double.NegativeInfinity;
        foreach (Triangle triangle in triangles)
        {
            V3[] points = { triangle.A, triangle.B, triangle.C };
            foreach (V3 point in points)
            {
                minX = Math.Min(minX, point.X); minY = Math.Min(minY, point.Y); minZ = Math.Min(minZ, point.Z);
                maxX = Math.Max(maxX, point.X); maxY = Math.Max(maxY, point.Y); maxZ = Math.Max(maxZ, point.Z);
            }
        }
        minimum = new V3(minX, minY, minZ);
        maximum = new V3(maxX, maxY, maxZ);
    }

    static bool TriangleIntersectsUnitBox(Triangle triangle, int x, int y, int z)
    {
        V3 center = new V3(x + 0.5, y + 0.5, z + 0.5);
        V3 v0 = triangle.A - center;
        V3 v1 = triangle.B - center;
        V3 v2 = triangle.C - center;
        V3 e0 = v1 - v0;
        V3 e1 = v2 - v1;
        V3 e2 = v0 - v2;

        if (Separated(new V3(0, e0.Z, -e0.Y), v0, v1, v2)) return false;
        if (Separated(new V3(-e0.Z, 0, e0.X), v0, v1, v2)) return false;
        if (Separated(new V3(e0.Y, -e0.X, 0), v0, v1, v2)) return false;
        if (Separated(new V3(0, e1.Z, -e1.Y), v0, v1, v2)) return false;
        if (Separated(new V3(-e1.Z, 0, e1.X), v0, v1, v2)) return false;
        if (Separated(new V3(e1.Y, -e1.X, 0), v0, v1, v2)) return false;
        if (Separated(new V3(0, e2.Z, -e2.Y), v0, v1, v2)) return false;
        if (Separated(new V3(-e2.Z, 0, e2.X), v0, v1, v2)) return false;
        if (Separated(new V3(e2.Y, -e2.X, 0), v0, v1, v2)) return false;

        if (Math.Max(v0.X, Math.Max(v1.X, v2.X)) < -0.5 - SatEpsilon ||
            Math.Min(v0.X, Math.Min(v1.X, v2.X)) > 0.5 + SatEpsilon) return false;
        if (Math.Max(v0.Y, Math.Max(v1.Y, v2.Y)) < -0.5 - SatEpsilon ||
            Math.Min(v0.Y, Math.Min(v1.Y, v2.Y)) > 0.5 + SatEpsilon) return false;
        if (Math.Max(v0.Z, Math.Max(v1.Z, v2.Z)) < -0.5 - SatEpsilon ||
            Math.Min(v0.Z, Math.Min(v1.Z, v2.Z)) > 0.5 + SatEpsilon) return false;

        V3 normal = V3.Cross(e0, e1);
        if (Separated(normal, v0, v1, v2)) return false;
        return true;
    }

    static bool Separated(V3 axis, V3 v0, V3 v1, V3 v2)
    {
        double lengthSquared = V3.Dot(axis, axis);
        if (lengthSquared < 1e-24)
            return false;
        double p0 = V3.Dot(v0, axis);
        double p1 = V3.Dot(v1, axis);
        double p2 = V3.Dot(v2, axis);
        double min = Math.Min(p0, Math.Min(p1, p2));
        double max = Math.Max(p0, Math.Max(p1, p2));
        double radius = 0.5 * (Math.Abs(axis.X) + Math.Abs(axis.Y) + Math.Abs(axis.Z));
        return min > radius + SatEpsilon || max < -radius - SatEpsilon;
    }

    static byte[] RemoveTinyComponents(
        byte[] raw, int nx, int ny, int nz, int threshold,
        out List<int> componentSizes, out int removedComponents, out int cleanCount)
    {
        int total = raw.Length;
        int occupied = 0;
        for (int i = 0; i < raw.Length; i++) if (raw[i] != 0) occupied++;
        byte[] visited = new byte[total];
        byte[] clean = new byte[total];
        int[] queue = new int[Math.Max(1, occupied)];
        int yz = ny * nz;
        componentSizes = new List<int>();
        removedComponents = 0;
        cleanCount = 0;

        for (int seed = 0; seed < total; seed++)
        {
            if (raw[seed] == 0 || visited[seed] != 0) continue;
            int head = 0, tail = 0;
            queue[tail++] = seed;
            visited[seed] = 1;
            while (head < tail)
            {
                int index = queue[head++];
                int x = index / yz;
                int rem = index - x * yz;
                int y = rem / nz;
                int z = rem - y * nz;
                for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                for (int dz = -1; dz <= 1; dz++)
                {
                    if (dx == 0 && dy == 0 && dz == 0) continue;
                    int xx = x + dx, yy = y + dy, zz = z + dz;
                    if (xx < 0 || xx >= nx || yy < 0 || yy >= ny || zz < 0 || zz >= nz) continue;
                    int neighbor = xx * yz + yy * nz + zz;
                    if (raw[neighbor] == 0 || visited[neighbor] != 0) continue;
                    visited[neighbor] = 1;
                    queue[tail++] = neighbor;
                }
            }
            componentSizes.Add(tail);
            if (tail < threshold)
            {
                removedComponents++;
                continue;
            }
            for (int i = 0; i < tail; i++) clean[queue[i]] = 1;
            cleanCount += tail;
        }
        componentSizes.Sort(delegate(int a, int b) { return b.CompareTo(a); });
        return clean;
    }

    static void WriteVoxelResult(
        string path, byte[] grid, int nx, int ny, int nz, double pitch, V3 minimum, V3 maximum,
        int triangleCount, long candidateTests, long intersections, int rawCount, int cleanCount,
        List<int> componentSizes, int removedComponents, int noiseThreshold)
    {
        Stream output = path == "-" ? Console.OpenStandardOutput() : (Stream)File.Create(path);
        using (output)
        using (BinaryWriter writer = new BinaryWriter(output))
        {
            writer.Write(new char[] { 'S', 'V', 'X', '1' });
            writer.Write(nx); writer.Write(ny); writer.Write(nz);
            writer.Write(pitch);
            writer.Write(minimum.X); writer.Write(minimum.Y); writer.Write(minimum.Z);
            writer.Write(maximum.X); writer.Write(maximum.Y); writer.Write(maximum.Z);
            writer.Write(triangleCount);
            writer.Write(candidateTests);
            writer.Write(intersections);
            writer.Write(rawCount);
            writer.Write(cleanCount);
            writer.Write(componentSizes.Count);
            writer.Write(removedComponents);
            writer.Write(noiseThreshold);
            int savedSizes = Math.Min(64, componentSizes.Count);
            writer.Write(savedSizes);
            for (int i = 0; i < savedSizes; i++) writer.Write(componentSizes[i]);
            writer.Write(grid);
        }
    }
}
