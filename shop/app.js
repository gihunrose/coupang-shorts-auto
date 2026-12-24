"use strict";
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
const affiliate=(s)=>{try{const u=new URL(s);return u.protocol==="https:"&&u.hostname==="link.coupang.com"&&!u.port&&!u.username&&!u.password&&/^\/a\/[A-Za-z0-9_-]+\/?$/.test(u.pathname)&&!u.hash;}catch{return false;}};
const valid=(p)=>p&&p.status==="published"&&/^[A-Za-z0-9_-]{11}$/.test(p.video_id)&&Number.isFinite(Date.parse(p.published_at))&&typeof p.title==="string"&&typeof p.description==="string"&&affiliate(p.affiliate_url);
const publishedProducts=(rows)=>{const seen=new Set();return rows.filter(valid).sort((a,b)=>Date.parse(b.published_at)-Date.parse(a.published_at)).filter(p=>{const key=p.product_id?String(p.product_id):p.product||p.title;if(seen.has(key))return false;seen.add(key);return true;});};
const latest=(rows)=>publishedProducts(rows).slice(0,10);
const safeImage=(p)=>{if(p.image_type==="video_preview"&&p.image_url==="https://i.ytimg.com/vi/"+p.video_id+"/hqdefault.jpg")return p.image_url;if(p.image_type==="authorized_product_photo"&&p.image_rights_verified===true&&/^images\/[A-Za-z0-9_.-]+\.(?:jpg|jpeg|png|webp)$/i.test(p.image_url)&&!p.image_url.includes(".."))return p.image_url;return null;};
// Grid cards show a short title: an explicit short_title wins, otherwise the ad tag and
// trailing clause are trimmed and the rest is cut at a word boundary (2 lines max in CSS).
const SHORT_MAX=22;
const cleanTitle=(s)=>String(s==null?"":s).replace(/^\s*[\[【(]\s*(?:광고|AD|ad|협찬|제휴)\s*[\]】)]\s*/,"").replace(/\s+/g," ").trim();
const shortTitle=(p)=>{const given=p&&typeof p.short_title==="string"?p.short_title.trim():"";if(given)return given;const t=cleanTitle(p&&p.title)||cleanTitle(p&&p.product);if(t.length<=SHORT_MAX)return t;const cut=t.slice(0,SHORT_MAX);const at=Math.max(cut.lastIndexOf(" "),cut.lastIndexOf(","),cut.lastIndexOf("·"));return (at>=8?cut.slice(0,at):cut).trim()+"…";};
// Episode number (#01, #19, ...): every Short carries the same number in its title, its package
// metadata and this catalog row so a viewer can match or search the product in one step.
const episodeNumber=(p)=>{const n=p&&p.episode;return Number.isInteger(n)&&n>0&&n<=999?n:null;};
const episodeLabel=(p)=>{const n=episodeNumber(p);return n===null?null:"#"+String(n).padStart(2,"0");};
const heroProducts=(rows)=>latest(rows).slice(0,2);
const priceText=(p)=>{const v=p&&p.price;if(typeof v==="number"&&Number.isFinite(v)&&v>0)return v.toLocaleString("ko-KR")+"원";if(typeof v==="string"&&/^[0-9][0-9,]{2,}원$/.test(v.trim()))return v.trim();return null;};
// The product photo and the product name are links to the same Coupang affiliate URL as the
// CTA button, so a tap on the picture or the title buys the same product.
const SPONSORED="sponsored noopener noreferrer";
const productLink=(p,cls)=>{const a=el("a",cls);a.href=p.affiliate_url;a.target="_blank";a.rel=SPONSORED;return a;};
function card(p){const a=el("article","card");
const num=episodeLabel(p);
const th=productLink(p,"thumb");th.setAttribute("aria-label",(num?num+" ":"")+shortTitle(p)+" 상품 사진, 쿠팡에서 보기 (새 창)");
const src=safeImage(p);if(src){const im=el("img");im.src=src;im.alt=p.title+" "+(p.image_type==="video_preview"?"쇼츠 미리보기":"상품 사진");im.decoding="async";im.referrerPolicy="no-referrer";im.addEventListener("error",()=>im.remove());th.append(im);th.append(el("span","badge",p.image_type==="authorized_product_photo"?"상품 사진":"쇼츠 미리보기"));}else{th.append(el("span","noimg","이미지 없음"));}
if(num)th.append(el("span","number",num));
const body=el("div","cardbody");const meta=el("div","meta");meta.append(el("span","category",p.category||"생활용품"),el("span","ad","광고"));const h=el("h3");const name=productLink(p);name.textContent=shortTitle(p);name.setAttribute("aria-label",(num?num+" ":"")+shortTitle(p)+" 쿠팡에서 보기 (새 창)");h.append(name);h.title=p.product||p.title;body.append(meta,h);const price=priceText(p);if(price)body.append(el("p","price",price));
const buy=el("a","cta","쿠팡에서 보기 ↗");buy.href=p.affiliate_url;buy.target="_blank";buy.rel=SPONSORED;buy.setAttribute("aria-label",(num?num+" ":"")+shortTitle(p)+" 쿠팡에서 보기 (새 창)");
const watch=el("a","watch","소개 쇼츠 다시 보기");watch.href="https://www.youtube.com/shorts/"+p.video_id;watch.target="_blank";watch.rel="noopener noreferrer";watch.setAttribute("aria-label",shortTitle(p)+" 소개 쇼츠 다시 보기 (새 창)");
body.append(buy,watch);a.append(th,body);return a;}
// Hero one-tap card for the newest 1–2 products: big photo + title + price + large CTA,
// all pointing at the same Coupang affiliate URL, with the #NN episode badge on top.
function heroCard(p,primary){const a=el("article","hero-card"+(primary?" hero-main":" hero-sub"));
const num=episodeLabel(p);
const th=productLink(p,"hero-thumb");th.setAttribute("aria-label",(num?num+" ":"")+shortTitle(p)+" 상품 사진, 쿠팡에서 바로 보기 (새 창)");
const src=safeImage(p);if(src){const im=el("img");im.src=src;im.alt=p.title+" "+(p.image_type==="video_preview"?"쇼츠 미리보기":"상품 사진");im.decoding="async";im.referrerPolicy="no-referrer";im.addEventListener("error",()=>im.remove());th.append(im);}else{th.append(el("span","noimg","이미지 없음"));}
if(num)th.append(el("span","hero-number",num));
const body=el("div","hero-body");const meta=el("div","meta");meta.append(el("span","category",p.category||"생활용품"),el("span","ad","광고"));if(num)meta.append(el("span","number-chip",num));
const h=el("h3");const name=productLink(p);name.textContent=cleanTitle(p.title)||shortTitle(p);name.setAttribute("aria-label",(num?num+" ":"")+shortTitle(p)+" 쿠팡에서 바로 보기 (새 창)");h.append(name);h.title=p.product||p.title;
body.append(meta,h);const price=priceText(p);if(price)body.append(el("p","price",price));
const buy=el("a","cta hero-cta","쿠팡에서 바로 보기 ↗");buy.href=p.affiliate_url;buy.target="_blank";buy.rel=SPONSORED;buy.setAttribute("aria-label",(num?num+" ":"")+shortTitle(p)+" 쿠팡에서 바로 보기 (새 창)");
const watch=el("a","watch","소개 쇼츠 다시 보기");watch.href="https://www.youtube.com/shorts/"+p.video_id;watch.target="_blank";watch.rel="noopener noreferrer";watch.setAttribute("aria-label",shortTitle(p)+" 소개 쇼츠 다시 보기 (새 창)");
body.append(buy,watch);a.append(th,body);return a;}
function normalizeQuery(value) {
  return String(value ?? "").normalize("NFKC").toLocaleLowerCase("ko").replace(/\s+/gu, "");
}

// Search by product text or by episode number (#19 or 19); optional category chip filter.
function selectProducts(products, query, category) {
  const term = normalizeQuery(query);
  const categoryName = category || "";
  const numeric = /^#?[0-9]{1,3}$/.test(term) ? Number(term.replace(/^#/, "")) : null;
  const matches = products.filter(p => {
    if (categoryName && (p.category || "생활용품") !== categoryName) return false;
    if (!term) return true;
    if (numeric !== null && episodeNumber(p) === numeric) return true;
    return [p.title, p.short_title, p.product, p.category, p.description, episodeLabel(p)]
      .some(field => normalizeQuery(field).includes(term));
  });
  // A numeric query is an episode lookup first: the exact #NN row leads even when a newer description contains the digits.
  if (numeric !== null) matches.sort((a, b) => Number(episodeNumber(b) === numeric) - Number(episodeNumber(a) === numeric));
  return { items: matches.slice(0, 10), total: matches.length, searching: Boolean(term), filtering: Boolean(categoryName) };
}

async function main() {
  const list = document.querySelector("#items");
  const hero = document.querySelector("#hero");
  const heroSection = document.querySelector("#hero-section");
  const heroCount = document.querySelector("#hero-count");
  const filters = document.querySelector("#filters");
  const search = document.querySelector("#search");
  const count = document.querySelector("#count");
  try {
    const r = await fetch("products.json", {cache: "no-cache"});
    if (!r.ok) throw Error("fetch");
    const all = publishedProducts(await r.json());
    const newest = all.slice(0, 10);
    const heroItems = newest.slice(0, 2);
    let category = "";
    const buttons = [];
    if (filters) {
      const make = (label, value) => {
        const b = el("button", null, label);
        b.type = "button";
        b.dataset.category = value;
        b.setAttribute("aria-pressed", String(value === ""));
        b.addEventListener("click", () => { category = value; buttons.forEach(x => x.setAttribute("aria-pressed", String(x === b))); render(); });
        return b;
      };
      const cats = [...new Set(all.map(p => p.category || "생활용품"))];
      buttons.push(make("전체", ""));
      cats.forEach(c => buttons.push(make(c, c)));
      filters.replaceChildren(...buttons);
    }
    count.setAttribute("aria-live", "polite");
    function render() {
      const {items, total, searching, filtering} = selectProducts(all, search.value, category);
      const active = searching || filtering;
      if (heroSection && hero) {
        heroSection.hidden = active;
        if (!active) {
          hero.replaceChildren(...(heroItems.length ? heroItems.map((p, i) => heroCard(p, i === 0)) : [el("p", null, "표시할 상품이 없습니다.")]));
          if (heroCount) heroCount.textContent = heroItems.length ? "방금 올라온 " + heroItems.length + "개 · 바로 누르면 쿠팡으로 이동" : "";
        }
      }
      const shown = active ? items : items.slice(heroItems.length);
      const shownText = shown.length + "개";
      count.textContent = !active ? "최신순 · 최신 " + heroItems.length + "개 + 이전 " + shown.length + "개"
        : searching && total > items.length ? "검색 결과 " + total + "개 중 최신 " + shownText
        : searching ? "검색 결과 " + shownText
        : total > items.length ? category + " " + total + "개 중 최신 " + shownText
        : category + " " + shownText;
      list.replaceChildren(...(shown.length ? shown.map(card)
        : [el("p", null, active ? "조건에 맞는 상품이 없습니다." : "표시할 상품이 없습니다.")]));
    }
    search.addEventListener("input", render);
    render();
  } catch {
    list.replaceChildren(el("p", null, "상품 목록을 불러오지 못했습니다. 잠시 후 새로고침해 주세요."));
  }
}
if(typeof document!=="undefined"&&typeof window!=="undefined")main();
if(typeof module!=="undefined")module.exports={latest,affiliate,safeImage,shortTitle,priceText,cleanTitle,card,productLink,episodeNumber,episodeLabel,heroProducts,heroCard,selectProducts,normalizeQuery};
