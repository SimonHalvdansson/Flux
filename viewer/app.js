import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const $ = id => document.getElementById(id);
const catalog = await (await fetch('/catalog.json')).json();
const collections = new Map();
for (const {id,name,description,collection='Energy'} of catalog) {
    if (!collections.has(collection)) {
        const group = document.createElement('optgroup');
        group.label = collection;
        $('place').append(group);
        const tab = document.createElement('button');
        tab.onclick = () => showCollection(collection);
        $('collections').append(tab);
        collections.set(collection,{group,tab,tiles:[]});
    }
    const {group,tiles}=collections.get(collection);
    const tile = document.createElement('a');
    tile.href = '#' + id;
    tile.innerHTML = '<figure><img width="500" height="686" alt=""></figure><h2></h2><small></small>';
    tile.querySelector('h2').textContent = name;
    tile.querySelector('small').textContent = description;
    const thumb=tile.querySelector('img');
    thumb.loading='lazy';
    thumb.src='/thumb/'+id;
    tiles.push(tile);
    group.append(new Option(name,id));
}
for (const [name,{tiles,tab}] of collections) {
    const count=document.createElement('span');
    count.textContent=tiles.length;
    tab.append(name,count);
}
function showCollection(name='Energy') {
    if ($('tiles').dataset.collection === name) return;
    for (const [key,{tab}] of collections) tab.setAttribute('aria-pressed',String(key===name));
    $('tiles').dataset.collection=name;
    $('tiles').replaceChildren(...collections.get(name).tiles);
}
showCollection();

let engine, controls, scene, camera, model, light, ambient, depthTarget;
let wide=innerWidth>innerHeight, wire=false, playing=true, baked=true, token=0, elapsed=0, last=0;
let lamps=[], spinning=[], gradients=[], pair='', mapTicket=0, dirty=true;
const maps = new Map();
let homeDir, uniforms, activePair='';
const vec = arr => new T.Vector3(...arr);
const rgb = arr => new T.Color(...arr);
const setStatus = message => $('status').textContent = message;

function init() {
    if (engine) return;
    engine = new T.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
    engine.setPixelRatio(Math.min(devicePixelRatio,1.6));
    engine.shadowMap.enabled=true;
    engine.shadowMap.type=T.PCFSoftShadowMap;
    engine.shadowMap.autoUpdate=false;
    engine.toneMapping=T.ACESFilmicToneMapping;
    engine.toneMappingExposure=1.05;
    $('viewport').append(engine.domElement);
    camera=new T.OrthographicCamera(-1,1,1,-1,.1,600);
    controls=new OrbitControls(camera,engine.domElement);
    controls.minZoom=.15;
    controls.maxZoom=55;
    controls.enableDamping=true;
    controls.dampingFactor=.17;
    controls.zoomToCursor=true;
    controls.addEventListener('change',()=>dirty=true);
    scene=new T.Scene();
    ambient=new T.HemisphereLight(0xffffff,0x9c9679);
    light=new T.DirectionalLight();
    light.castShadow=true;
    light.shadow.mapSize.setScalar(2048);
    Object.assign(light.shadow.camera,{left:-25,right:25,top:28,bottom:-28,near:.1,far:120});
    light.shadow.camera.updateProjectionMatrix();
    light.shadow.normalBias=.024;
    light.shadow.bias=-.00012;
    scene.add(light,ambient);
    for(let i=0;i<5;i++) {
        const lamp=new T.PointLight(0xffcc88,0,12);
        lamps.push(lamp); scene.add(lamp);
    }
    window.addEventListener('resize',resize);
    requestAnimationFrame(frame);
}

function resize() {
    if(!model) return;
    const aspect=(camera.right-camera.left)/(camera.top-camera.bottom);
    const h=Math.min(innerWidth/aspect,innerHeight);
    engine.setSize(Math.round(h*aspect),Math.round(h));
    // OrbitControls scales drag angles by canvas height. A narrow landscape
    // preview should still allow small adjustments to the camera.
    controls.rotateSpeed=.57*Math.min(h/480,1);
    dirty=true;
}
function reset(projector=false) {
    if(!model)return;
    const {eye,target,span:[w,h]}=model.userData;
    // Clear residual drag damping before restoring the exact Blender transform.
    controls.enableDamping=false;
    controls.update();
    controls.enableDamping=true;
    camera.position.copy(vec(eye));
    controls.target.copy(vec(target));
    // The projection texture spans the whole Blender frame. The settled app
    // camera crops it to a phone or a horizontal screen with a little overscan.
    const site=model.userData.key.replace(/-wide$/, '');
    const coastal=['wind','offshore'].includes(site);
    const bias=model.userData.bias;
    const zoom=projector?1:wide?1.035:coastal?1.065:1.11;
    const aspect=projector?w/h:wide?Math.max(1.33,Math.min(2.2,innerWidth/innerHeight)):9/20;
    const viewWidth=Math.min(w,h*aspect)/zoom, viewHeight=viewWidth/aspect;
    const y = projector ? 0 : wide ? bias*(h-zoom*viewHeight)/2
        : model.userData.portraitBias*h*(zoom-1)/(2*zoom);
    Object.assign(camera,{left:-viewWidth/2,right:viewWidth/2,top:y+viewHeight/2,bottom:y-viewHeight/2,zoom:1});
    camera.lookAt(controls.target);
    camera.updateProjectionMatrix();
    controls.update();
    camera.updateMatrixWorld();
    homeDir=camera.getWorldDirection(new T.Vector3());
    resize();
}

function dispose() {
    mapTicket++; pair=activePair='';
    releaseMaps();
    if (!model) return;
    scene.remove(model);
    const materials = new Set();
    model.traverse(obj=>{
        if(obj.isMesh){ obj.geometry.dispose(); materials.add(obj.material); }
    });
    materials.forEach(mat=>mat.dispose());
    depthTarget?.dispose();
    model=null;spinning=[];gradients=[];
}

async function openScene() {
    const site=catalog.find(item=>item.id===location.hash.slice(1));
    const ticket=++token;
    $('gallery').hidden=!!site;
    $('stage').hidden=!site;
    dispose();
    if(!site) {document.title='Flux · Landscapes';return;}
    showCollection(site.collection);
    $('place').value=site.id;
    document.title=site.name+' · Flux';
    setStatus('Loading '+site.name+'…');
    try {
        init();
        const key=site.id+(wide?'-wide':'');
        const gltf=await new GLTFLoader().loadAsync('/model/'+key);
        if(ticket!==token)return;
        model=gltf.scene;
        model.userData.key=key;
        model.userData.city=site.collection==='Cities';
        model.userData.bias=site.landscapeBias ?? .045;
        model.userData.portraitBias=site.portraitBias ?? -.78;
        scene.add(model);
        reset(true);
        prepare();
        reset();
        updateTime();
        dirty=true;
    } catch(err) {
        if(ticket!==token)return;
        console.error(err);
        dispose();
        setStatus('Could not load '+site.name+'. Run python viewer/serve.py --export '+site.id+' and check WebGL 2 support.');
    }
}

function prepare() {
    const {key,hubs,lights,city}=model.userData;
    const place=key.replace(/-wide$/, '');
    const beacon=place==='beacon', receiver=place==='csp';
    const plume={
        geothermal:[.39,.48,7.6,1.92],
        coal:[-.59,.24,1.92,wide?7.74:8.53],
        nuclear:[-.4,.34,3.1,3,4.55]
    }[place];
    const hasCanopy=!city && !key.startsWith('offshore');
    const axis=new T.Vector3(.95106,0,-.30902).normalize();
    spinning=hubs.map((p,i)=>{
        const pivot=new T.Group();
        pivot.position.copy(vec(p));
        model.add(pivot);
        return {pivot,axis,speed:.64+(i%3)*.067};
    });
    let triangles=0;
    const meshes=[];
    model.traverse(obj=>{if(obj.isMesh)meshes.push(obj);});
    for(const obj of meshes) {
        triangles+=obj.geometry.index.count/3;
        if(obj.userData.rotor>=0) {
            // Blades share the tower enamel in Blender, but have no static bake.
            obj.material=obj.material.clone();
            spinning[obj.userData.rotor].pivot.attach(obj);
        }
    }
    $('info').textContent=triangles.toLocaleString()+' triangles';
    const bulbs=lights.sort((a,b)=>b[2]-a[2]);
    lamps.forEach((lamp,i)=>{
        const bulb=bulbs[i];
        lamp.userData.energy=bulb?bulb[2]:0;
        if(bulb) {lamp.position.copy(vec(bulb[0]));lamp.color.copy(rgb(bulb[1]));}
    });
    // One projector depth pass prevents the sun-facing material from wrapping
    // round the back of a building. Orbiting reveals the underlying PBR materials.
    const w=wide?1728:1222,h=wide?1536:2600;
    depthTarget=new T.WebGLRenderTarget(w,h,{depthTexture:new T.DepthTexture(w,h)});
    const depth=new T.MeshDepthMaterial({side:T.DoubleSide});
    // The texture was baked with the moving blades hidden. Exclude them here
    // too, or the depth test leaves a stationary blade silhouette on the sky.
    for(const {pivot} of spinning)pivot.visible=false;
    scene.overrideMaterial=depth;
    engine.setRenderTarget(depthTarget);
    engine.render(scene,camera);
    engine.setRenderTarget(null);
    scene.overrideMaterial=null;
    for(const {pivot} of spinning)pivot.visible=true;
    depth.dispose();
    uniforms={
        clock:{value:elapsed}, blend:{value:0}, projectionWeight:{value:0},
        air:{value:new T.Vector4()}, response:{value:null}, sun:{value:new T.Vector2()},
        flow:{value:plume?new T.Vector3(...plume):new T.Vector3()},
        vent:{value:plume?new T.Vector2(plume[3],plume[4]??plume[3]):new T.Vector2()},
        crop:{value:wide?0:.22}, frontDepth:{value:depthTarget.depthTexture},
        extent:{value:new T.Vector2(...model.userData.span)},
        projector:{value:new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)},
        base0:{value:null},base1:{value:null},leaf0:{value:null},leaf1:{value:null}
    };
    // Clone a material only when its plant and solid batches need different
    // vertex shaders (for instance a planted branch and a timber beam).
    const moving=new Map();
    const seen=new Set();
    for(const obj of meshes) {
        if(obj.userData.plant) {
            if(!moving.has(obj.material))moving.set(obj.material,obj.material.clone());
            obj.material=moving.get(obj.material);
        }
        const mat=obj.material;
        const backdrop=/Sky gradient|^Range |Solar limb/.test(mat.name);
        obj.castShadow=!backdrop && !mat.transparent && !/^(Fjord|Whitewater)$/.test(mat.name);
        obj.receiveShadow=!backdrop;
        if(seen.has(mat))continue;
        seen.add(mat);
        const water=/Fjord|Whitewater|Spillway|Foam|Tagus|Seine/.test(mat.name);
        const falls=mat.name==='Spillway', foam=mat.name==='Foam';
        const sky=/Sky gradient|Solar limb/.test(mat.name);
        const wind=obj.userData.plant;
        const rotor=obj.userData.rotor>=0;
        const glass=mat.name==='PV cells'||mat.name==='Low iron glass';
        mat.wireframe=wire;
        if(rotor)continue;
        const grain=mat.userData.grain || [1,1,1];
        const dark=mat.userData.dark || mat.color.toArray();
        const noise=!!mat.userData.grain && !backdrop;
        const gradient=mat.userData.gradient;
        let haze;
        if (gradient) {
            const [low,high]=mat.userData.height;
            haze={
                elevation:{value:new T.Vector2(low,high)},
                stops:{value:new T.Vector2(...gradient.stops.slice(1,3))},
                bands:{value:Array.from({length:4},()=>new T.Color())},
            };
            gradients.push({gradient,bands:haze.bands.value});
        }
        mat.customProgramCacheKey=()=>[wind,water,noise,gradient?.stops.length,falls,foam,hasCanopy,!!plume,city,sky,glass,beacon,receiver].join('-');
        mat.onBeforeCompile=shader=>{
            Object.assign(shader.uniforms,uniforms,haze,{grain:{value:vec(grain)},shade:{value:rgb(dark)}});
            shader.vertexShader='varying vec4 bakeCoord; varying vec3 site; uniform mat4 projector; uniform float clock,projectionWeight;\n'+
                shader.vertexShader.replace('#include <begin_vertex>', `
                    #include <begin_vertex>
                    site=(modelMatrix*vec4(position,1.)).xyz;
                    bakeCoord=projector*vec4(site,1.);
                    // Vertex coordinates in the review model are quantised.
                    // Express the displacement in metres after dequantisation.
                    float unit=1./length(modelMatrix[0].xyz);
                    ${wind?'transformed.x+=.027*unit*(1.-projectionWeight)*sin(clock*1.47+dot(site,vec3(.41,.63,.57)))*(.61+.39*sin(site.y*4.));':''}
                    ${water?'transformed.y+=.015*unit*(1.-projectionWeight)*sin(1.48*site.z+clock*1.6+.4*site.x);':''}
                `);
            shader.fragmentShader=`
                varying vec4 bakeCoord;
                varying vec3 site;
                uniform sampler2D frontDepth,base0,base1,leaf0,leaf1;
                uniform float blend,projectionWeight,crop,clock;
                uniform vec3 grain,shade,flow;
                uniform vec2 sun,vent;
                uniform vec4 air;
                ${city||falls||foam?'uniform sampler2D response;':''}
                uniform vec2 extent;
                ${gradient?'uniform vec3 bands[4]; uniform vec2 elevation,stops;':''}
                ${water?`
                    // Short capillary ripples ride on a cross swell. Work in camera metres so
                    // the wavelength stays fixed when changing aspect or camera orientation.
                    vec3 surfaceMotion(vec2 p, float t) {
                        float swell = sin(dot(p,vec2(.89,3.7))-.91*t);
                        float lee = sin(dot(p,vec2(1.36,-2.19))+.76*t+.81*swell);
                        float crosswind = sin(2.48*p.x+8.7*p.y-1.82*t+lee);
                        float a = sin(1.7*p.x+24.1*p.y-2.06*t+2.1*lee+.74*crosswind);
                        float b = sin(-3.41*p.x+38.3*p.y+2.45*t+1.7*swell+crosswind);
                        float wave = .48*a+.32*b+.2*crosswind;
                        float strength = (.82+.18*lee)*(1.-.58*smoothstep(-2.,4.,p.y));
                        float sparkle = smoothstep(.55,.98,wave);
                        return strength*vec3(.011*(lee+crosswind), .013*wave+.006*swell, .009*wave+.017*sparkle);
                    }
                `:''}
                float hash3(vec3 p) {
                    p=fract(p*.1031);
                    p+=dot(p,p.yzx+33.33);
                    return fract((p.x+p.y)*p.z);
                }
                float noise3(vec3 p){
                    vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
                    vec2 e=vec2(0,1);
                    return mix(mix(mix(hash3(i),hash3(i+e.yxx),f.x),mix(hash3(i+e.xyx),hash3(i+e.yyx),f.x),f.y),
                        mix(mix(hash3(i+e.xxy),hash3(i+e.yxy),f.x),mix(hash3(i+e.xyy),hash3(i+e.yyy),f.x),f.y),f.z);
                }
            `+shader.fragmentShader.replace('#include <color_fragment>',`
                #include <color_fragment>
                ${noise?`vec3 coord=site.xzy*grain;
                float pattern=.59*noise3(coord)+.26*noise3(coord*2.4)+.15*noise3(coord*5.7);
                diffuseColor.rgb=mix(shade,diffuseColor.rgb,smoothstep(.25,.72,pattern));`:''}
            `).replace('#include <tonemapping_fragment>',`
                ${gradient?`
                    float elevationFraction=clamp((site.y-elevation.x)/(elevation.y-elevation.x),0.,1.);
                    gl_FragColor.rgb=mix(bands[0],bands[1],smoothstep(0.,stops.x,elevationFraction));
                    ${gradient.stops.length===4?`
                        gl_FragColor.rgb=mix(gl_FragColor.rgb,bands[2],smoothstep(stops.x,stops.y,elevationFraction));
                        gl_FragColor.rgb=mix(gl_FragColor.rgb,bands[3],smoothstep(stops.y,1.,elevationFraction));`:''}`:''}
                #include <tonemapping_fragment>
            `).replace('#include <colorspace_fragment>',`
                ${sky?'gl_FragColor.rgb=mix(air.rgb,gl_FragColor.rgb,air.a);':''}
                ${water?`
                    // Keep the reflected sky visible away from the light maps.
                    float fresnel=pow(1.-clamp(abs(normal.z),0.,1.),3.);
                    gl_FragColor.rgb=mix(gl_FragColor.rgb,air.rgb,.09+.49*fresnel);`:''}
                vec3 uvw=bakeCoord.xyz/bakeCoord.w*.5+.5;
                vec2 st=uvw.xy;
                if(projectionWeight>0. && all(greaterThan(st,vec2(0.))) && all(lessThan(st,vec2(1.)))) {
                    float diff=uvw.z-texture2D(frontDepth,st).x;
                    // At the exact camera, multisample edges may straddle a depth jump.
                    float visibility=1.-smoothstep(.00019,.001,abs(diff))*(1.-smoothstep(.991,1.,projectionWeight));
                    // Feather the edge of the projector. A hard rectangle on
                    // the water is particularly visible when orbiting the rig.
                    vec2 margin=min(st,1.-st);
                    visibility*=smoothstep(0.,mix(.1,.011,projectionWeight),min(margin.x,margin.y));
                    float sparkle=0.;
                    ${city?`
                        float sway=texture2D(response,vec2(st.x,1.-st.y)).g;
                        if(sway>0.){
                            vec2 p=(st-.5)*extent;
                            float phase=.65*p.x+.32*p.y;
                            float bend=.72*sin(1.63*clock-phase)+.28*sin(3.17*clock-2.3*phase+.51*p.y);
                            float flutter=sin(5.76*p.x-.68*p.y-5.18*clock+.91*bend);
                            float cloth=smoothstep(.48,.84,sway);
                            vec2 leaves=vec2(.074*bend+.012*flutter,-.023*bend*bend);
                            vec2 fabric=vec2(-.024*bend,.069*flutter+.022*bend);
                            st-=mix(leaves,fabric,cloth)*sway/extent;
                        }`:''}
                    ${water&&!falls&&!foam?`
                        // Stop waves sampling silhouettes at the shore and deck.
                        vec3 shift=surfaceMotion((st-.5)*extent,clock);
                        vec2 wave=st+shift.xy/extent;
                        float stepDepth=abs(texture2D(frontDepth,wave).x-uvw.z);
                        float wet=1.-smoothstep(.00035,.0011,stepDepth);
                        ${city?`
                            wet*=smoothstep(.61,.97,texture2D(response,vec2(wave.x,1.-wave.y)).r);
                            wet*=smoothstep(.61,.97,texture2D(response,vec2(uvw.x,1.-uvw.y)).r);`:''}
                        st=mix(st,wave,wet);
                        sparkle=shift.z*wet;`:''}
                    ${falls||foam?`
                        // The mobile mesh carries flight time. For the full
                        // model, recover it from the height of the same parabola.
                        vec2 sprayUV=vec2(uvw.x,1.-uvw.y);
                        float mask=texture2D(response,sprayUV).r;
                        float nearest=texelFetch(response,ivec2(sprayUV*vec2(textureSize(response,0))),0).r;
                        float inside=nearest>0. && nearest<.5?smoothstep(.028,.42,mask):0.;
                        ${falls?`
                            float flight=sqrt(clamp((5.26-site.y)/7.16,0.,1.));
                            vec2 stream=vec2(uvw.x*181.,(flight-clock*.78)*6.2);
                            float streak=noise3(vec3(stream,0.));
                            float mist=noise3(vec3(stream*vec2(2.1,2.9)+streak*1.63,0.));
                            float aerated=smoothstep(.21,1.,flight);
                            float jet=smoothstep(.5,.93,mist*.57+streak*.61);
                            float curtain=smoothstep(0.,.18,flight)*(1.-smoothstep(.94,1.,flight));
                            float spray=(.024+.13*mist+.22*jet)*(.43+.57*aerated)*curtain*inside;
                            st+=vec2(mist-.5,.5-streak)*vec2(.0039,.010)*(.36+aerated)*curtain*inside;
                        `:`
                            float froth=noise3(vec3(sprayUV*vec2(112.,352.)-vec2(0.,clock*3.9),0.));
                            float spray=(.04+.18*froth)*inside;
                            st.y-=.0025*(froth-.5)*inside;
                        `}
                    `:''}
                    ${receiver?`
                        // Air rising above the receiver, and the mast light at night.
                        vec2 centre=extent.x>30. ? vec2(5.93,.84) : vec2(6.655,1.);
                        vec2 q=((st-.5)*extent-vec2(0.,centre.x))/centre.y;
                        vec3 signal=vec3(0.);
                        if(abs(q.x)<2. && abs(q.y-.5)<2.5) {
                            float heat=(1.-smoothstep(0.,.5,sun.x))
                                      *(1.-smoothstep(.65,2.,length(q*vec2(1.,.81))));
                            float wave=noise3(vec3(q*vec2(3.,6.)-vec2(.24,2.7)*clock,0.))-.5;
                            st.x+=.036*wave*heat*centre.y/extent.x;
                            signal=vec3(1.,.61,.25)*(.032+.014*sin(1.18*clock)+.024*wave)*heat;
                            float blink=smoothstep(.54,.96,cos(3.72*clock));
                            float marker=exp(-length(q-vec2(0.,1.684))*14.);
                            signal+=vec3(.85,.11,.025)*marker*blink*sun.x;
                        }`:''}
                    vec2 mapUV=${city?'(st-.5)*extent/vec2(42.24,44.7)+.5':'st'};
                    vec3 light=mix(texture2D(base0,mapUV).rgb,texture2D(base1,mapUV).rgb,blend);
                    light+=sparkle*(1.-.72*sun.x);
                    ${falls||foam?`
                        vec3 white=mix(vec3(.87,.946,.97),vec3(.28,.39,.58),sun.x);
                        light=mix(light,white,spray);`:''}
                    ${receiver?'light+=signal;':''}
                    vec2 worldUv=.5+(uvw.xy-.5)*extent/vec2(21.009,-44.7);
                    float cool=(1.-smoothstep(.02,.295,1.-uvw.y))*(1.-smoothstep(.18,.85,sun.x));
                    light*=mix(vec3(1.),vec3(.85,.936,1.045),cool);
                    float grainDither=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
                    light+=(grainDither-.5)*.014*(1.-smoothstep(.18,.4,worldUv.y));
                    ${beacon?`
                        vec2 delta=(worldUv-vec2(.611,.410))*vec2(.47,1.);
                        float beam=pow(max(0.,cos(clock*.86)),14.);
                        light+=vec3(.48,.24,.062)*beam*exp(-length(delta)*60.)*(.37+sun.x);`:''}
                    ${glass?`
                        float glint=1.-smoothstep(.0,.096,abs(uvw.x+.42*(1.-uvw.y)-.75-.46*sun.y));
                        light+=vec3(.053,.061,.069)*glint*(1.-sun.x);`:''}
                    ${hasCanopy?`
                        // All visible polygons sample the same moving cutout.
                        // Keep the stems planted and the edges premultiplied.
                        vec2 canopy=uvw.xy;
                        vec2 p=(canopy-.5)*extent;
                        float exposure=1.;
                        ${plume?`
                            float rise=p.y-mix(vent.x,vent.y,smoothstep(-5.6,-4.,p.x));
                            exposure=smoothstep(0.,.7,-rise);
                            if(rise>0.){
                                float scale=min(1.,.32+.09*flow.z);
                                vec3 field=vec3(p*(.72/scale)-flow.xy*clock,0.);
                                float roll=noise3(field);
                                float curl=noise3(field*2.14+roll-vec3(.28,.11,0.)*clock);
                                float drift=smoothstep(0.,flow.z,rise);
                                canopy+=vec2(roll+.48*curl-.74,.38-.76*curl)*drift*.82*scale/extent;
                            }`:''}
                        float phase=p.x*.51-p.y*.08;
                        float gust=.59*sin(clock*1.48-phase)+.30*sin(clock*2.37-phase*1.9+p.y*.37)
                                  +.11*sin(clock*4.31-phase*3.2);
                        float flex=.013+.073*smoothstep(.50,.75,canopy.y)+.055*(1.-smoothstep(.06,.41,canopy.y));
                        canopy+=exposure*vec2(-gust,.29*gust*gust)*flex/extent;
                        canopy.y/=1.-crop;
                        if(canopy.y<=1.){
                            vec4 foreground=mix(texture2D(leaf0,canopy),texture2D(leaf1,canopy),blend);
                            light=foreground.rgb+light*(1.-foreground.a);
                        }`:''}
                    gl_FragColor.rgb=mix(gl_FragColor.rgb,sRGBTransferEOTF(vec4(light,1.)).rgb,projectionWeight*visibility);
                }
                #include <colorspace_fragment>
            `);
        };
    }
}

const phases=['night','night','dawn','day','evening','dusk','night','night'];
const darkness=[1,1,0,0,0,.32,1,1];
async function loadMotion(key,city) {
    const file=await fetch('/map/'+key+'/motion');
    if(!file.ok)throw new Error('Unavailable motion map for '+key);
    const data=new Uint8Array(await file.arrayBuffer());
    if(data.length!==480*1024*(city?2:1))throw new Error('Invalid motion map for '+key);
    const response=new T.DataTexture(data,480,1024,city?T.RGFormat:T.RedFormat);
    response.minFilter=response.magFilter=T.LinearFilter;
    response.needsUpdate=true;
    return response;
}

// Keep shared exposures and the motion mask when scrubbing the clock. The
// cache also covers requests already in flight, and is scoped to one camera.
function releaseMaps(keep=[]) {
    for(const [phase,request] of maps) {
        if(keep.includes(phase))continue;
        maps.delete(phase);
        request.then(texture=>texture.dispose(),()=>{});
    }
}
async function loadMaps(a,b) {
    const id=++mapTicket;
    const {key,city}=model.userData;
    const loader=new T.TextureLoader();
    const source=[a,b];
    if(!city&&!key.startsWith('offshore'))source.push(a+'-plants',b+'-plants');
    if(city||key==='hydro'||key==='hydro-wide')source.push('motion');
    for(const phase of source) {
        if(maps.has(phase))continue;
        const request=phase==='motion'?loadMotion(key,city):loader.loadAsync('/map/'+key+'/'+phase);
        maps.set(phase,request);
        request.catch(()=>{if(maps.get(phase)===request)maps.delete(phase);});
    }
    let textures;
    try {
        textures=await Promise.all(source.map(phase=>maps.get(phase)));
    } catch(err) {
        if(id===mapTicket){
            console.error(err);
            pair='';
            setStatus('Lighting maps unavailable');
        }
        return;
    }
    if(id!==mapTicket)return;
    releaseMaps(source);
    activePair=a+b;
    setStatus('');
    textures.forEach((tex,i)=>{
        // Match Android's encoded-space blending and premultiplied uploads.
        tex.colorSpace=T.NoColorSpace;
        if(source[i]==='motion'){
            uniforms.response.value=tex;
            return;
        }
        tex.premultiplyAlpha=i>=2;
        tex.anisotropy=4;
        uniforms[['base0','base1','leaf0','leaf1'][i]].value=tex;
    });
    updateTime();
}
function updateTime() {
    const h=Number($('hour').value), m=Math.round(h*60);
    $('time').value=[Math.floor(m/60),m%60].map(v=>String(v).padStart(2,'0')).join(':');
    if(!model)return;
    const frames=model.userData.timeline;
    const j=Math.max(1,frames.findIndex(f=>h<=f.hour)), i=j-1;
    const a=frames[i],b=frames[j],t=(h-a.hour)/(b.hour-a.hour);
    light.position.copy(vec(a.sun).lerp(vec(b.sun),t).normalize().multiplyScalar(58));
    light.color.copy(rgb(a.color).lerp(rgb(b.color),t));
    light.intensity=T.MathUtils.lerp(a.power,b.power,t);
    ambient.color.copy(rgb(a.sky).lerp(rgb(b.sky),t));
    ambient.intensity=2.25*T.MathUtils.lerp(a.gain,b.gain,t)+.42;
    scene.background=ambient.color.clone().multiplyScalar(.75);
    const dim=1.18-Math.min(1,light.intensity/7);
    lamps.forEach(lamp=>lamp.intensity=lamp.userData.energy*.16*dim);
    model.traverse(o=>{if(o.isMesh)o.material.emissiveIntensity=(o.material.userData.glow||0)*dim;});
    for (const {gradient,bands} of gradients) {
        for(let k=0;k<gradient.stops.length;k++){
            bands[k].fromArray(gradient.colors[i][k]).lerp(rgb(gradient.colors[j][k]),t);
        }
    }
    const nextPair=phases[i]+phases[j];
    if(nextPair===activePair) {
        uniforms.blend.value=t;
        uniforms.sun.value.set(T.MathUtils.lerp(darkness[i],darkness[j],t),Math.sin((h-12)*Math.PI/12));
    }
    if(pair!==nextPair) {
        pair=nextPair;
        loadMaps(phases[i],phases[j]);
    }
    engine.shadowMap.needsUpdate=true;
    dirty=true;
}
function frame(now) {
    requestAnimationFrame(frame);
    const dt=Math.min(.1,(now-last)/1000);
    last=now;
    if(!model||document.hidden)return;
    controls.update();
    if(!playing&&!dirty)return;
    if(playing)elapsed+=dt;
    for(const {pivot,axis,speed} of spinning)pivot.setRotationFromAxisAngle(axis,elapsed*speed);
    uniforms.clock.value=elapsed;
    const dot=camera.getWorldDirection(new T.Vector3()).dot(homeDir);
    // The light maps are valid close to the reference camera. Fade to
    // the studio materials before the backs of buildings become visible.
    const alignment=T.MathUtils.smoothstep(dot,.982,.99996);
    const air=scene.background;
    uniforms.air.value.set(air.r,air.g,air.b,wire?1:alignment);
    uniforms.projectionWeight.value=baked&&!wire&&activePair?alignment:0;
    if(playing && spinning.length && uniforms.projectionWeight.value<1)engine.shadowMap.needsUpdate=true;
    engine.render(scene,camera);
    dirty=false;
}
function pressed(id,on){$(id).setAttribute('aria-pressed',String(on));dirty=true;}
$('place').onchange=e=>location.hash=e.target.value;
$('hour').oninput=updateTime;
$('reset').onclick=()=>reset();
$('play').onclick=()=>{
    playing=!playing;
    $('play').textContent=playing?'Ⅱ':'▶';
    $('play').setAttribute('aria-label',playing?'Pause':'Play');
    dirty=true;
};
$('wire').onclick=()=>{
    wire=!wire;pressed('wire',wire);
    model?.traverse(o=>{if(o.isMesh)o.material.wireframe=wire;});
    engine.shadowMap.needsUpdate=true;
};
$('bake').onclick=()=>{baked=!baked;pressed('bake',baked);};
for(const name of ['landscape','portrait']) $(name).onclick=()=>{
    if(wide===(name==='landscape'))return;
    wide=!wide;
    pressed('portrait',!wide);pressed('landscape',wide);
    openScene();
};
window.addEventListener('keydown',e=>{
    if($('stage').hidden||['INPUT','SELECT'].includes(e.target.tagName))return;
    if(e.key==='Escape')location.hash='';
    if(e.key==='r')reset();
    if(e.key==='w')$('wire').click();
    if(e.code==='Space'){e.preventDefault();$('play').click();}
});
pressed('portrait',!wide);
pressed('landscape',wide);
window.addEventListener('hashchange',openScene);
openScene();
