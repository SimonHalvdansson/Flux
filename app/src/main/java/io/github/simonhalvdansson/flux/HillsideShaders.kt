package io.github.simonhalvdansson.flux

// Orthographic camera matching tools/hillside.py. UVs are the reference-camera
// projection before applying the small orbit on panel changes or bending stems.
internal const val HILL_VERTEX =
    """
layout(location=0) in vec4 vertex;
uniform vec3 crop;
uniform vec2 extent;
out vec2 worldUv;
uniform vec3 motion;
uniform int passId;
out vec2 uv;
flat out float material;
out float gust;
out float flight;
void main() {
    material = vertex.w >= 100. ? 8. : vertex.w;
    flight = (vertex.w - 100.)/64.;
    gust = 0.;
    vec3 p = vertex.xyz * .001;
    if (passId == 0) {
        vec2 corner = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.);
        p = vec3(corner * extent * .5, 0.);
    }
    worldUv = vec2(.5) + p.xy / vec2(21.009,-44.7);
    uv = vec2(.5) + p.xy / (extent*vec2(1.,-1.));
    if (passId == 2) {
        float t = motion.x;
        float crown = 1. - smoothstep(.25,.50,uv.y);
        float closeUp = smoothstep(.60,.94,uv.y);
        float phase = dot(p.xz, vec2(.51,.14));
        float wind = .59*sin(1.48*t - phase) + .30*sin(2.37*t - phase*1.9 + p.y*.37)
                   + .11*sin(4.31*t - phase*3.2);
        float ripple = sin(t*2.7 - p.x*3.1 + p.y*1.7 + p.z*.4);
        float exposure = smoothstep(-12.,7.,p.z);
        float flex = (.087*crown + .012 + .067*closeUp)*(.17+.83*exposure);
        p.x += flex * (wind + ripple*(.11+.20*closeUp));
        p.z += flex * .45 * sin(t*2.2-phase);
        p.y -= flex * (.29*wind*wind + .055*ripple);
        gust = wind * (.018 + .06*closeUp);
        if (extent.x < 30.) uv.y = (uv.y-.22)/.78;
    }
    // Anchor the horizon. Only nearby surfaces move relative to the camera.
    p.xy += motion.yz * clamp(p.z, 0., 24.);
    gl_Position = vec4(p.xy / vec2(10.5045,22.35) * crop.xy + vec2(0.,crop.z), -p.z/40., 1.);
}
"""

internal const val HILL_FRAGMENT =
    """
uniform vec3 motion;
uniform bool beacon;
uniform int passId;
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
uniform sampler2D shore;
flat in float material;
out vec4 color;
// Smoothed value noise for the waterfall only. Warping the second octave with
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
    if (passId == 0 && hasShore && worldUv.y > .33) {
        float wet = smoothstep(.61,.97,texture(shore,uv).r);
        if (wet > .0) {
            // Cross ripples interrupt the crests. The lee of a rock stays still.
            vec2 p = uv*vec2(118.,1650.);
            float chop = sin(p.x*1.7+p.y*.23+motion.x*1.45);
            float phase = p.y + 1.8*sin(p.x+motion.x*.74)+chop - motion.x*2.4;
            float ripple = sin(phase)+.59*sin(phase*1.73+p.x*.65+motion.x*3.3);
            vec2 offset = vec2(.0004*chop,ripple*.00073);
            wet *= smoothstep(.61,.97,texture(shore,uv+offset).r);
            sampleAt += offset*wet;
            glimmer = wet*(.009*ripple+.038*smoothstep(1.2,1.57,ripple));
        }
    } else if (material == 8.) {
        // Flight time is interpolated on the parabolic sheet, advancing at a
        // constant rate in seconds. The apparent vertical speed rises as t².
        vec2 flow = vec2(uv.x*181., (flight-motion.x*.78)*6.2);
        float streak = eddy(flow);
        float air = eddy(flow*vec2(2.1,2.9)+streak*1.63);
        float foam = smoothstep(.21,1.,flight);
        float jet = smoothstep(.5,.93,air*.57+streak*.61);
        spray = .08 + foam*(.29+.23*air) + .36*jet;
        sampleAt += vec2(air-.5,streak-.5)*vec2(.005,.015)*(.3+foam);
    } else if (material == 7.) {
        float froth = eddy(uv*vec2(112.,352.)-vec2(0.,motion.x*3.9));
        spray = .17+.43*froth;
        sampleAt.y += .004*(froth-.5);
    }
    // Cut off the water effects at occluding boulders and the powerhouse walls.
    if (spray > .0) {
        float mask = texture(shore,uv).r;
        float visible = smoothstep(.02,.38,mask)*(1.-smoothstep(.51,.82,mask));
        spray *= visible;
        sampleAt = mix(uv,sampleAt,visible);
    }
    color = vec4(0.);
    if (weights[0] > .0) color += weights[0]*texture(first, sampleAt);
    if (weights[1] > .0) color += weights[1]*texture(second, sampleAt);
    if (weights[2] > .0) color += weights[2]*texture(third, sampleAt);
    if (weights[3] > .0) color += weights[3]*texture(fourth, sampleAt);
    if (weights[4] > .0) color += weights[4]*texture(fifth, sampleAt);
    if (spray > .0) {
        vec3 white = mix(vec3(.87,.946,.97),vec3(.28,.39,.58),sun.y);
        color.rgb = mix(color.rgb,white,spray);
    }
    color.rgb += glimmer*(1.-.72*sun.y);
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
    if (beacon && passId != 2) {
        vec2 delta = (worldUv-vec2(.611,.407))*vec2(.47,1.);
        float beam = pow(max(0.,cos(motion.x*.86)), 14.);
        color.rgb += vec3(.48,.24,.062)*beam*exp(-length(delta)*60.)*(.37+sun.y);
    }
    color.rgb *= 1. + gust;
    if (material == 2. || material == 3.) {
        // Sky reflection travels across the PV and window glass as the sun crosses the meridian.
        float glint = 1.-smoothstep(.0,.096,abs(uv.x+.42*uv.y-.75-.46*sun.z));
        color.rgb += vec3(.053,.061,.069) * glint * (1.-sun.y);
    }
}
"""

internal const val ROTOR_VERTEX =
    """
layout(location=0) in vec4 vertex;
uniform vec3 crop;
uniform vec3 turn;
uniform bool meadow;
uniform vec4 hubs[3];
out vec3 position;
out float blade;
void main() {
    bool far = gl_InstanceID == 1;
    vec3 p = vertex.xyz;
    blade = meadow ? vertex.w : 0.;
    float spin = (far ? 1.9-turn.x*.94 : .24-turn.x*.79) * vertex.w;
    if (meadow) {
        float i = float(gl_InstanceID);
        spin = .31 + 1.06*i - turn.x*(.64 + .067*i) + .036*sin(turn.x*.73+i);
    }
    p.xy = mat2(cos(spin),sin(spin),-sin(spin),cos(spin))*p.xy;
    if (meadow) {
        // Same 36 degree shaft yaw and 9.7 degree elevation as the Blender camera.
        vec4 hub = hubs[gl_InstanceID];
        p.xz = mat2(.809,.588,-.588,.809)*p.xz;
        position = p;
        p = p*hub.w + vec3(hub.x,hub.z-3.76,-hub.y);
        p.yz = mat2(.985703,.168489,-.168489,.985703)*p.yz;
        p.xy += turn.yz * clamp(p.z, 0., 24.);
        gl_Position = vec4(p.xy/vec2(10.5045,22.35)*crop.xy + vec2(0.,crop.z),-p.z/40.,1.);
        return;
    }
    p.xz = mat2(.91,-.415,.415,.91)*p.xz;
    position = p;
    vec2 hub = far ? vec2(.827,.369) : vec2(.755,.356);
    float z = far ? -34. : -31.;
    float scale = far ? .0185 : .024;
    vec2 screen = (hub-.5)*vec2(2.,-2.) + p.xy * scale * vec2(2./.47,2.);
    gl_Position = vec4(screen * crop.xy + vec2(0.,crop.z), -(z + p.z)/40., 1.);
}
"""

internal const val ROTOR_FRAGMENT =
    """
uniform vec3 sky;
in vec3 position;
in float blade;
out vec4 color;
void main() {
    vec3 normal = normalize(cross(dFdx(position),dFdy(position)));
    float light = clamp(dot(normal,normalize(vec3(sky.y,.40+sky.z,.23))),0.,1.);
    vec3 shade = mix(vec3(.49,.46,.51),vec3(.59,.65,.73),sky.z);
    vec3 lit = mix(vec3(1.,.84,.66),vec3(.98,.99,1.),sky.z);
    vec3 day = mix(shade,lit,light);
    if (blade > 0.) {
        day += vec3(.11,.095,.065) * smoothstep(.06,.5,light);
        day *= .8 + .2*smoothstep(.03,.14,blade);
        if (blade > .95) day *= vec3(.91,.37,.2);
    }
    vec3 night = vec3(.185,.225,.386) + .085*light;
    color = vec4(mix(day,night,smoothstep(.0,.68,sky.x)),1.);
}
"""
