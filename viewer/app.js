import { createDashboard } from './dashboard.js';
import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const $ = id => document.getElementById(id);
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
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
    tile.style.setProperty('--delay',Math.min(tiles.length,7)*19+'ms');
    tiles.push(tile);
    group.append(new Option(name,id));
}
for (const [name,{tiles,tab}] of collections) {
    const count=document.createElement('span');
    count.textContent=tiles.length;
    tab.append(name,count);
}
function showCollection(name='Houses') {
    if ($('tiles').dataset.collection === name) return;
    const previous=$('collections').querySelector('[aria-pressed=true]');
    const next=collections.get(name).tab;
    if (previous && !$('gallery').hidden && !reduceMotion.matches) {
        // Move just the selection, leaving the labels and counts stationary.
        const offset=previous.offsetLeft-next.offsetLeft;
        const scale=previous.offsetWidth/next.offsetWidth;
        next.animate([
            {transform:`translateX(${offset}px) scaleX(${scale})`},
            {transform:'none'}
        ],{duration:310,easing:'cubic-bezier(.2,.82,.25,1)',pseudoElement:'::before'});
    }
    for (const [key,{tab}] of collections) tab.setAttribute('aria-pressed',String(key===name));
    $('tiles').dataset.collection=name;
    $('tiles').replaceChildren(...collections.get(name).tiles);
}
showCollection();

let engine, controls, scene, camera, model, light, ambient, depthTarget;
const dashboard = createDashboard();
let wide=false, wire=false, playing=!reduceMotion.matches, baked=true, token=0, elapsed=0, last=0;
let lamps=[], spinning=[], movingCasters=[], gradients=[], pair='', mapTicket=0, dirty=true;
const maps = new Map();
let homeDir, homeEye, uniforms, vehicle, activePair='';
const vec = arr => new T.Vector3(...arr);
const rgb = arr => new T.Color(...arr);
function setStatus(message, loading=false) {
    $('stage').classList.toggle('loading',loading);
    $('stage').classList.toggle('failed',!!message && !loading && !model);
    $('status').textContent = message;
}

function init() {
    if (engine) return;
    engine = new T.WebGLRenderer({antialias:true, powerPreference:'high-performance'});
    engine.setPixelRatio(Math.min(devicePixelRatio,1.6));
    engine.shadowMap.enabled=true;
    engine.shadowMap.type=T.PCFSoftShadowMap;
    engine.shadowMap.autoUpdate=false;
    engine.toneMapping=T.ACESFilmicToneMapping;
    engine.toneMappingExposure=1.05;
    $('viewport').append(engine.domElement,dashboard);
    camera=new T.PerspectiveCamera(30,1,2,1200);
    controls=new OrbitControls(camera,engine.domElement);
    controls.minDistance=3;
    controls.maxDistance=700;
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
    window.addEventListener('resize',()=>{
        if(!model)return;
        setLens(false);
        resize();
    });
    requestAnimationFrame(frame);
}

function resize() {
    if(!model) return;
    const aspect=camera.aspect;
    $('guide').hidden=wide;
    dashboard.hidden=wide || $('guide').getAttribute('aria-pressed')!=='true';
    // Keep the dashboard and its dock clear of the studio controls. Use
    // the gutters on desktop, or reserve space above and below on a phone.
    const space=innerWidth-innerHeight*aspect;
    const gutters=!wide && space>=462;
    $('stage').classList.toggle('gutters',gutters);
    $('stage').classList.toggle('narrow',gutters && space<590);
    $('stage').classList.toggle('inset',!gutters && !dashboard.hidden);
    const h=Math.max(1,Math.round(Math.min(innerWidth/aspect,$('viewport').clientHeight)));
    const w=Math.round(h*aspect);
    engine.setSize(w,h);
    dashboard.style.width=w+'px';
    dashboard.style.height=h+'px';
    // OrbitControls scales drag angles by canvas height. A narrow landscape
    // preview should still allow small adjustments to the camera.
    controls.rotateSpeed=.57*Math.min(h/480,1);
    dirty=true;
}
function setLens(projector) {
    const {span:[w,h],focal}=model.userData;
    // The projection texture spans the whole Blender frame. The settled app
    // camera crops it to a phone or a horizontal screen with a little overscan.
    const lens=Number($('lens').value);
    const zoom=projector?1:1+lens*(wide ? .12 : .18);
    const aspect=projector?w/h:wide?Math.max(1.33,Math.min(21/9,innerWidth/innerHeight)):9/20;
    const viewWidth=Math.min(w,h*aspect)/zoom, viewHeight=viewWidth/aspect;
    const x = !projector && wide ? model.userData.shift*viewWidth*Math.min(1,lens) : 0;
    const y = projector ? 0 : wide ? model.userData.bias*(h-zoom*viewHeight)/2
        : model.userData.portraitBias*viewHeight*.09*Math.min(1,lens);
    // Match the vertical sensor fit, including the off-centre Android crop.
    camera.fov=T.MathUtils.radToDeg(2*Math.atan(viewHeight/(2*focal)));
    camera.setViewOffset(viewWidth,viewHeight,-x,-y,viewWidth,viewHeight);
    camera.updateProjectionMatrix();
}

function reset(projector=false) {
    if(!model)return;
    const {eye,target}=model.userData;
    // Clear residual drag damping before restoring the exact Blender transform.
    controls.enableDamping=false;
    controls.update();
    controls.enableDamping=true;
    camera.position.copy(vec(eye));
    controls.target.copy(vec(target));
    setLens(projector);
    camera.lookAt(controls.target);
    controls.update();
    camera.updateMatrixWorld();
    homeDir=camera.getWorldDirection(new T.Vector3());
    homeEye=camera.position.clone();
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
    model=null;spinning=[];movingCasters=[];gradients=[];vehicle=null;
}

let galleryScroll=0;
async function openScene() {
    const site=catalog.find(item=>item.id===location.hash.slice(1));
    const ticket=++token;
    if(site && !$('gallery').hidden) galleryScroll=scrollY;
    const returning=!site && !$('stage').hidden;
    $('gallery').hidden=!!site;
    $('stage').hidden=!site;
    dispose();
    if(!site) {
        document.title='Flux · Landscapes';
        if(returning) {
            scrollTo(0,galleryScroll);
            const tile=$('tiles').querySelector('a[href="#'+CSS.escape($('place').value)+'"]');
            tile?.focus({preventScroll:true});
            tile?.scrollIntoView({block:'nearest'});
        }
        return;
    }
    showCollection(site.collection ?? 'Energy');
    $('place').value=site.id;
    document.title=site.name+' · Flux';
    $('guide').hidden=wide;
    setStatus('Loading '+site.name+'…',true);
    try {
        init();
        const key=site.id+(wide?'-wide':'');
        const gltf=await new GLTFLoader().loadAsync('/model/'+key);
        if(ticket!==token)return;
        model=gltf.scene;
        model.userData.key=key;
        model.userData.city=site.collection==='Cities';
        if(!model.userData.focal || Math.abs(model.userData.focal-site.perspectiveDistance)>.01)
            throw new Error('Re-export the perspective camera for '+site.id);
        model.userData.bias=site.landscapeBias ?? .045;
        model.userData.shift=site.landscapeShift ?? -.04;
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
    const beacon=place==='beacon', receiver=place==='csp', towerLights=place==='paris';
    // Coordinates of the physical sources, projected with the Blender lens.
    const project=(x,d,z)=>{
        const c=Math.cos(Math.PI/5),s=Math.sin(Math.PI/5);
        const p=new T.Vector3(c*x+s*d,z,s*x-c*d).applyMatrix4(camera.matrixWorldInverse);
        const scale=-model.userData.focal/p.z;
        return new T.Vector2(p.x*scale,p.y*scale);
    };
    const heat=project(0,0,11.81).y;
    const stack=project(3.37,7.25,12.321);
    const plume={
        geothermal:[.39,.48,7.6,project(.17,9.26,4.12).y],
        coal:[-.84,.36,1.92*stack.x/3.37,stack.y],
        nuclear:[-.4,.34,3.1,project(-6.6,8.5,5.32).y,project(-1.95,10.2,6.63).y]
    }[place];
    if(model.userData.vehicle) {
        const {path,seconds}=model.userData.vehicle;
        const [from,rest,to]=path.map(vec);
        const pivot=new T.Group();
        pivot.position.copy(rest);
        model.add(pivot);
        vehicle={pivot,from,rest,to,seconds,start:rest.distanceTo(from)/from.distanceTo(to)};
    }
    const hasCanopy=!city && place!=='offshore' && place!=='wave';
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
        if(obj.material.name==='Solar limb')obj.userData.sunset=obj.position.clone();
        if(obj.userData.vehicle) {
            // The moving meshes need their own live material, even where
            // their paint is shared with a stationary building or tower.
            obj.material=obj.material.clone();
            obj.material.alphaHash=true;
            vehicle.pivot.attach(obj);
        } else if(obj.userData.rotor>=0) {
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
        lamp.userData.powers=bulb?.[3];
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
    if(vehicle)vehicle.pivot.visible=false;
    scene.overrideMaterial=depth;
    engine.setRenderTarget(depthTarget);
    engine.render(scene,camera);
    engine.setRenderTarget(null);
    scene.overrideMaterial=null;
    for(const {pivot} of spinning)pivot.visible=true;
    if(vehicle)vehicle.pivot.visible=true;
    depth.dispose();
    uniforms={
        clock:{value:elapsed}, blend:{value:0}, projectionWeight:{value:0},
        air:{value:new T.Vector4()}, response:{value:null}, sun:{value:new T.Vector2()},
        flow:{value:plume?new T.Vector3(...plume):new T.Vector3()},
        vent:{value:plume?new T.Vector2(plume[3],plume[4]??plume[3]):new T.Vector2()},
        crop:{value:wide?0:.22}, frontDepth:{value:depthTarget.depthTexture},
        travel:{value:new T.Vector2(homeEye.distanceTo(controls.target),0)},
        extent:{value:new T.Vector2(...model.userData.span)},
        cityExtent:{value:new T.Vector2(42.24,44.7).multiplyScalar(model.userData.coverage)},
        optic:{value:project(2.34,.97,7.67)},
        receiverPos:{value:new T.Vector2(heat,(project(0,0,13.518).y-heat)/1.684)},
        projector:{value:new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)},
        base0:{value:null},base1:{value:null},leaf0:{value:null},leaf1:{value:null}
    };
    // Clone a material only when its plant and solid batches need different
    // vertex shaders (for instance a planted branch and a timber beam).
    const moving=new Map();
    const seen=new Set();
    for(const obj of meshes) {
        if(obj.userData.plant || obj.userData.swell) {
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
        const swell=obj.userData.swell;
        const rotor=obj.userData.rotor>=0;
        const glass=mat.name==='PV cells'||mat.name==='Low iron glass';
        mat.wireframe=wire;
        if(rotor || obj.userData.vehicle) {
            if(obj.castShadow)movingCasters.push(obj);
            continue;
        }
        const airlight=mat.userData.airlight;
        if(airlight)mat.color.multiplyScalar(1-airlight.amount);
        const grain=mat.userData.grain || [1,1,1];
        const dark=mat.userData.dark || mat.color.toArray();
        const noise=!!mat.userData.grain && (!backdrop||!!airlight);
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
        mat.customProgramCacheKey=()=>[wind,swell,water,noise,gradient?.stops.length,falls,foam,hasCanopy,!!plume,city,sky,glass,beacon,receiver,towerLights].join('-');
        mat.onBeforeCompile=shader=>{
            const shade=rgb(dark);
            if(airlight)shade.multiplyScalar(1-airlight.amount);
            Object.assign(shader.uniforms,uniforms,haze,{grain:{value:vec(grain)},shade:{value:shade}});
            shader.vertexShader='varying vec4 bakeCoord; varying vec3 site; uniform mat4 projector; uniform float clock,projectionWeight;\n'+
                shader.vertexShader.replace('#include <begin_vertex>', `
                    #include <begin_vertex>
                    site=(modelMatrix*vec4(position,1.)).xyz;
                    bakeCoord=projector*vec4(site,1.);
                    // Vertex coordinates in the review model are quantised.
                    // Express the displacement in metres after dequantisation.
                    float unit=1./length(modelMatrix[0].xyz);
                    ${wind?'transformed.x+=.027*unit*(1.-projectionWeight)*sin(clock*1.47+dot(site,vec3(.41,.63,.57)))*(.61+.39*sin(site.y*4.));':''}
                    ${swell?`
                        // Project the light map at rest, then lift the float itself.
                        vec2 berth=mat2(.809017,.587785,.587785,-.809017)*site.xz;
                        transformed.y+=.065*unit*sin(1.58*clock+dot(berth,vec2(.29,.24)));`:''}
                    ${water?'transformed.y+=.015*unit*(1.-projectionWeight)*sin(1.48*site.z+clock*1.6+.4*site.x);':''}
                `);
            shader.fragmentShader=`
                varying vec4 bakeCoord;
                varying vec3 site;
                uniform vec2 cityExtent, optic, receiverPos, travel;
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
                        float strength = (.87+.18*lee)*(1.-.58*smoothstep(-2.,4.,p.y));
                        float sparkle = smoothstep(.55,.98,wave);
                        return strength*vec3(.024*(lee+crosswind), .033*wave+.016*swell, .017*wave+.037*sparkle);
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
                    ${gradient.stops.length>=3?`
                        gl_FragColor.rgb=mix(gl_FragColor.rgb,bands[2],smoothstep(stops.x,stops.y,elevationFraction));`:''}
                    ${gradient.stops.length===4?`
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
                if(projectionWeight>0. && bakeCoord.w>0. && all(greaterThan(st,vec2(0.))) && all(lessThan(st,vec2(1.)))) {
                    float diff=uvw.z-texture2D(frontDepth,st).x;
                    // At the exact camera, multisample edges may straddle a depth jump.
                    float visibility=1.-smoothstep(.00019,.001,abs(diff))*smoothstep(0.,.12,travel.y);
                    // The sky behind a spire separates much faster than the
                    // street at the pivot. Fade the exposed layers together
                    // before the depth mask itself becomes a second spire.
                    float parallax=abs(1.-travel.x/bakeCoord.w)*travel.y;
                    visibility*=1.-smoothstep(.04,.55,parallax);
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
                        // Use the same flight time and occlusion as the app.
                        vec2 sprayUV=vec2(uvw.x,1.-uvw.y);
                        float mask=texture2D(response,sprayUV).r;
                        float nearest=texelFetch(response,ivec2(sprayUV*vec2(textureSize(response,0))),0).r;
                        float inside=nearest>0. && nearest<.5?smoothstep(.028,.42,mask):0.;
                        ${falls?`
                            float flight=clamp((texture2D(response,sprayUV).g*255.-1.)/253.,0.,1.);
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
                        vec2 centre=receiverPos;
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
                    vec2 mapUV=${city?'(st-.5)*extent/cityExtent+.5':'st'};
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
                    ${towerLights?`
                        float pin=texture2D(response,vec2(uvw.x,1.-uvw.y)).b;
                        if(pin>0. && sun.x>.18){
                            vec2 p=(uvw.xy-.5)*extent*vec2(1.,-1.);
                            float beat=sin(2.14*clock+dot(p,vec2(12.8,7.1)))
                                      +.68*sin(3.41*clock+dot(p,vec2(-8.8,14.9)));
                            light+=vec3(.91,.94,1.)*pin*smoothstep(.83,1.56,beat)*smoothstep(.18,.84,sun.x);
                        }`:''}
                    ${beacon?`
                        vec2 delta=((uvw.xy-.5)*extent-optic)/44.7;
                        float beam=pow(max(0.,cos(clock*.86)),14.);
                        light+=vec3(.48,.24,.062)*beam*exp(-length(delta)*60.)*(.37+sun.x);`:''}
                    ${glass?`
                        float glint=1.-smoothstep(.0,.096,abs(uvw.x+.42*(1.-uvw.y)-.75-.46*sun.y));
                        light+=vec3(.053,.061,.069)*glint*(1.-sun.x);`:''}
                    ${swell?`
                        vec2 floatUV=vec2(uvw.x,uvw.y/(1.-crop));
                        vec4 hull=mix(texture2D(leaf0,floatUV),texture2D(leaf1,floatUV),blend);
                        light=hull.rgb+light*(1.-hull.a);`:''}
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
                                float wave=sin(2.06*clock+p.x*1.46-p.y*.83);
                                vec2 billow=vec2(roll+.48*curl-.74,.76*curl-.38)*scale+vec2(.10,.125)*wave;
                                canopy+=billow*drift/extent;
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
async function loadMotion(key) {
    const file=await fetch('/map/'+key+'/motion');
    if(!file.ok)throw new Error('Unavailable motion map for '+key);
    const data=new Uint8Array(await file.arrayBuffer());
    // Cities with bridge traffic or tower lights have one more channel.
    const channels=data.length/(480*1024);
    if(channels!==2 && channels!==3)throw new Error('Invalid motion map for '+key);
    const response=new T.DataTexture(data,480,1024,channels===3?T.RGBFormat:T.RGFormat);
    // WebGL 2 requires sized storage. Three infers RG8 for two channels
    // but would pass unsized RGB to texStorage2D for the three-channel map.
    if(channels===3)response.internalFormat='RGB8';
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
        const request=phase==='motion'?loadMotion(key):loader.loadAsync('/map/'+key+'/'+phase);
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
    if (!$('stage').classList.contains('loading')) setStatus('');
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
    $('hour').style.setProperty('--progress',h/24*100+'%');
    $('time').value=[Math.floor(m/60),m%60].map(v=>String(v).padStart(2,'0')).join(':');
    if(!model)return;
    const frames=model.userData.timeline;
    const j=Math.max(1,frames.findIndex(f=>h<=f.hour)), i=j-1;
    const a=frames[i],b=frames[j],t=(h-a.hour)/(b.hour-a.hour);
    const shade=T.MathUtils.lerp(darkness[i],darkness[j],t);
    dashboard.dataset.dark=String(shade>=.57);
    light.position.copy(vec(a.sun).lerp(vec(b.sun),t).normalize().multiplyScalar(58));
    light.color.copy(rgb(a.color).lerp(rgb(b.color),t));
    light.intensity=T.MathUtils.lerp(a.power,b.power,t);
    ambient.color.copy(rgb(a.sky).lerp(rgb(b.sky),t));
    ambient.intensity=2.25*T.MathUtils.lerp(a.gain,b.gain,t)+.42;
    scene.background=ambient.color.clone().multiplyScalar(.75);
    // Older review caches only store an evening value.
    const dim=1.18-Math.min(1,light.intensity/7);
    lamps.forEach(lamp=>{
        const {powers,energy}=lamp.userData;
        lamp.intensity=.16*(powers?T.MathUtils.lerp(powers[i],powers[j],t):energy*dim);
    });
    model.traverse(o=>{
        if(!o.isMesh)return;
        if(o.userData.sunset&&a.discOffset){
            o.position.fromArray(a.discOffset).lerp(vec(b.discOffset),t).add(o.userData.sunset);
        }
        const mat=o.material, {airlight:mist,emission,opacity}=mat.userData;
        if(opacity) mat.opacity=T.MathUtils.lerp(opacity[i],opacity[j],t);
        if(mist){
            mat.emissive.fromArray(mist.colors[i]).lerp(rgb(mist.colors[j]),t);
            mat.emissiveIntensity=mist.amount;
        }else if(emission){
            mat.emissive.fromArray(emission[i]).lerp(rgb(emission[j]),t);
            mat.emissiveIntensity=1;
        }else mat.emissiveIntensity=(mat.userData.glow||0)*dim;
    });
    for (const {gradient,bands} of gradients) {
        for(let k=0;k<gradient.stops.length;k++){
            bands[k].fromArray(gradient.colors[i][k]).lerp(rgb(gradient.colors[j][k]),t);
        }
    }
    const nextPair=phases[i]+phases[j];
    if(nextPair===activePair) {
        uniforms.blend.value=t;
        uniforms.sun.value.set(shade,Math.sin((h-12)*Math.PI/12));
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
    if(vehicle) {
        const {pivot,from,to,start,seconds}=vehicle;
        const phase=(start+elapsed/seconds)%1;
        // A free orbit can reveal the ends of the route outside the app crop.
        // Dither the group out together before it wraps to the opposite side.
        const opacity=T.MathUtils.smoothstep(Math.min(phase,1-phase)*seconds,0,.5);
        for(const part of pivot.children)part.material.opacity=opacity;
        pivot.position.lerpVectors(from,to,phase);
    }
    uniforms.clock.value=elapsed;
    // Measure camera travel on the original sensor plane. A pan or
    // dolly can uncover geometry even with no change in view direction.
    const shift=camera.position.clone().sub(homeEye);
    const forward=shift.dot(homeDir);
    const lateral=shift.addScaledVector(homeDir,-forward).length();
    const {focal,span}=model.userData;
    const travel=uniforms.travel.value;
    travel.y=(focal*lateral+Math.max(...span)*.5*Math.abs(forward))/travel.x;
    const alignment=1-T.MathUtils.smoothstep(travel.y,0,12);
    const air=scene.background;
    uniforms.air.value.set(air.r,air.g,air.b,wire?1:alignment);
    uniforms.projectionWeight.value=baked&&!wire&&activePair?alignment:0;
    // At the home lens only the moving parts use live lighting. Leave them
    // out of the static shadow map so a passing train or blade cannot receive
    // a shadow from its earlier position. Orbiting restores live shadows.
    if(movingCasters.length) {
        const live=uniforms.projectionWeight.value<1;
        if(movingCasters[0].castShadow!==live) {
            for(const part of movingCasters)part.castShadow=live;
            engine.shadowMap.needsUpdate=true;
        }
        if(live && playing)engine.shadowMap.needsUpdate=true;
    }
    engine.render(scene,camera);
    // Keep the previous camera out of view until its replacement has lighting.
    if(activePair && $('stage').classList.contains('loading'))setStatus('');
    dirty=false;
}
function pressed(id,on){$(id).setAttribute('aria-pressed',String(on));dirty=true;}
$('place').onchange=e=>location.hash=e.target.value;
$('hour').oninput=updateTime;
$('reset').onclick=()=>reset();
$('lens').onchange=()=>reset();
$('guide').onclick=()=>{
    pressed('guide',$('guide').getAttribute('aria-pressed')!=='true');
    resize();
};
function setPlaying(value) {
    playing=value;
    $('play').setAttribute('aria-label',playing?'Pause':'Play');
    dirty=true;
}
$('play').onclick=()=>setPlaying(!playing);
setPlaying(playing);
reduceMotion.addEventListener('change',()=>{if(reduceMotion.matches)setPlaying(false)});
$('wire').onclick=()=>{
    wire=!wire;pressed('wire',wire);
    model?.traverse(o=>{if(o.isMesh)o.material.wireframe=wire;});
    if(engine)engine.shadowMap.needsUpdate=true;
};
$('bake').onclick=()=>{baked=!baked;pressed('bake',baked);};
for(const name of ['landscape','portrait']) $(name).onclick=()=>{
    if(wide===(name==='landscape'))return;
    wide=!wide;
    pressed('portrait',!wide);pressed('landscape',wide);
    openScene();
};
window.addEventListener('keydown',e=>{
    if($('stage').hidden || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey)return;
    if(e.key==='Escape'){location.hash='';return;}
    if(['INPUT','SELECT'].includes(e.target.tagName))return;
    if(e.key==='r')reset();
    if(e.key==='w')$('wire').click();
    if(e.code==='Space' && !e.target.closest('button')){e.preventDefault();$('play').click();}
});
pressed('portrait',!wide);
pressed('landscape',wide);
window.addEventListener('hashchange',()=>{
    if(document.startViewTransition && !reduceMotion.matches) {
        // Snapshot the controls only. A first Blender export can take seconds.
        document.startViewTransition(()=>{openScene()});
    } else openScene();
});
updateTime();
openScene();
