const {match}=require('./check-features.cjs'),a=require('node:assert/strict')
// Synthetic tests only. These fixtures cannot be used by the CLI verifier.
const c={both:{role:'adopt',revision:'test',sha:'abc'}}
const table={'test/both/abc':{'cloud.volume':['density'],'terrain.rock':['rock']}}
a.equal(match(['terrain.rock','cloud.volume'],c,table).length,2)
for (const f of [[],['cloud.volume','terrain.snow'],['terrain.rock','terrain.rock']])a.throws(()=>match(f,c,table))
for(const changes of [{role:'study'},{revision:'old'},{sha:'wrong'}])a.throws(()=>match(['cloud.volume'],{both:{...c.both,...changes}},table))
console.log('7 scope tests passed')
