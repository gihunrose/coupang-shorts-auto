const assert=require("node:assert/strict");const {latest,affiliate,safeImage,shortTitle,priceText,card,episodeNumber,episodeLabel,heroProducts,heroCard,selectProducts}=require("./app.js");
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
// Episode numbers: #01, #19 format; unique across the catalog; newest two become hero cards.
assert.equal(episodeLabel({episode:19}),"#19");assert.equal(episodeLabel({episode:7}),"#07");
assert.equal(episodeLabel({}),null);assert.equal(episodeLabel({episode:0}),null);assert.equal(episodeLabel({episode:"19"}),null);
assert.equal(episodeNumber({episode:19}),19);
const catalogNumbers=rows.map(r=>episodeNumber(r));
assert(catalogNumbers.every(n=>Number.isInteger(n)&&n>0),"every catalog row carries an episode number");
assert.equal(new Set(catalogNumbers).size,catalogNumbers.length,"episode numbers are unique");
assert.equal(rows.find(r=>r.video_id==="HREbxLsSkSQ").episode,19);assert.equal(rows.find(r=>r.video_id==="5U9IKREnB30").episode,18);
assert.equal(heroProducts(rows).length,2);assert.equal(heroProducts(rows)[0].video_id,sorted[0].video_id);assert.equal(heroProducts(rows)[1].video_id,sorted[1].video_id);
assert.equal(heroProducts([sample]).length,1);
// Search by #NN number or by text, plus category filter chips.
const byHash=selectProducts(rows,"#19");assert.equal(byHash.items.length,1);assert.equal(byHash.items[0].episode,19);assert.equal(byHash.searching,true);assert.equal(byHash.filtering,false);
const byDigits=selectProducts(rows,"19");assert.equal(byDigits.items[0].episode,19);
assert.equal(selectProducts(rows,"우산꽂이").items.some(r=>r.episode===19),true);
const kitchen=selectProducts(rows,"","주방");assert(kitchen.items.length>0);assert(kitchen.items.every(r=>r.category==="주방"));assert.equal(kitchen.filtering,true);assert.equal(kitchen.searching,false);
assert.equal(selectProducts(rows,"#19","주방").items.length,0);
assert.equal(selectProducts(rows,"절대없는상품명").items.length,0);
assert.ok(selectProducts(Array.from({length:14},(_,i)=>({...sample,product:"item"+i,episode:i+1,published_at:new Date(Date.UTC(2026,0,1,i)).toISOString()})),"item").items.length<=10);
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
    const numberBadge=descendants(thumb).find(n=>n.className==="number");
    assert.ok(numberBadge,"grid card shows the #NN episode badge");assert.equal(numberBadge.textContent,episodeLabel(row));
    const h3=body.children.find(n=>n.tag==="h3");const name=h3.children[0];
    assert.equal(name.tag,"a","product name is a link");assert.equal(name.href,row.affiliate_url);assert.ok(affiliate(name.href));
    assert.equal(name.target,"_blank");assert.equal(name.rel,"sponsored noopener noreferrer");
    assert.equal(name.textContent,shortTitle(row));assert.equal(h3.title,row.product||row.title);
    const cta=body.children.find(n=>n.tag==="a"&&n.className==="cta");const watch=body.children.find(n=>n.tag==="a"&&n.className==="watch");
    assert.equal(cta.href,row.affiliate_url);assert.equal(watch.href,"https://www.youtube.com/shorts/"+row.video_id);
    assert.ok(!descendants(thumb).includes(watch)&&!descendants(name).includes(watch),"shorts link is never inside a Coupang link");
  }
  // Hero one-tap cards: same links, larger CTA, #NN badge.
  const heroes=heroProducts(rows);
  assert.equal(heroes.length,2);
  heroes.forEach((row,i)=>{
    const c=heroCard(row,i===0);assert.equal(c.tag,"article");assert.match(c.className,/hero-card/);
    const thumb=c.children[0];const body=c.children[1];
    assert.equal(thumb.tag,"a");assert.equal(thumb.className,"hero-thumb");
    assert.equal(thumb.href,row.affiliate_url);assert.equal(thumb.target,"_blank");assert.equal(thumb.rel,"sponsored noopener noreferrer");
    const heroBadge=descendants(thumb).find(n=>n.className==="hero-number");assert.ok(heroBadge);assert.equal(heroBadge.textContent,episodeLabel(row));
    const meta=body.children.find(n=>n.className==="meta");assert.ok(meta.children.some(n=>n.className==="number-chip"&&n.textContent===episodeLabel(row)));
    const h3=body.children.find(n=>n.tag==="h3");const name=h3.children[0];
    assert.equal(name.tag,"a");assert.equal(name.href,row.affiliate_url);assert.equal(name.target,"_blank");assert.equal(name.rel,"sponsored noopener noreferrer");
    const cta=body.children.find(n=>n.tag==="a"&&n.className.includes("hero-cta"));assert.ok(cta,"hero card has its own large CTA");
    assert.equal(cta.href,row.affiliate_url);assert.equal(cta.target,"_blank");assert.equal(cta.rel,"sponsored noopener noreferrer");
    const watch=body.children.find(n=>n.tag==="a"&&n.className==="watch");assert.equal(watch.href,"https://www.youtube.com/shorts/"+row.video_id);
    assert.ok(!descendants(thumb).includes(watch)&&!descendants(name).includes(watch),"shorts link is never inside a Coupang link");
  });
  const sample=latest(rows)[0];const noPhoto=card({...sample,image_type:"video_preview",image_url:"https://evil.example/thumb.jpg"});
  assert.equal(noPhoto.children[0].tag,"a");assert.equal(noPhoto.children[0].children[0].className,"noimg");assert.equal(noPhoto.children[0].href,sample.affiliate_url);
  assert.equal(noPhoto.children[0].children.find(n=>n.className==="number").textContent,episodeLabel(sample));
}finally{delete global.document;}
console.log("Shop catalog checks passed");
