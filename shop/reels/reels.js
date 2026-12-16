"use strict";
const categories={beauty:"뷰티",interior:"인테리어",parenting:"육아",everyday_life:"생활"};
function affiliate(s){try{const u=new URL(s);return u.protocol==="https:"&&u.host==="link.coupang.com"&&!u.username&&!u.password&&!u.search&&!u.hash&&/^\/a\/[A-Za-z0-9_-]+\/?$/.test(u.pathname);}catch{return false;}}
function reel(s){try{const u=new URL(s);return u.protocol==="https:"&&u.host==="www.instagram.com"&&!u.username&&!u.password&&!u.search&&!u.hash&&/^\/reel\/[A-Za-z0-9_-]{5,40}\/?$/.test(u.pathname);}catch{return false;}}
function safeImage(p){return p.image_rights_verified===true&&["authorized_product_photo","own_reel_preview"].includes(p.image_type)&&typeof p.image_url==="string"&&/^\/reels\/images\/[A-Za-z0-9_-]+\.(jpg|jpeg|png|webp)$/.test(p.image_url)?p.image_url:null;}
function valid(p){return p&&p.status==="published"&&p.platform==="instagram_reels"&&/^[0-9]{5,20}$/.test(String(p.product_id))&&Object.hasOwn(categories,p.category)&&Number.isFinite(Date.parse(p.published_at))&&typeof p.title==="string"&&typeof p.product==="string"&&typeof p.description==="string"&&affiliate(p.affiliate_url)&&reel(p.reel_url);}
function latest(rows){const seen=new Set();return rows.filter(valid).sort((a,b)=>Date.parse(b.published_at)-Date.parse(a.published_at)).filter(p=>{const k=String(p.product_id);if(seen.has(k))return false;seen.add(k);return true;}).slice(0,10);}
function filtered(rows,category,query){return rows.filter(p=>(!category||p.category===category)&&[p.title,p.product,categories[p.category]].join(" ").toLocaleLowerCase("ko").includes(query.trim().toLocaleLowerCase("ko")));}
// Compact cards show only the price: the catalog stores it at the end of the product line
// (e.g. "… · 쿠팡 로켓배송 6,900원"). A numeric price field is used when present.
function priceText(p){if(p&&typeof p.price==="number"&&Number.isFinite(p.price)&&p.price>0)return p.price.toLocaleString("ko-KR")+"원";const m=String((p&&p.product)||"").match(/([0-9][0-9,]*)\s*원/);return m?m[1].replace(/^0+(?=\d)/,"")+"원":null;}
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
const SPONSORED="sponsored noopener noreferrer";
const link=(p,cls)=>{const a=el("a",cls);a.href=p.affiliate_url;a.target="_blank";a.rel=SPONSORED;return a;};
function card(p){const a=el("article","card");
const th=link(p,"thumb");th.setAttribute("aria-label",p.title+" 상품 이미지, 쿠팡에서 보기 (새 창)");
const src=safeImage(p);if(src){const im=el("img");im.src=src;im.alt=p.title+(p.image_type==="own_reel_preview"?" 릴스 미리보기":" 상품 사진");im.loading="lazy";im.decoding="async";im.referrerPolicy="no-referrer";im.addEventListener("error",()=>im.remove());th.append(im);const badge=el("span","badge",p.image_type==="own_reel_preview"?"릴스 미리보기 · AI":"상품 사진");if(p.image_type==="own_reel_preview")badge.title="릴스 미리보기 · AI 영상일 수 있음";th.append(badge);}else{th.append(el("span","noimg","이미지 없음"));}
const body=el("div","cardbody");const meta=el("div","meta");meta.append(el("span","category",categories[p.category]),el("span","ad","광고"));const h=el("h3");const name=link(p);name.textContent=p.title;name.setAttribute("aria-label",p.title+" 쿠팡에서 보기 (새 창)");h.append(name);h.title=p.product||p.title;body.append(meta,h);
const price=priceText(p);if(price)body.append(el("p","price",price));
body.append(el("p","desc",p.description));
const buy=el("a","cta","쿠팡에서 보기 ↗");buy.href=p.affiliate_url;buy.target="_blank";buy.rel=SPONSORED;buy.setAttribute("aria-label",p.title+" 쿠팡에서 보기 (새 창)");
const watch=el("a","watch","소개 릴스 다시 보기");watch.href=p.reel_url;watch.target="_blank";watch.rel="noopener noreferrer";watch.setAttribute("aria-label",p.title+" 소개 릴스 다시 보기 (새 창)");
body.append(buy,watch);a.append(th,body);return a;}
async function main(){const list=document.querySelector("#items"),search=document.querySelector("#search"),buttons=[...document.querySelectorAll("#filters button")];try{const r=await fetch("/reels/products.json",{cache:"no-cache"});if(!r.ok)throw Error("fetch");const rows=latest(await r.json());let selected="";function render(){const result=filtered(rows,selected,search.value);document.querySelector("#count").textContent="최신순 · "+result.length+"개";list.replaceChildren(...(result.length?result.map(card):[el("p","empty",rows.length?"해당 상품이 없습니다.":"아직 소개한 릴스 상품이 없습니다.")]));}search.addEventListener("input",render);buttons.forEach(b=>b.addEventListener("click",()=>{selected=b.dataset.category;buttons.forEach(x=>x.setAttribute("aria-pressed",String(x===b)));render();}));render();}catch{list.replaceChildren(el("p","empty","상품 목록을 불러오지 못했습니다. 잠시 후 새로고침해 주세요."));}}
if(typeof document!=="undefined")main();
if(typeof module!=="undefined")module.exports={affiliate,reel,safeImage,latest,filtered,priceText,card};
