package io.github.simonhalvdansson.flux

// Project the FLX4 rays from a slightly translated eye. Preserve the original
// screen UVs for Cycles lighting, shoreline registration and wind response.
internal const val HILL_VERTEX =
    """
layout(location=0) in vec4 vertex;
uniform vec4 crop;
uniform vec2 extent;
uniform float focal;
uniform vec2 divisions;
uniform vec4 vehicleFrame;
uniform float vehicleDepth;
out vec2 worldUv;
uniform vec3 motion;
uniform int passId;
uniform vec3 flow;
uniform vec2 vent;
uniform vec4 mooringView; // Pitch cosine/sine and eye position on the sea plane
out vec2 uv;
out float material;
out float gust;
out float flight;
void main() {
    material = vertex.w;
    flight = 0.;
    gust = 0.;
    vec3 p;
    float depth;
    if (passId == 1) {
        // A single strip for the train or bus. The CPU
        // projects the contact point before scaling the reference rectangle.
        uv = vec2(float(gl_VertexID & 1), float(gl_VertexID >> 1));
        p.xy = vehicleFrame.xy + uv*vehicleFrame.zw*vec2(1.,-1.);
        depth = vehicleDepth;
    } else {
        uv = vertex.xy/divisions;
        p.xy = (uv-.5)*extent*vec2(1.,-1.);
        depth = vertex.z > 0. ? vertex.z*.02 : 500.;
    }
    worldUv = .5 + p.xy / vec2(21.009,-44.7);
    // At the reference eye these rays land exactly on the baked texels.
    // Depth controls parallax relative to the sky. Bound the displacement
    // at silhouettes and keep the outside edge covered on the widest lens.
    vec2 margin = .5*extent - abs(p.xy);
    float edge = smoothstep(0.,.65,min(margin.x,margin.y));
    p.z = clamp(12.*(focal/depth - focal/500.),0.,24.)*edge;
    // The transparent foreground can contain both vegetation and steam.
    // The two cooling towers have different rim heights. Keep both rims
    // still and let the exhaust spread progressively as it rises.
    float windMask = 1.;
    if (passId == 2 && flow.z > 0.) {
        float rim = mix(vent.x,vent.y,smoothstep(-5.6,-4.,p.x));
        float rise = p.y-rim;
        windMask = smoothstep(.0,.7,-rise);
        flight = smoothstep(.0,flow.z,rise);
    }
    if (passId == 2 && mooringView.x > 0.) {
        // Reconstruct the mooring position from the reference ray. The
        // foreground here is articulated floats, so use the model's swell.
        vec2 ray = p.xy * (depth/focal);
        vec2 berth = mooringView.zw + vec2(ray.x, dot(vec2(depth,ray.y),mooringView.xy));
        float swell = sin(motion.x*1.58 + dot(berth,vec2(.29,.24)));
        p.y += edge*.065*swell*focal/depth;
    } else if (passId == 2 && windMask > 0.) {
        float t = motion.x;
        float crown = 1. - smoothstep(.25,.50,uv.y);
        float closeUp = smoothstep(.60,.94,uv.y);
        // Adjacent leaves can belong to trees tens of metres apart. Keep
        // gusts coherent across that depth jump so the cutout won't fold.
        float phase = .51*p.x + .012*depth;
        float wind = .59*sin(1.48*t - phase) + .30*sin(2.37*t - phase*1.9 + p.y*.37)
                   + .11*sin(4.31*t - phase*3.2);
        float ripple = sin(t*2.7 - p.x*3.1 + p.y*1.7 + p.z*.4);
        float exposure = smoothstep(.2,1.23,focal/depth);
        float flex = edge*windMask*(.087*crown + .012 + .067*closeUp)*(.17+.83*exposure);
        p.x += flex * (wind + ripple*(.11+.20*closeUp));
        p.z += flex * .45 * sin(t*2.2-phase);
        p.y -= flex * (.29*wind*wind + .055*ripple);
        gust = windMask * wind * (.018 + .06*closeUp);
    }
    if (passId == 2 && extent.x < 30.) uv.y = (uv.y-.22)/.78;
    // Divide before interpolation to keep the light maps continuous across
    // the large depth jump from a chimney or mast to the distant sky.
    p.xy += motion.yz * p.z;
    gl_Position = vec4(p.xy / vec2(10.5045,22.35) * crop.xy + crop.zw, -p.z/40., 1.);
}
"""

internal const val HILL_FRAGMENT =
    """
uniform vec3 motion;
uniform vec2 beacon;
uniform bool hydro;
uniform vec2 receiver;
uniform bool cityView;
uniform bool towerLights;
uniform vec2 extent;
uniform int passId;
uniform vec3 flow;
uniform sampler2D first;
uniform sampler2D second;
uniform sampler2D third;
uniform sampler2D fourth;
uniform sampler2D fifth;
uniform float weights[5];
uniform vec3 sun;
in vec2 uv;
in float gust;
in float flight;
in vec2 worldUv;
uniform bool hasShore;
uniform sampler2D motionMap;
in float material;
out vec4 color;
// Short capillary ripples ride on a cross swell. Work in camera metres so
// the wavelength stays fixed when changing aspect or camera orientation.
vec3 surfaceMotion(vec2 p, float t) {
    float swell = sin(dot(p,vec2(.89,3.7))-.91*t);
    float lee = sin(dot(p,vec2(1.36,-2.19))+.76*t+.81*swell);
    float crosswind = sin(2.48*p.x+8.7*p.y-1.82*t+lee);
    float a = sin(1.7*p.x+24.1*p.y-2.06*t+2.1*lee+.74*crosswind);
    float b = sin(-3.41*p.x+38.3*p.y+2.45*t+1.7*swell+crosswind);
    float wave = .48*a+.32*b+.2*crosswind;
    float strength = (.87+.18*lee)*(1.-.58*smoothstep(-2.,4.,p.y));
    float sparkle = smoothstep(.55,.98,wave);
    // Longer swells carry the reflected lights, fine ripples catch the sun.
    return strength*vec3(.024*(lee+crosswind), .033*wave+.016*swell, .017*wave+.037*sparkle);
}
// Smoothed value noise for the waterfall and steam. Warping the second octave with
// the first breaks up the long streamlines as they approach the impact pool.
float hash(vec2 cell) {
    vec3 p = fract(vec3(cell.xyx)*vec3(.1031,.1030,.0973));
    p += dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float eddy(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f *= f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
void main() {
    vec2 sampleAt = uv;
    float spray = 0.;
    float glimmer = 0.;
    vec3 signal = vec3(0.);
    float brightness = gust;
    if (passId == 2 && flight > 0.) {
        // Advect two scales of turbulence up and downwind. Smaller plumes
        // have shorter eddies and less lateral travel.
        vec2 p = (worldUv-.5)*vec2(21.009,-44.7);
        float scale = min(1., .32 + .09*flow.z);
        vec2 phase = p*(.72/scale) - flow.xy*motion.x;
        float roll = eddy(phase);
        float wisps = eddy(phase*2.14 + roll - vec2(.28,.11)*motion.x);
        vec2 displacement = vec2(roll+.48*wisps-.74, .76*wisps-.38);
        // Billows rise from the outlet and travel with the wind. Use a
        // broad wave for the trailing edge so coal smoke visibly unrolls.
        float drift = sin(2.06*motion.x + p.x*1.46 - p.y*.83);
        vec2 billow = displacement * scale + vec2(.10*drift,.125*drift);
        sampleAt += billow * flight / vec2(extent.x,extent.x<30. ? -extent.y*.78 : -extent.y);
        brightness += flight*(wisps-.45)*.16;
    } else if (passId == 0 && (cityView || (hasShore && worldUv.y > .28))) {
        // One camera hit controls both the water and the wind. The free end
        // of a flag picks up faster, shorter waves than tree crowns and flowers.
        vec3 response = texture(motionMap,uv).rgb;
        if (towerLights && response.b > 0. && sun.y > .18) {
            // Two slow pulses drift in and out of phase at the lit rivets.
            vec2 p = (uv-.5)*extent;
            float beat = sin(2.14*motion.x + dot(p,vec2(12.8,7.1)))
                        + .68*sin(3.41*motion.x + dot(p,vec2(-8.8,14.9)));
            signal = vec3(.91,.94,1.)*response.b*smoothstep(.83,1.56,beat)*smoothstep(.18,.84,sun.y);
        }
        float sway = cityView ? response.g : 0.;
        if (sway > 0.) {
            vec2 p = (worldUv-.5)*vec2(21.009,-44.7);
            float phase = .65*p.x+.32*p.y;
            float bend = .72*sin(1.63*motion.x-phase)+.28*sin(3.17*motion.x-2.3*phase+.51*p.y);
            float flutter = sin(5.76*p.x-.68*p.y-5.18*motion.x+.91*bend);
            float cloth = smoothstep(.48,.84,sway);
            vec2 leaves = vec2(.074*bend+.012*flutter,-.023*bend*bend);
            vec2 fabric = vec2(-.024*bend,.069*flutter+.022*bend);
            sampleAt -= mix(leaves,fabric,cloth)*sway*vec2(1.,-1.)/extent;
        } else if (response.r > .61) {
            float wet = smoothstep(.61,.97,response.r);
            vec3 shift = surfaceMotion((uv-.5)*extent*vec2(1.,-1.),motion.x);
            vec2 offset = shift.xy*vec2(1.,-1.)/extent;
            wet *= smoothstep(.61,.97,texture(motionMap,uv+offset).r);
            sampleAt += offset*wet;
            glimmer = wet*shift.z;
        } else if (hydro && response.r > .0) {
            // The nearest hit distinguishes the accelerating sheet from the
            // pool. Bilinear sampling alone would also select the riverbank.
            ivec2 cell = ivec2(uv*vec2(textureSize(motionMap,0)));
            vec2 nearest = texelFetch(motionMap,cell,0).rg;
            float inside = nearest.r > 0. && nearest.r < .5 ? smoothstep(.028,.42,response.r) : 0.;
            if (nearest.g > .998) {
                float froth = eddy(uv*vec2(112.,352.)-vec2(0.,motion.x*3.9));
                spray = .04+.18*froth;
                sampleAt.y += .0025*(froth-.5);
            } else {
                float fall = clamp((response.g*255.-1.)/253.,0.,1.);
                vec2 stream = vec2(uv.x*181., (fall-motion.x*.78)*6.2);
                float streak = eddy(stream);
                float air = eddy(stream*vec2(2.1,2.9)+streak*1.63);
                float foam = smoothstep(.21,1.,fall);
                float jet = smoothstep(.5,.93,air*.57+streak*.61);
                float curtain = smoothstep(0.,.18,fall)*(1.-smoothstep(.94,1.,fall));
                spray = (.024 + .13*air + .22*jet) * (.43+.57*foam)*curtain;
                sampleAt += vec2(air-.5,streak-.5)*vec2(.0039,.010)*(.36+foam)*curtain;
            }
            spray *= inside;
            sampleAt = mix(uv,sampleAt,inside);
        }
    }
    // Refract the air next to the hot absorber. Limit the refraction to
    // daylight and pulse the small aviation light on the mast after sunset.
    if (receiver.y > 0. && passId != 2) {
        vec2 q = ((worldUv-.5)*vec2(21.009,-44.7)-vec2(0.,receiver.x))/receiver.y;
        if (abs(q.x)<2. && abs(q.y-.5)<2.5) {
            float heat = (1.-smoothstep(0.,.50,sun.y))
                       * (1.-smoothstep(.65,2.,length(q*vec2(1.,.81))));
            float wave = eddy(q*vec2(3.,6.)-vec2(.24,2.7)*motion.x)-.5;
            sampleAt.x += .036*wave*heat*receiver.y/extent.x;
            signal = vec3(1.,.61,.25)*(.032+.014*sin(1.18*motion.x)+.024*wave)*heat;
            float blink = smoothstep(.54,.96,cos(3.72*motion.x));
            float marker = exp(-length(q-vec2(0.,1.684))*14.);
            signal += vec3(.85,.11,.025)*marker*blink*sun.y;
        }
    }
    color = vec4(0.);
    if (weights[0] > .0) color += weights[0]*texture(first, sampleAt);
    if (weights[1] > .0) color += weights[1]*texture(second, sampleAt);
    if (weights[2] > .0) color += weights[2]*texture(third, sampleAt);
    if (weights[3] > .0) color += weights[3]*texture(fourth, sampleAt);
    if (weights[4] > .0) color += weights[4]*texture(fifth, sampleAt);
    if (passId == 1) {
        // Keep traffic behind the stone arches and metal railings.
        vec2 lookup = .5+(worldUv-.5)*vec2(21.009,44.7)/extent;
        color *= 1.-texture(motionMap,lookup).b;
        return;
    }
    if (spray > .0) {
        vec3 white = mix(vec3(.87,.946,.97),vec3(.28,.39,.58),sun.y);
        color.rgb = mix(color.rgb,white,spray);
    }
    color.rgb += signal + glimmer*(1.-.72*sun.y);
    if (passId != 2 && sun.y < .85) {
        // Keep the upper sky cool at golden hour without tinting the horizon.
        float cool = (1.-smoothstep(.02,.295,uv.y))*(1.-smoothstep(.18,.85,sun.y));
        color.rgb *= mix(vec3(1.),vec3(.85,.936,1.045),cool);
    }
    if (passId == 0) {
        // Stable subpixel grain breaks up quantised low-contrast gradients.
        float noise = fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
        color.rgb += (noise-.5)*(.014*(1.-smoothstep(.18,.4,worldUv.y)));
    }
    if (beacon.y > 0. && passId == 0) {
        vec2 delta = ((worldUv-.5)*vec2(21.009,-44.7)-beacon)/44.7;
        float beam = pow(max(0.,cos(motion.x*.86)), 14.);
        color.rgb += vec3(.48,.24,.062)*beam*exp(-length(delta)*60.)*(.37+sun.y);
    }
    color.rgb *= 1. + brightness;
    if (material > 0.) {
        // Sky reflection travels across the PV and window glass as the sun crosses the meridian.
        float glint = 1.-smoothstep(.0,.096,abs(uv.x+.42*uv.y-.75-.46*sun.z));
        color.rgb += vec3(.053,.061,.069) * glint * smoothstep(.35,.65,material) * (1.-sun.y);
    }
}
"""

internal const val ROTOR_VERTEX =
    """
layout(location=0) in vec4 vertex;
layout(location=1) in vec4 rotorHub;
uniform vec4 crop;
uniform vec3 turn;
uniform float pixel;
out vec3 faceNormal;
out float blade;
out vec3 edgeNormal;
out vec3 coverage;
out vec4 hub;
flat out float haze;
uniform float spinner;
uniform vec3 eye;
uniform vec2 slope;
uniform float focal;
// Left at zero for the depth-grid renderer. A model uses the same hub
// geometry, with the yaw and near plane of its moving perspective camera.
uniform vec3 orbit;

vec3 pitch(vec3 p) {
    if (orbit.z > 0.) p.xz = mat2(orbit.x,orbit.y,-orbit.y,orbit.x)*p.xz;
    p.yz = mat2(slope.x,slope.y,-slope.y,slope.x)*p.yz;
    return p;
}
vec3 yaw(vec3 p) {
    p.xz = mat2(.809,.588,-.588,.809)*p.xz;
    return pitch(p);
}

void main() {
    float i = float(gl_InstanceID);
    float spin = .31 + 1.06*i - turn.x*(.64 + .067*mod(i,3.)) + .036*(sin(turn.x*.73+i)-sin(i));
    vec2 axis = mat2(cos(spin),sin(spin),-sin(spin),cos(spin))*vertex.xy;
    vec3 side = yaw(vec3(axis,0.));
    vec3 shaft = yaw(vec3(0.,0.,1.));
    vec3 span = yaw(vec3(-axis.y,axis.x,0.));
    float t = vertex.z;
    blade = t;
    vec3 point = span*t + side*(.046*t*t) + shaft*(.045*t*t+.01);
    vec3 center = pitch(vec3(rotorHub.x,rotorHub.z,-rotorHub.y) - eye);
    vec3 position = center + point*rotorHub.w;
    float scale = -focal/position.z;
    vec2 projected = position.xy*scale;
    vec3 derivative = span + t*(side*.092 + shaft*.09);
    vec2 tangent = derivative.xy - position.xy*(derivative.z/position.z);
    vec2 along = normalize(tangent);
    vec2 across = vec2(along.y,-along.x);
    // Width of a projected ellipse along the screen-space normal. Even a
    // distant blade narrower than a pixel has stable fractional coverage.
    float twist = .60*(1.-t)*(1.-t)+.045;
    vec3 u = side*cos(twist)+shaft*sin(twist);
    vec3 v = shaft*cos(twist)-side*sin(twist);
    float chord = min(.015+.148*t,.049*(1.-t)+.004);
    float thickness = .13+.71*pow(1.-t,10.);
    vec2 dir = vec2(dot(across,u.xy - position.xy*(u.z/position.z)),
                    dot(across,v.xy - position.xy*(v.z/position.z)));
    float radius = scale*rotorHub.w*chord*length(dir*vec2(1.,thickness));
    float distance = vertex.w*(radius+pixel);
    faceNormal = v*(dir.x/thickness)-u*(dir.y*thickness);
    edgeNormal = u*dir.x+v*dir.y;
    float cap = t==1. ? pixel : 0.;
    coverage = vec3(distance,radius,(1.-t)*length(tangent)*rotorHub.w*scale-cap)/pixel;
    vec2 edge = across*distance + along*cap;
    float hubScale = -focal/center.z;
    hub = vec4(projected-center.xy*hubScale+edge,point.z*rotorHub.w*scale,spinner*rotorHub.w*hubScale)/pixel;
    float depth = clamp((rotorHub.y-3.)/323.,0.,1.);
    haze = .63*depth*depth*depth;
    projected += edge + turn.yz*clamp(12.*(scale-focal/500.),0.,24.);
    if (orbit.z > 0.) {
        float depth = -position.z;
        gl_Position = vec4((projected*crop.xy+crop.zw)*depth,depth-2.*orbit.z,depth);
    } else {
        gl_Position = vec4(projected/vec2(10.5045,22.35)*crop.xy + crop.zw,-position.z/600.,1.);
    }
}
"""

internal const val ROTOR_FRAGMENT =
    """
uniform float weights[5];
uniform bool offshore;
in vec3 faceNormal;
in float blade;
in vec3 edgeNormal;
in vec3 coverage;
in vec4 hub;
flat in float haze;
out vec4 color;

// The mobile blades have no light maps. Match the enamel to Cycles at the five
// lighting stops using sky fill, direct light and a broad reflection on the nose.
vec3 enamel(vec3 n, vec3 direction, vec3 base, vec3 direct, vec3 fill, vec3 gloss) {
    vec3 sun = normalize(direction);
    vec3 halfway = normalize(sun+vec3(0.,0.,1.));
    float highlight = pow(max(0.,dot(n,halfway)),18.)*smoothstep(.45,1.,coverage.y);
    return base + direct*max(0.,dot(n,sun)) + fill*n.y + gloss*highlight;
}
vec3 paint(vec3 n) {
    // The sea array faces the opposite sunset and has a cooler factory finish.
    vec3 rgb = vec3(0.);
    if (weights[0] > 0.) rgb += weights[0]*enamel(n,vec3(-.9,.68,.47),
        offshore ? vec3(4,36,81) : vec3(52,74,112),
        offshore ? vec3(42,49,58) : vec3(24,31,36),vec3(1,6,15),vec3(24,23,22));
    if (weights[1] > 0.) rgb += weights[1]*enamel(n,vec3(offshore ? -.8 : .8,.16,.33),
        offshore ? vec3(34,47,92) : vec3(78,98,144),
        offshore ? vec3(46,37,39) : vec3(65,45,34),vec3(8,17,31),vec3(36,17,12));
    if (weights[2] > 0.) rgb += weights[2]*enamel(n,vec3(-1.,.23,.44),
        offshore ? vec3(122,116,132) : vec3(164,152,156),
        offshore ? vec3(56,51,38) : vec3(43,38,31),vec3(3,10,18),vec3(33,26,18));
    if (weights[3] > 0.) rgb += weights[3]*enamel(n,vec3(offshore ? -1. : 1.,.30,.41),
        offshore ? vec3(152,150,159) : vec3(152,168,185),
        offshore ? vec3(53,47,36) : vec3(82,62,43),
        offshore ? vec3(1,7,15) : vec3(19,23,28),vec3(29,24,16));
    if (weights[4] > 0.) rgb += weights[4]*enamel(n,vec3(.7,1.06,1.01),
        offshore ? vec3(138,162,188) : vec3(176,190,200),
        offshore ? vec3(96,69,39) : vec3(69,49,30),vec3(25,23,24),vec3(22,21,20));
    return rgb / 255.;
}
void main() {
    float d = abs(coverage.x);
    float r = coverage.y;
    // Integrate the part of the pixel covered by the blade and shade its
    // midpoint. This keeps the highlight stable down to subpixel widths.
    float alpha = clamp(.5+r-d,0.,1.) - clamp(.5-r-d,0.,1.);
    alpha *= clamp(.5+coverage.z,0.,1.);
    if (blade < .12) {
        // A root turning towards us can pass in front of the rim.
        float distance = length(vec3(hub.xy,max(0.,hub.z))) - hub.w;
        alpha *= clamp(.5+distance,0.,1.);
    }
    float a = max(-r,coverage.x-.5);
    float b = min(r,coverage.x+.5);
    float edge = clamp((a+b)/max(.001,2.*r),-.994,.994);
    vec3 normal = normalize(edgeNormal*edge + faceNormal*sqrt(1.-edge*edge));
    float width = max(.003,.65*fwidth(blade));
    if (offshore) alpha *= 1.-haze;
    if (alpha<=0.) discard;
    vec3 tint = paint(normal) * (.89 + .11*smoothstep(.039,.115,blade));
    tint *= mix(vec3(1.),vec3(1.08,.47,.28),smoothstep(.95-width,.95+width,blade));
    color = vec4(tint,1.)*alpha;
}
"""
