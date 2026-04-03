const fs = require('fs');
const html = fs.readFileSync('obsidian_thoughts_hand_tracked1.html', 'utf8');
const js = html.split('<script>')[1].split('</script>')[0];
const vm = require('vm');
const context = {
  window: { innerWidth: 800, innerHeight: 600, devicePixelRatio: 1, addEventListener: ()=>{} },
  document: {
    getElementById: () => ({
      getContext: ()=>({
        clearRect: ()=>{}, fillStyle: null, shadowColor: null, shadowBlur: null, globalAlpha: 1,
        beginPath: ()=>{}, moveTo: ()=>{}, lineTo: ()=>{}, arcTo: ()=>{}, closePath: ()=>{},
        fill: ()=>{}, stroke: ()=>{}, restore: ()=>{}, save: ()=>{}, arc: ()=>{},
        measureText: ()=>({width:10}), fillText: ()=>{}
      }),
      width: 800, height: 600,
      style: {}, classList: { toggle: ()=>{}, remove: ()=>{}, add: ()=>{} },
      appendChild: ()=>{},
      children: []
    }),
    createElement: ()=>({ style: {}, classList: { toggle: ()=>{}, add: ()=>{}, remove: ()=>{} } })
  },
  requestAnimationFrame: (f)=>{ try { f(); } catch(e){ console.log('RAF ERROR', e.stack); }},
  THREE: {
    Scene: class { add(){} },
    PerspectiveCamera: class { position={z:16}; updateProjectionMatrix(){} },
    WebGLRenderer: class { setPixelRatio(){} setSize(){} setClearColor(){} setClearAlpha(){} render(){} },
    Vector3: class { set(){}; project(){}; lerp(){}; copy(){} },
    Color: class { setHex(){} },
    BufferGeometry: class { setAttribute(){} setDrawRange(){} },
    BufferAttribute: class { constructor(a,b){this.a=a;this.b=b;} },
    Points: class {}, PointsMaterial: class {},
    Group: class { add(){} rotation={x:0,y:0} },
    Mesh: class { constructor(){this.position=new context.THREE.Vector3(); this.scale=new context.THREE.Vector3(); this.material={opacity:1};} getWorldPosition(){} },
    SphereGeometry: class {}, MeshBasicMaterial: class {},
    LineSegments: class {}, LineBasicMaterial: class {},
    AdditiveBlending: 1
  },
  setTimeout: ()=>{},
  clearTimeout: ()=>{},
  console: console,
  Math: Math,
  Array: Array,
  Float32Array: Float32Array,
  devicePixelRatio: 1
};
vm.createContext(context);
try {
  vm.runInContext(js, context);
  console.log("No syntax or global init errors.");
} catch(e) {
  console.log("RUNTIME ERROR:", e.stack);
}
