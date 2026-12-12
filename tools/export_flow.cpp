// Bake the exact cinema fountain at each exposure's opening time.
// Run from the repository root with stdout redirected to a binary file:
//   g++ -std=c++20 -O3 -march=native -ffast-math -fopenmp -I.deps/usr/include -iquote cinema -iquote renderer tools/export_flow.cpp -l:libembree4.so.4 -o /tmp/export_flow
//   /tmp/export_flow > /tmp/lacuna-flow-cinema.bin
//
// Layout, little endian: uint32 vertexCount and triangleCount, three uint32
// vertex indices per triangle, then 960 dense arrays of xyz float32 positions.
#include "world.h"
#include <bit>
#include <map>
#include <stdexcept>

static_assert(std::endian::native == std::endian::little);
static_assert(sizeof(V) == 12 && sizeof(float) == 4);

namespace {
using Key = array<uint32_t, 3>;

// Exact position sharing, including the two encodings of zero. Test the bits
// directly so invalid coordinates are rejected even under -ffast-math.
Key keyOf(V point) {
    auto key = bit_cast<Key>(point);
    for (auto& bits : key) {
        if ((bits & 0x7f800000u) == 0x7f800000u)
            throw runtime_error("Non-finite water position");
        if ((bits & 0x7fffffffu) == 0) bits = 0;
    }
    return key;
}

void writeBytes(const void* data, size_t size) {
    if (!cout.write(static_cast<const char*>(data), size))
        throw runtime_error("Error writing flow stream");
}
}

int main() try {
    ifstream source("out/fountain.tri", ios::binary | ios::ate);
    if (!source) throw runtime_error("Missing out/fountain.tri");
    const auto bytes = static_cast<streamoff>(source.tellg());
    if (bytes <= 0 || bytes % sizeof(Face))
        throw runtime_error("Invalid fountain geometry size");
    clockID = 0;
    auto& faces = parts.emplace_back().faces;
    faces.resize(bytes / sizeof(Face));
    source.seekg(0);
    if (!source.read(reinterpret_cast<char*>(faces.data()), bytes))
        throw runtime_error("Incomplete fountain geometry");
    initFlows();

    vector<uint32_t> waterFaces;
    for (uint32_t i = 0; i < faces.size(); ++i)
        if (faces[i].kind == water) waterFaces.push_back(i);
    const uint32_t triangleCount = waterFaces.size();
    if (triangleCount != flow::poolSize + 6 * flow::jetSize)
        throw runtime_error("Unexpected fountain water face count");

    // The cinema mesh is deformed in place by primitive number. Keep an
    // immutable index map from the first animated frame, not the rest mesh,
    // where the spare filament triangles have not yet become droplets.
    vector<V> corners(faces.size() * 3);
    animateFlows(corners.data(), 0.f);
    map<Key, uint32_t> ids;
    vector<uint32_t> representatives, indices;
    indices.reserve(triangleCount * 3);
    for (auto face : waterFaces) {
        for (auto c = 3 * face; c < 3 * face + 3; ++c) {
            auto [it, fresh] = ids.emplace(keyOf(corners[c]), ids.size());
            if (fresh) representatives.push_back(c);
            indices.push_back(it->second);
        }
    }

    const uint32_t vertexCount = representatives.size();
    writeBytes(&vertexCount, sizeof(vertexCount));
    writeBytes(&triangleCount, sizeof(triangleCount));
    writeBytes(indices.data(), indices.size() * sizeof(uint32_t));
    vector<V> points(vertexCount);
    for (int frame = 0; frame < 960; ++frame) {
        if (frame) animateFlows(corners.data(), frame / 24.f);
        for (uint32_t i = 0; i < vertexCount; ++i)
            points[i] = corners[representatives[i]];
        for (uint32_t i = 0; i < triangleCount; ++i) {
            const V* p = &corners[3 * waterFaces[i]];
            for (int j = 0; j < 3; ++j) {
                if (keyOf(p[j]) != keyOf(points[indices[3*i+j]]))
                    throw runtime_error("Weld separated at frame " + to_string(frame));
            }
            if (!(len2(cross(p[1] - p[0], p[2] - p[0])) > 0.f))
                throw runtime_error("Collapsed water triangle at frame " + to_string(frame));
        }
        writeBytes(points.data(), points.size() * sizeof(V));
    }
    if (!cout.flush()) throw runtime_error("Could not flush flow stream");
    cerr << "Verified " << vertexCount << " vertices, " << triangleCount
         << " faces across 960 frames.\n";
    return 0;
} catch (const exception& e) {
    cerr << "Flow export failed: " << e.what() << '\n';
    return 1;
}
