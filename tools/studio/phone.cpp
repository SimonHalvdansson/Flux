// Draws a packed model as the phone does: textures between four texels, and leaves, steam and glass blended over what
// stands behind them. phone.py compiles this file when it is first needed.
//
// Halos and lamps are left out. The glass of the opera house in Oslo has a colour of its own, as in ModelShaders.kt:
// only for that scene phone.py passes the height of every corner.
#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;

struct Corner { float x, y, z, q, u, v, tag; };
struct Sun { float across, height, along; };

enum { LAMP = 258, LEAVES = 263, STEAM = 264, SKY = 265, PAVING = 266, GLAZING = 267, HALO = 272, BRIGHT_HALO = 273 };

inline float edge(Corner a, Corner b, float x, float y) { return (b.x-a.x)*(y-a.y)-(b.y-a.y)*(x-a.x); }

extern "C" void draw(int w, int h, int tw, int th, int alphaTop, const uint8_t* tex, const uint8_t* mask, const Corner* corners,
                     const unsigned* ids, int count, int solid, uint8_t* out, float* depth, uint16_t* kind, int* face,
                     const float* heights, const Sun* sunlight, int phase) {
    for (int i = 0; i < count; i += 3) {
        Corner a = corners[ids[i]], b = corners[ids[i+1]], c = corners[ids[i+2]];
        const int tag = c.tag;
        if (tag == HALO || tag == BRIGHT_HALO || tag == LAMP || a.z <= 0.f || b.z <= 0.f || c.z <= 0.f) continue;
        int x1 = max(0, (int)ceil(min({a.x, b.x, c.x})-.5f)), x2 = min(w-1, (int)floor(max({a.x, b.x, c.x})-.5f));
        int y1 = max(0, (int)ceil(min({a.y, b.y, c.y})-.5f)), y2 = min(h-1, (int)floor(max({a.y, b.y, c.y})-.5f));
        if (x2 < x1 || y2 < y1) continue;
        float area = edge(a, b, c.x, c.y);
        if (abs(area) < 1.e-7f) continue;
        float inv = 1.f/area;
        for (int y = y1; y <= y2; y++) for (int x = x1; x <= x2; x++) {
            float x0 = x+.5f, y0 = y+.5f;
            float l = edge(b, c, x0, y0)*inv, m = edge(c, a, x0, y0)*inv, n = 1.f-l-m;
            if (min({l, m, n}) < -.00001f) continue;
            int pos = y*w+x;
            // The sky stands behind everything.
            float z = tag == SKY ? 1.e-6f : a.z*l+b.z*m+c.z*n;
            if (z < depth[pos]) continue;
            float r = 1.f/(a.q*l+b.q*m+c.q*n);
            float u = clamp(r*(a.u*l+b.u*m+c.u*n)-.5f, 0.f, tw-1.0003f);
            float v = clamp(r*(a.v*l+b.v*m+c.v*n)-.5f, 0.f, th-1.0003f);
            int ix = u, iy = v;
            u -= ix; v -= iy;
            int t = iy*tw+ix;
            float ul = (1-u)*(1-v), ur = u*(1-v), ll = (1-u)*v, lr = u*v;
            float opacity = 1, tint[3] = {};
            if (i < solid) depth[pos] = z;
            else if (tag == GLAZING) opacity = .167f;
            else if (tag == LEAVES || tag == STEAM || tag == PAVING) {
                int k = t-tw*alphaTop;
                if (k < 0) continue;
                opacity = (mask[k]*ul+mask[k+1]*ur+mask[k+tw]*ll+mask[k+tw+1]*lr)/255.f;
            }
            if (heights && tag == GLAZING) {
                float height = (heights[ids[i]]*a.z*l+heights[ids[i+1]]*b.z*m+heights[ids[i+2]]*c.z*n)/z;
                float level = clamp((height-.3f)/6.2f, 0.f, 1.f);
                opacity = (.30f+.50f*level)*(phase == 0 ? .32f : phase == 1 ? .44f : 1.f);
                float t = clamp((height-3.7f)/1.75f, 0.f, 1.f);
                t = t*t*(3-2*t);
                const float colour[5][3] = {{.45f, .097f, .032f}, {.45f, .097f, .032f}, {.14f, .18f, .26f},
                                            {.4f-.34f*t, .117f+.053f*t, .172f+.098f*t}, {.21f, .535f, .62f}};
                for (int k = 0; k < 3; k++) tint[k] = colour[phase][k];
            }
            if (sunlight && (tag == 259 || tag >= 512)) {
                // The bottom right corner of the atlas, as in pack_sun.
                const Sun &p = sunlight[ids[i]], &q = sunlight[ids[i+1]], &s = sunlight[ids[i+2]];
                float along = p.along*l+q.along*m+s.along*n;
                float sx = (14.65f+(p.across*l+q.across*m+s.across*n)/along)/14.f;
                float sy = (6.f-(p.height*l+q.height*m+s.height*n)*r)/35.f;
                if (sx > 0 && sx < 1 && sy > 0 && sy < 1) {
                    float tx = tw-604.5f+600*sx, ty = th-748.5f+744*sy;
                    int offset = int(ty)*tw+int(tx);
                    tx -= int(tx); ty -= int(ty);
                    for (int k = 0; k < 3; k++) {
                        const auto v = tex+3*offset+k;
                        tint[k] = ((v[0]*(1-tx)+v[3]*tx)*(1-ty)+(v[3*tw]*(1-tx)+v[3*tw+3]*tx)*ty)/255.f;
                    }
                }
            }
            for (int k = 0; k < 3; k++) {
                auto p = tex+3*t+k;
                int at = 3*pos+k;
                float c = p[0]*ul+p[3]*ur+p[3*tw]*ll+p[3*tw+3]*lr;
                c += (255.f-c)*tint[k];
                out[at] = lround(opacity*c+(1.f-opacity)*out[at]);
            }
            if (opacity > .5f) { kind[pos] = tag; face[pos] = i/3; }
        }
    }
}
