const assert=require("node:assert/strict");const {latest,affiliate,safeImage,shortTitle,priceText,card}=require("./app.js");
const rows=require("./products.json");
assert(Array.isArray(rows));assert(rows.length>=2);assert(latest(rows).length<=10);
const sorted=latest(rows);for(let i=1;i<sorted.length;i++)assert(Date.parse(sorted[i-1].published_at)>=Date.parse(sorted[i].published_at));
const sample={video_id:"abcdefghijk",published_at:"2026-01-01T00:00:00Z",title:"test",product:"test",description:"test",status:"published",affiliate_url:"https://link.coupang.com/a/example",image_type:"video_preview",image_url:"https://i.ytimg.com/vi/abcdefghijk/hqdefault.jpg"};
assert.equal(latest(Array.from({length:14},(_,i)=>({...sample,product:"item"+i,published_at:new Date(Date.UTC(2026,0,1,i)).toISOString()}))).length,10);
assert.equal(latest([sample,{...sample,status:"draft",product:"other"}]).length,1);assert.equal(latest([sample,sample]).length,1);
assert.equal(affiliate("https://link.coupang.com.evil.example/a/x"),false);assert.equal(affiliate("https://link.coupang.com/a/jlKw8wEKqG"),true);
assert.equal(safeImage({...sample,image_url:"https://evil.example/image.jpg"}),null);assert.equal(safeImage(sample),sample.image_url);
assert.equal(safeImage({...sample,image_type:"authorized_product_photo",image_rights_verified:true,image_url:"images/../secret.jpg"}),null);
assert.equal(shortTitle({title:"[광고] 손 시릴 때 쥐면 따뜻해지는 손난로 1만4천원"}),"손 시릴 때 쥐면 따뜻해지는 손난로…");
assert.equal(shortTitle({title:"[광고] 긴 제목",short_title:"충전식 손난로"}),"충전식 손난로");
assert.equal(shortTitle({title:"LED 돋보기 손톱깎이"}),"LED 돋보기 손톱깎이");
assert.equal(shortTitle({title:"[ 협찬 ] 무선 청소기"}),"무선 청소기");
assert.equal(shortTitle({title:"가".repeat(30)}).length,23);
assert.equal(priceText({price:14000}),"14,000원");
assert.equal(priceText({price:"12,830원"}),"12,830원");
assert.equal(priceText({}),null);
assert.equal(priceText({price:0}),null);
assert.equal(priceText({price:"문의"}),null);
// Card links: the product photo and the product name must open the same Coupang URL as the CTA.
function fakeNode(tag){const n={tag,children:[],attrs:{},className:"",textContent:"",href:"",target:"",rel:"",src:"",alt:"",title:"",append(...kids){n.children.push(...kids);},setAttribute(k,v){n.attrs[k]=v;},addEventListener(){}};return n;}
const descendants=(n,out=[])=>{for(const c of n.children||[]){out.push(c);descendants(c,out);}return out;};
global.document={createElement:(tag)=>fakeNode(tag)};
try{
  for(const row of latest(rows)){
    const c=card(row);const thumb=c.children[0];const body=c.children[1];
    assert.equal(thumb.tag,"a","product photo is a link");assert.equal(thumb.className,"thumb");
    assert.equal(thumb.href,row.affiliate_url);assert.equal(thumb.target,"_blank");assert.equal(thumb.rel,"sponsored noopener noreferrer");
    assert.ok(affiliate(thumb.href));assert.ok(thumb.children.some(n=>n.tag==="img"),"photo sits inside the Coupang link");
    assert.ok(thumb.children.some(n=>n.className==="badge"),"badge stays in the photo area");
    const h3=body.children.find(n=>n.tag==="h3");const name=h3.children[0];
    assert.equal(name.tag,"a","product name is a link");assert.equal(name.href,row.affiliate_url);assert.ok(affiliate(name.href));
    assert.equal(name.target,"_blank");assert.equal(name.rel,"sponsored noopener noreferrer");
    assert.equal(name.textContent,shortTitle(row));assert.equal(h3.title,row.product||row.title);
    const cta=body.children.find(n=>n.tag==="a"&&n.className==="cta");const watch=body.children.find(n=>n.tag==="a"&&n.className==="watch");
    assert.equal(cta.href,row.affiliate_url);assert.equal(watch.href,"https://www.youtube.com/shorts/"+row.video_id);
    assert.ok(!descendants(thumb).includes(watch)&&!descendants(name).includes(watch),"shorts link is never inside a Coupang link");
  }
  const sample=latest(rows)[0];const noPhoto=card({...sample,image_type:"video_preview",image_url:"https://evil.example/thumb.jpg"});
  assert.equal(noPhoto.children[0].tag,"a");assert.equal(noPhoto.children[0].children[0].className,"noimg");assert.equal(noPhoto.children[0].href,sample.affiliate_url);
}finally{delete global.document;}
console.log("Shop catalog checks passed");