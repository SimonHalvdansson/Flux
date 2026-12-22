package io.github.simonhalvdansson.flux

// Per-vertex material codes match tools/model_layers.py. Positions are metres
// in the original set. All geometry shares the same view and depth buffer.
internal const val MODEL_VERTEX = """
layout(location=0) in vec3 point;
layout(location=1) in vec2 chart;
layout(location=2) in float material;
uniform vec3 bounds;
uniform vec3 origin;
uniform vec3 eye;
uniform vec4 axes;
uniform vec4 crop;
uniform vec4 reference;
uniform vec3 lens;
uniform float clockTime;
uniform vec3 vehicle;
uniform vec3 exhaust;
uniform float inverseSky;
uniform float weights[5];
out vec3 uvq;
out vec3 world;
flat out int tag;

void main() {
    tag = int(material+.5);
    if ((tag==272 || tag==273) && weights[0]+weights[1]+weights[2]<=0.) {
        // Keep the daytime draw free of translucent lamp overdraw.
        gl_Position = vec4(0.,0.,-2.,1.);
        return;
    }
    if (tag>=512) tag = 259;
    world = origin+point*bounds;
    vec3 ray = world-reference.xyz;
    float depth = dot(ray.yz,vec2(lens.x,-lens.y));
    // The panels, ground and water have continuous UVs on their own
    // surfaces, with buildings, actors and vegetation excluded.
    float q = (tag==256 || (tag>=259 && tag<=263) || tag==266 || tag==268) ? depth : 1.;
    uvq = vec3(chart*q,q);
    if (tag==259) {
        // Advect the baked reflection around its bank or turbine base.
        world.x += (eye.x-reference.x)*max(0.,material-512.)/255.;
    } else if (tag==269) {
        // Articulated wave converters follow a shared travelling swell.
        world.z += .065*sin(clockTime*1.58 + world.y*.24 + world.x*.29);
    } else if (tag==257) {
        world += vehicle;
    } else if (tag>=128 && tag<=255) {
        float freeEnd = (material-128.)/127.;
        float wave = 5.4*clockTime-6.7*freeEnd+.51*world.z;
        world.y += .24*freeEnd*sin(wave);
        world.z += .105*freeEnd*sin(1.21*wave);
    } else if ((tag>0 && tag<128) || tag==263) {
        float breeze = tag==263 ? .32 : material/124.;
        float wind = 1.6*clockTime + world.y*.53 + world.z*.42;
        world.x += breeze*(.13*sin(wind)+.035*sin(2.8*wind+world.x));
        world.z += breeze*.044*sin(3.4*wind);
    } else if (tag==264) {
        float height = max(0.,world.z-exhaust.z);
        float drift = min(height*.12,.53);
        world.x += drift*sin(world.z*1.26-1.68*clockTime);
        world.z += drift*.48*sin(world.x+.96*clockTime);
    }
    vec3 d = world-eye;
    vec2 horizontal = mat2(axes.x,-axes.y,axes.y,axes.x)*d.xy;
    vec2 vertical = mat2(axes.z,axes.w,-axes.w,axes.z)*vec2(horizontal.y,d.z);
    float z = vertical.x;
    vec2 p = vec2(horizontal.x,vertical.y)*reference.w;
    gl_Position = vec4(p*crop.xy+crop.zw*z, tag==265 ? z : z-2.*lens.z, z);
    if (tag==259 && inverseSky>0.) {
        // Open sea. Trace the new sightline out to the original
        // sky plane. The streak follows the sun horizontally while its
        // crests stay attached to the waves. Reuse the world varying.
        tag = 270;
        vec3 shift = (eye-reference.xyz)*inverseSky;
        vec2 axis = vec2(lens.x,-lens.y);
        float along = dot(d.yz,axis);
        float u = d.x*(1.-dot(shift.yz,axis))+shift.x*along;
        world = vec3(u*reference.w, dot(ray.yz,lens.yx)*reference.w, along);
    }
}
"""

// The dam in scene_hydro.py is scaled about the river at -1.62 m.
internal const val SPILLWAY_LIP = -1.62f + (5.26f + 1.62f) * .715f
internal const val SPILLWAY_DROP = 7.16f * .715f

internal const val MODEL_FRAGMENT = """
uniform sampler2D nightMap;
uniform sampler2D duskMap;
uniform sampler2D dawnMap;
uniform sampler2D eveningMap;
uniform sampler2D dayMap;
uniform highp sampler2D alphaMap;
uniform float weights[5];
uniform vec4 textureScale;
uniform vec4 crop;
uniform vec2 screen;
uniform float clockTime;
uniform vec2 sun;
uniform vec3 exhaust;
uniform vec4 glow;
uniform bool curtainWall;
in vec3 uvq;
in vec3 world;
flat in int tag;
out vec4 color;

vec3 radiance(vec2 at) {
    vec3 rgb = vec3(0.);
    if (weights[0]>0.) rgb += texture(nightMap,at).rgb*weights[0];
    if (weights[1]>0.) rgb += texture(duskMap,at).rgb*weights[1];
    if (weights[2]>0.) rgb += texture(dawnMap,at).rgb*weights[2];
    if (weights[3]>0.) rgb += texture(eveningMap,at).rgb*weights[3];
    if (weights[4]>0.) rgb += texture(dayMap,at).rgb*weights[4];
    return rgb;
}

float eddy(vec2 p) {
    return .5+.25*sin(p.x*1.84+1.3*sin(p.y))+.25*sin(p.y*2.31+.81*cos(p.x));
}

void main() {
    vec2 at = uvq.xy/uvq.z;
    vec2 p = (gl_FragCoord.xy*screen-1.-crop.zw)/crop.xy;
    float t = clockTime;
    float dark = sun.x;
    vec3 reflection = vec3(0.);
    float shine = 0.;
    float alpha = 1.;
    float spray = 0.;
    if (tag==272 || tag==273) {
        // Small depth-tested halos. Preserve the contrast of adjacent masonry.
        vec2 offset = at-.5;
        float r2 = 4.*dot(offset,offset);
        float halo = 1.-smoothstep(0.,1.,r2);
        float strength = weights[0]+.58*weights[1]+.15*weights[2];
        float amount = halo*strength*(tag==273 ? .35 : .189)/(1.+11.*r2);
        color = vec4(vec3(1.,.60,.27)*amount,amount*.15);
        return;
    }
    if (tag==258) {
        // Individually placed, depth-tested Eiffel Tower lights.
        float beat = sin(2.14*t+dot(world.xz,vec2(12.8,7.1)))
                     +.68*sin(3.41*t+dot(world.xz,vec2(-8.8,14.9)));
        float light = smoothstep(.83,1.56,beat)*smoothstep(.18,.84,dark);
        light *= 1.-smoothstep(.04,.5,length(at-.5));
        color = vec4(.91,.94,1.,1.)*light;
        return;
    }
    if (tag==267) {
        // Low-iron panes have a front and a back. The lit rooms and
        // machinery are independent meshes behind both surfaces.
        alpha = .167;
    } else if (tag==259 || tag==270) {
        // Two crossing swells. Keep the contact with a mooring, pier or
        // stone bank fixed while the reflected light breaks up underneath.
        vec2 v = at/textureScale.xy*.027;
        float swell = sin(dot(v,vec2(.89,3.7))-.91*t);
        float lee = sin(dot(v,vec2(1.36,-2.19))+.76*t+.81*swell);
        float wave = .63*sin(1.7*v.x+24.1*v.y-2.06*t+2.1*lee)
                   + .37*sin(-3.41*v.x+38.3*v.y+2.45*t+1.7*swell);
        vec2 ripple = vec2(1.18*lee,1.91*wave+.68*swell);
        at += textureScale.xy*ripple;
        if (tag==270 && weights[0]<1.) {
            // The extra light fits beside the sky, in the same atlas.
            // See pack_sun in tools/offshore_surface.py.
            vec2 pos = vec2(world.x/world.z,world.y/uvq.z);
            vec2 uv = (vec2(14.65,6.)+vec2(pos.x,-pos.y))/vec2(14.,35.);
            if (uv.x>0. && uv.x<1. && uv.y>0. && uv.y<1.) {
                vec2 pixel = (uv-1.)*vec2(600.,744.)-4.+ripple*vec2(1.2,.56);
                reflection = radiance(1.+pixel*textureScale.xy);
            }
        }
        shine = (.017*wave+.037*smoothstep(.55,.98,wave))*(1.-.72*dark);
    } else if (tag==260 || tag==261) {
        float fall = sqrt(clamp(($SPILLWAY_LIP-world.z)/$SPILLWAY_DROP,0.,1.));
        vec2 stream = vec2(world.x*10.4,(fall-.78*t)*8.);
        float streak = eddy(stream);
        float air = eddy(stream*vec2(2.1,2.9)+streak*1.63);
        if (tag==260) {
            float curtain = smoothstep(0.,.18,fall)*(1.-smoothstep(.94,1.,fall));
            spray = (.03+.18*air+.15*streak)*(.4+.6*fall)*curtain;
            at += textureScale.xy*vec2(air-.5,streak-.5)*vec2(2.,5.)*curtain;
        } else {
            spray = .025+.15*eddy(world.xy*vec2(4.1,6.)-vec2(.7*t,t*3.9));
        }
    } else if (tag==262) {
        float gust = sin(world.x*.63+.87*t)*sin(world.y*.9-1.7*t);
        at.x += .29*textureScale.x*gust;
    } else if (tag==263 || tag==264 || tag==266) {
        if (tag==264) {
            vec2 phase = world.xz*1.6-exhaust.xy*t;
            float roll = eddy(phase);
            float wisps = eddy(phase*2.14+roll-vec2(.28,.11)*t);
            float lift = smoothstep(0.,1.1,world.z-exhaust.z);
            at += vec2(roll-.5,wisps-.5)*textureScale.xy*5.*lift;
        }
        alpha = texture(alphaMap,vec2(at.x,1.+(at.y-1.)*textureScale.z)).r;
        // This pass blends premultiplied colour without writing depth.
        // Returning transparent black keeps the shared shader eligible
        // for early depth rejection on the opaque pass.
        if (alpha<.003) {
            color = vec4(0.);
            return;
        }
    }
    vec3 rgb = radiance(at);
    if (tag==270) rgb += (1.-rgb)*reflection;
    if (tag==265) {
        float cool = (1.-smoothstep(.02,.295,.5-p.y*textureScale.w))*(1.-smoothstep(.18,.85,dark));
        rgb *= mix(vec3(1.),vec3(.85,.936,1.045),cool);
        float noise = fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
        rgb += (noise-.5)*.012;
    } else if (tag==256 || tag==267) {
        if (curtainWall && tag==267) {
            // Oslo's sloping façade reflects more sky at the top. Keep
            // the oak galleries visible as their lights come on inside.
            float height = clamp((world.z-.3)/6.2,0.,1.);
            alpha = (.30+.50*height)*(1.-.68*weights[0]-.56*weights[1]);
            vec3 evening = mix(vec3(.4,.117,.172),vec3(.06,.17,.27),smoothstep(3.7,5.45,world.z));
            vec3 light = vec3(.21,.535,.62)*weights[4] + evening*weights[3]
                       + vec3(.14,.18,.26)*weights[2] + vec3(.45,.097,.032)*(weights[1]+weights[0]);
            rgb += (1.-rgb)*light;
        }
        float glint = 1.-smoothstep(0.,.096,abs(p.x/21.-.42*p.y/44.7-.04-.46*sun.y));
        rgb += vec3(.053,.061,.069)*glint*(1.-dark);
    }
    if (glow.w>0.) {
        vec2 q = (p-glow.xy)/glow.z;
        if (glow.w<1.5) {
            float beam = pow(max(0.,cos(t*.86)),14.);
            rgb += vec3(.48,.24,.062)*beam*exp(-length(q)*1.34)*(.37+dark);
        } else {
            if (tag==265) {
                // The atmosphere behind the receiver has a broad halo.
                // Its centre follows the receiver, even across the ridge.
                // Match the five Cycles skies with and without the emitter.
                vec3 halo = weights[1]*vec3(.013,.011,.005)
                          + weights[2]*vec3(.035,.051,.047)
                          + weights[3]*vec3(.118,.183,.177)
                          + weights[4]*vec3(.106,.075,.035);
                float r = length(p-glow.xy);
                float sky = mix(.18,1.,smoothstep(.735,.858,rgb.r));
                float falloff = mix(.55,.285,weights[3]);
                rgb += halo*sky/(1.+falloff*r*r*r);
            }
            float heat = (1.-smoothstep(0.,.50,dark))*(1.-smoothstep(.65,2.,length(q*vec2(1.,.81))));
            float wave = eddy(q*vec2(3.,6.)-vec2(.24,2.7)*t)-.5;
            rgb += vec3(1.,.61,.25)*(.032+.014*sin(1.18*t)+.024*wave)*heat;
            float marker = exp(-length(q-vec2(0.,1.684))*14.);
            rgb += vec3(.85,.11,.025)*marker*smoothstep(.54,.96,cos(3.72*t))*dark;
        }
    }
    if (spray>0.) rgb = mix(rgb,mix(vec3(.87,.946,.97),vec3(.28,.39,.58),dark),spray);
    color = vec4(rgb+shine,1.)*alpha;
}
"""
