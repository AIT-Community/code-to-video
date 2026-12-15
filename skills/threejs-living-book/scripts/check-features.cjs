// Supplement the project's live official-run verifier. Never create a receipt here.
const path=require('node:path'),fs=require('node:fs')
const read=f=>fs.readFileSync(f,'utf8')
const json=f=>JSON.parse(read(f).replace(/^\uFEFF/,''))
// Reviewed scope is keyed by exact upstream content. Review original render and source
// before adding an entry. One combined example may have several distinct markers.
const scope={
 "r187/webgpu_color_grading/cb736f3362092ffbd1d713d18d2b78a530d293a85d4e665622f66cb724e0658a":{
 "color.grade": [
  "const cube = exportCubeFormat( grading.generate3DLUTData(), grading.lutSize );"
 ]
},
 "r187/webgpu_lights_clustered_city/dd45526e9da82fa7764e118ae5feefe3050f0d5f6b2e0de9d747ebd67f47440e":{
 "tram.body": [
  "tram.name = 'Tram';",
  "tram.add( body, glazing, roof );",
  "tram.add( axle );"
 ],
 "tram.motion": [
  "trams[ i ].position.z = ( i * 96 + elapsed * 4 + 55 ) % LENGTH - LENGTH / 2;"
 ],
 "tram.rails": [
  "addBox( details, x, 0.025, 0, 0.08, 0.05, LENGTH, 0xa5b6cb );"
 ],
 "station.platform": [
  "addBox( buildings, side * 9.8, 0.5, z, 2.5, 0.7, 7, 0x697488 );"
 ],
 "street.lamp": [
  "addBox( details, side * 8.4, 2.95, light.position.z, 0.1, 5.9, 0.1, 0x69788c );"
 ]
},
 "r187/webgl_loader_vdb/3f38888d4e6a6ac71eb12fc27106c9e7d19e8276918748d18761f44cc05efca0":{
  "cloud.volume":["float density( vec3 p )","ac.a += ( 1.0 - ac.a ) * d;"]
 }
}
function match(wanted,cases,reviewed=scope){
 if(!wanted.length||new Set(wanted).size!==wanted.length)throw Error('缺少或重复分项')
 const found=[],miss=[]
 for(const feature of wanted){
  const item=Object.entries(cases).find(([id,c])=>{
   const covered=reviewed[c.revision+'/'+id+'/'+c.sha]
   return c.role==='adopt'&&covered&&Object.hasOwn(covered,feature)&&covered[feature].length
  })
  if(!item){miss.push(feature);continue}
  const [id,c]=item,marks=reviewed[c.revision+'/'+id+'/'+c.sha][feature]
  found.push({feature,id,c,marks})
 }
 if(miss.length)throw Error('未覆盖，暂停这些改动：'+miss.join(', '))
 return found
}
function verify(root,buildDir,metaFile,features){
 const catalog=json(path.join(root,'sources/current/cases.json'))
 const rows=match(features,catalog)
 // The original suite checks latest release, adopted module and consumer, hashes and frames.
 require(path.resolve(root,'tools/official-run.cjs'))([],metaFile==='-'?undefined:json(metaFile))
 for(const {feature,id,c,marks} of rows){
  const src=read(path.join(root,c.source))
  const local=metaFile==='-'?src:read(path.join(buildDir,c.module))
  if(!marks.every(t=>src.includes(t)&&local.includes(t)))throw Error('缺少对应实现 '+feature)
  console.log(feature,id,c.revision,metaFile==='-'?'已试跑，尚未检查接入':'已核对接入')
 }
}
module.exports={match,verify}
if(require.main===module){
 const [root,buildDir,metaFile,...features]=process.argv.slice(2)
 try{verify(root,buildDir,metaFile,features)}catch(e){console.error(e.message);process.exitCode=1}
}
