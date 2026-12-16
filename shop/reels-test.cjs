const assert=require("node:assert/strict");
const {affiliate,reel,safeImage,latest,filtered,priceText,card}=require("./reels/reels.js");
const s={platform:"instagram_reels",status:"published",product_id:"12345",category:"beauty",published_at:"2026-12-01T01:00:00Z",title:"세럼",product:"세럼 50ml",description:"테스트",affiliate_url:"https://link.coupang.com/a/example",reel_url:"https://www.instagram.com/reel/Example123/"};
assert.equal(latest(require("./reels/products.json")).length<=10,true);
assert.equal(latest([s,s]).length,1);assert.equal(latest([{...s,status:"draft"}]).length,0);assert.equal(latest([{...s,platform:"youtube"}]).length,0);assert.equal(latest([{...s,category:"other"}]).length,0);
assert.equal(latest(Array.from({length:15},(_,i)=>({...s,product_id:String(12345+i)}))).length,10);
assert.equal(filtered([s],"parenting","").length,0);assert.equal(filtered([s],"beauty","세럼").length,1);
assert.equal(affiliate("https://link.coupang.com.evil.test/a/x"),false);assert.equal(reel("https://www.instagram.com.evil.test/reel/Example123"),false);
assert.equal(safeImage({...s,image_type:"authorized_product_photo",image_rights_verified:true,image_url:"/reels/images/../test.jpg"}),null);
assert.equal(safeImage({...s,image_type:"authorized_product_photo",image_rights_verified:true,image_url:"/reels/images/test.jpg"}),"/reels/images/test.jpg");
// Compact card: price is pulled from the product line so only thumbnail + price + short description show.
assert.equal(priceText({product:"hillo 이지 자석 비누 홀더, 1개 · 쿠팡 로켓배송 6,900원"}),"6,900원");
assert.equal(priceText({product:"크리스마스 산타 토끼 머리띠 13,980원"}),"13,980원");
assert.equal(priceText({price:13980}),"13,980원");
assert.equal(priceText({product:"가격 미정"}),null);
// Card links: the thumbnail and the title open the same Coupang URL as the CTA; the reel link stays separate.
function fakeNode(tag){const n={tag,children:[],attrs:{},className:"",textContent:"",href:"",target:"",rel:"",src:"",alt:"",title:"",loading:"",decoding:"",referrerPolicy:"",append(...kids){n.children.push(...kids);},setAttribute(k,v){n.attrs[k]=v;},addEventListener(){}};return n;}
const descendants=(n,out=[])=>{for(const c of n.children||[]){out.push(c);descendants(c,out);}return out;};
global.document={createElement:(tag)=>fakeNode(tag)};
try{
  const rows=latest(require("./reels/products.json"));
  for(const row of rows){
    const c=card(row);assert.equal(c.tag,"article");assert.equal(c.className,"card");
    const thumb=c.children[0];const body=c.children[1];
    assert.equal(thumb.tag,"a","thumbnail is a link");assert.equal(thumb.className,"thumb");
    assert.equal(thumb.href,row.affiliate_url);assert.equal(thumb.target,"_blank");assert.equal(thumb.rel,"sponsored noopener noreferrer");
    if(safeImage(row)){assert.ok(thumb.children.some(n=>n.tag==="img"),"photo sits inside the Coupang link");assert.ok(thumb.children.some(n=>n.className==="badge"));}
    const meta=body.children.find(n=>n.className==="meta");assert.ok(meta.children.some(n=>n.className==="category"));
    const h3=body.children.find(n=>n.tag==="h3");const name=h3.children[0];
    assert.equal(name.tag,"a","title is a link");assert.equal(name.href,row.affiliate_url);assert.ok(affiliate(name.href));
    assert.equal(name.target,"_blank");assert.equal(name.rel,"sponsored noopener noreferrer");assert.equal(name.textContent,row.title);
    const price=body.children.find(n=>n.className==="price");assert.equal(price?price.textContent:null,priceText(row));
    const desc=body.children.find(n=>n.className==="desc");assert.equal(desc&&desc.tag,"p");assert.equal(desc.textContent,row.description);
    const cta=body.children.find(n=>n.tag==="a"&&n.className==="cta");const watch=body.children.find(n=>n.tag==="a"&&n.className==="watch");
    assert.equal(cta.href,row.affiliate_url);assert.equal(cta.target,"_blank");assert.equal(cta.rel,"sponsored noopener noreferrer");
    assert.equal(watch.href,row.reel_url);assert.equal(watch.target,"_blank");assert.equal(watch.rel,"noopener noreferrer");
    assert.ok(!descendants(thumb).includes(watch)&&!descendants(name).includes(watch),"reel link is never inside a Coupang link");
  }
  const sample={...rows[0],image_type:"authorized_product_photo",image_url:"/reels/images/../x.jpg"};
  const noPhoto=card(sample);
  assert.equal(noPhoto.children[0].children[0].className,"noimg");
  assert.equal(noPhoto.children[0].href,sample.affiliate_url);
}finally{delete global.document;}
console.log("Reels catalog checks passed");
