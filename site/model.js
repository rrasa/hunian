// Exact interventional SHAP on log-price. For a symmetric tree, each
// observation's leaf index captures every decision threshold in that tree.
// Reference frequencies are the training weights stored by CatBoost.
export function predict(model,x,explain=false){
 let score=model.bias,base=score,values=x.map(()=>0)
 const fact=[1,1,2,6,24,120,720]
 for(const [splits,leaves,weights] of model.trees){
   let leaf=0
   splits.forEach(([f,b],j)=>{if(x[f]>b)leaf|=1<<j})
   score+=leaves[leaf]
   if(!explain)continue
   const ids=[...new Set(splits.map(a=>a[0]))],d=ids.length,n=1<<d
   const bits=ids.map(id=>splits.reduce((mask,[f],j)=>id===f?mask|(1<<j):mask,0))
   const v=new Float64Array(n),sizes=new Int8Array(n),total=weights.reduce((a,b)=>a+b)
   for(let m=0;m<n;m++){
     let mask=0
     for(let i=0;i<d;i++)if(m&(1<<i)){mask|=bits[i];sizes[m]++}
     for(let r=0;r<weights.length;r++)if(weights[r])v[m]+=weights[r]*leaves[(leaf&mask)|(r&~mask)]/total
   }
   base+=v[0]
   ids.forEach((id,i)=>{
     for(let m=0;m<n;m++)if(!(m&(1<<i))){
       const k=sizes[m]
       values[id]+=(v[m|(1<<i)]-v[m])*fact[k]*fact[d-k-1]/fact[d]
     }
   })
 }
 return {price:Math.exp(score),score,base,values}
}
