import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const $ = id => document.getElementById(id);
const catalog = await (await fetch('/catalog.json')).json();
for (const {id,name,description} of catalog) {
    const tile = document.createElement('a');
    tile.href = '#' + id;
    tile.innerHTML = '<figure><img width="580" height="796" alt=""></figure><h2></h2><small></small>';
    tile.querySelector('h2').textContent = name;
    tile.querySelector('small').textContent = description;
    $('tiles').append(tile);
    $('place').add(new Option(name,id));
    tile.querySelector('img').src = '/thumb/' + id;
}

let engine, controls, scene, camera, model, light, ambient, depthTarget;
let wide=innerWidth>innerHeight, wire=false, playing=true, baked=true, token=0, elapsed=0, last=0;
let lamps=[], spinning=[], maps=[], pair='', mapTicket=0, dirty=true;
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
    const coastal=model.userData.key==='wind';
    const zoom=projector?1:wide?1.035:coastal?1.065:1.11;
    const aspect=projector?w/h:wide?Math.max(1.33,Math.min(2.2,innerWidth/innerHeight)):9/20;
    const viewWidth=Math.min(w,h*aspect)/zoom, viewHeight=viewWidth/aspect;
    const y = projector ? 0 : wide ? .045*(h-viewHeight)/2
        : -(coastal ? .35 : .78)*h*(zoom-1)/(2*zoom);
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
    maps.forEach(tex=>tex.dispose()); maps=[];
    if (!model) return;
    scene.remove(model);
    const materials = new Set();
    model.traverse(obj=>{
        if(obj.isMesh){ obj.geometry.dispose(); materials.add(obj.material); }
    });
    materials.forEach(mat=>mat.dispose());
    depthTarget?.dispose();
    model=null;spinning=[];
}

async function openScene() {
    const site=catalog.find(item=>item.id===location.hash.slice(1));
    const ticket=++token;
    $('gallery').hidden=!!site;
    $('stage').hidden=!site;
    dispose();
    if(!site) {document.title='Flux · Landscapes';return;}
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
        scene.add(model);
        reset(true);
        prepare();
        reset();
        updateTime();
        setStatus('');
        dirty=true;
    } catch(err) {
        if(ticket!==token)return;
        console.error(err);
        dispose();
        setStatus('Could not load '+site.name+'. Run python viewer/serve.py --export '+site.id+' and check WebGL 2 support.');
    }
}

function prepare() {
    const {hubs,lights}=model.userData;
    const axis=new T.Vector3(.95106,0,-.30902).normalize();
    spinning=hubs.map((p,i)=>{
        const pivot=new T.Group();
        pivot.position.copy(vec(p));
        model.add(pivot);
        return {pivot,axis,speed:.26+i*.041};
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
        crop:{value:wide?0:.22}, frontDepth:{value:depthTarget.depthTexture},
        projector:{value:new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)},
        base0:{value:null},base1:{value:null},leaf0:{value:null},leaf1:{value:null}
    };
    const seen=new Set();
    for(const obj of meshes) {
        const mat=obj.material;
        const backdrop=/Sky gradient|^Range |Solar limb/.test(mat.name);
        obj.castShadow=!backdrop && !mat.transparent && mat.name!=='Fjord';
        obj.receiveShadow=!backdrop;
        if(seen.has(mat))continue;
        seen.add(mat);
        const water=/Fjord|Spillway|Foam/.test(mat.name);
        const wind=obj.userData.plant;
        const rotor=obj.userData.rotor>=0;
        mat.wireframe=wire;
        if(rotor)continue;
        const grain=mat.userData.grain || [1,1,1];
        const dark=mat.userData.dark || mat.color.toArray();
        const noise=!!mat.userData.grain && !backdrop;
        mat.customProgramCacheKey=()=>[wind,water,noise,backdrop,mat.name==='Spillway'].join('-');
        mat.onBeforeCompile=shader=>{
            Object.assign(shader.uniforms,uniforms,{grain:{value:vec(grain)},shade:{value:rgb(dark)}});
            shader.vertexShader='varying vec4 bakeCoord; varying vec3 site; uniform mat4 projector; uniform float clock;\n'+
                shader.vertexShader.replace('#include <begin_vertex>', `
                    #include <begin_vertex>
                    site=(modelMatrix*vec4(position,1.)).xyz;
                    bakeCoord=projector*vec4(site,1.);
                    ${wind?'transformed.x+=.017*sin(clock*1.47+dot(site,vec3(.41,.63,.57)))*(.61+.39*sin(site.y*4.));':''}
                    ${water?'transformed.y+=.018*sin(3.*site.z+clock*1.6+site.x);':''}
                `);
            shader.fragmentShader=`
                varying vec4 bakeCoord;
                varying vec3 site;
                uniform sampler2D frontDepth,base0,base1,leaf0,leaf1;
                uniform float blend,projectionWeight,crop,clock;
                uniform vec3 grain,shade;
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
            `).replace('#include <colorspace_fragment>',`
                vec3 uvw=bakeCoord.xyz/bakeCoord.w*.5+.5;
                vec2 st=uvw.xy;
                ${backdrop?'gl_FragColor.rgb=mix(shade,diffuse,clamp(.35+site.y*.04,0.,1.));':''}
                if(projectionWeight>0. && all(greaterThan(st,vec2(0.))) && all(lessThan(st,vec2(1.)))) {
                    float diff=uvw.z-texture2D(frontDepth,st).x;
                    // At the exact camera, multisample edges may straddle a depth jump.
                    float visibility=1.-smoothstep(.00019,.001,abs(diff))*(1.-smoothstep(.991,1.,projectionWeight));
                    ${water?'st.x+=.0014*sin(site.z*9.+clock*1.7+site.x); st.y+=.001*cos(site.x*9.+site.z*4.-clock*1.3);':''}
                    ${mat.name==='Spillway'?'st.y+=.006*sin(site.y*4.+clock*7.+site.x);':''}
                    vec3 light=mix(texture2D(base0,st).rgb,texture2D(base1,st).rgb,blend);
                    vec2 canopy=vec2(st.x,st.y/(1.-crop));
                    vec4 foliage=mix(texture2D(leaf0,canopy),texture2D(leaf1,canopy),blend);
                    if(canopy.y<=1.)light=mix(light,foliage.rgb,foliage.a);
                    gl_FragColor.rgb=mix(gl_FragColor.rgb,light,projectionWeight*visibility);
                }
                #include <colorspace_fragment>
            `);
        };
    }
}

const phases=['night','night','dawn','day','evening','dusk','night','night'];
async function loadMaps(a,b) {
    const id=++mapTicket;
    const key=model.userData.key;
    const loader=new T.TextureLoader();
    const source=[a,b,a+'-plants',b+'-plants'];
    const textures=await Promise.all(source.map(phase=>loader.loadAsync('/map/'+key+'/'+phase)));
    if(id!==mapTicket){textures.forEach(t=>t.dispose());return;}
    maps.forEach(t=>t.dispose());
    maps=textures;
    activePair=a+b;
    setStatus('');
    textures.forEach((tex,i)=>{
        tex.colorSpace=T.SRGBColorSpace;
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
    const nextPair=phases[i]+phases[j];
    if(nextPair===activePair)uniforms.blend.value=t;
    if(pair!==nextPair) {
        pair=nextPair;
        loadMaps(phases[i],phases[j]).catch(err=>{
            if(model && pair===nextPair) {
                console.error(err);
                pair='';
                setStatus('Lighting maps unavailable');
            }
        });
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
    uniforms.projectionWeight.value=baked&&!wire&&maps.length?T.MathUtils.smoothstep(dot,.79,.9999):0;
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
