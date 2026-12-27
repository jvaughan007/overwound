import {NodeIO} from '@gltf-transform/core';import {EXTMeshoptCompression,KHRMeshQuantization,ALL_EXTENSIONS} from '@gltf-transform/extensions';import {dedup,weld,reorder,quantize,prune} from '@gltf-transform/functions';import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer';
await MeshoptEncoder.ready;await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
for(const [i,o,pat] of [['out/world_raw.glb','public/assets/world.glb',/.*/],['out/cars_raw.glb','public/assets/cars.glb',/^(NORMAL|TEXCOORD|COLOR)/]]){
 const d=await io.read(i);
 for(const m of d.getRoot().listMeshes())for(const p of m.listPrimitives()){const n=p.getMaterial()?.getName().replace(/\.\d+$/,'');
  if(i.includes('world')&&['gloss','plain','soft','metal','ivory','glass','glow'].includes(n))p.setAttribute('TEXCOORD_0',p.getAttribute('TEXCOORD_1')); // untextured: drop uv0 data
  if(i.includes('world')&&(n==='glow'||n==='glass')){p.setAttribute('TEXCOORD_0',null);p.setAttribute('TEXCOORD_1',null)}}
 await d.transform(dedup({propertyTypes:['Accessor']}),weld(),reorder({encoder:MeshoptEncoder,target:'size'}),quantize({pattern:pat,quantizePosition:16,quantizeTexcoord:16,quantizeNormal:10,quantizeColor:8}),prune({keepAttributes:true,keepLeaves:true,propertyTypes:['Accessor']}));
 d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});await io.write(o,d);
 let v=0,t=0;for(const m of d.getRoot().listMeshes())for(const p of m.listPrimitives()){v+=p.getAttribute('POSITION').getCount();t+=p.getIndices().getCount()/3}console.log(o,v,t)}
