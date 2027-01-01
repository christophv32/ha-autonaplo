/* Autónapló kártya */
const ALAP = new URL("./autok/", import.meta.url).href;
const TIPUS = { hatch: ["Ferdehátú", 721, 446], szedan: ["Szedán", 728, 450], kombi: ["Kombi", 740, 471], suv: ["SUV", 765, 485], pickup: ["Pickup", 763, 418], furgon: ["Furgon", 667, 449], motor: ["Naked", 720, 576], chopper: ["Chopper", 720, 534], robogo: ["Robogó", 720, 585] };
const KER = (mo) => mo ? [["be", T`Első`], ["bh", T`Hátsó`]] : [["be", T`Bal első`], ["je", T`Jobb első`], ["bh", T`Bal hátsó`], ["jh", T`Jobb hátsó`]];
const MOTOROK = ["motor", "chopper", "robogo"];
const SZIN = [["Fehér", "#f1f3f5"], ["Ezüst", "#b4bac2"], ["Grafit", "#4b5361"], ["Fekete", "#191b20"], ["Piros", "#b3161b"], ["Kék", "#1d4f9c"], ["Zöld", "#1d5b46"]];
const KAT = { uzemanyag: ["Üzemanyag", "#ffffff"], szerviz: ["Szerviz", "#ff5b45"], biztositas: ["Biztosítás", "#8794a8"], parkolas: ["Parkolás", "#f2b35b"], egyeb: ["Matrica, egyéb", "#5f6c82"] };
const HO = ["január", "február", "március", "április", "május", "június", "július", "augusztus", "szeptember", "október", "november", "december"];
const IRAT = { biztositas: "Biztosítás", forgalmi: "Forgalmi engedély", torzskonyv: "Törzskönyv", jogsi: "Jogosítvány", garancia: "Garancia", egyeb: "Egyéb" };
const KIS = { olaj: "Motorolaj", olajl: "Olaj mennyisége", nyomas_elol: "Guminyomás elöl", nyomas_hatul: "Guminyomás hátul", tompitott: "Tompított izzó", tavolsagi: "Távolsági izzó", akku: "Akkumulátor", lapat: "Ablaktörlő lapát", nyomatek: "Keréknyomaték", huto: "Hűtőfolyadék", lanc: "Lánc, lánckerekek", villaolaj: "Villaolaj", fekfoly: "Fékfolyadék", gyertya: "Gyertya", alvaz: "Alvázszám", megj: "Megjegyzés" };
const HB = ["J", "F", "M", "Á", "M", "J", "J", "A", "Sz", "O", "N", "D"];
const IK = {
  ceruza: '<path d="M4 20l1-4L16.500 4.500a2.100 2.100 0 013 3L8 19z"/><path d="M14.500 6.500l3 3"/>',
  motor: '<circle cx="5" cy="16.500" r="3.300"/><circle cx="19" cy="16.500" r="3.300"/><path d="M5 16.500L8.500 7H6.500M7.900 9.300c2.500-1.600 5.100-1 6.100 1.200h6.500c-.3 1.800-1.500 2.700-3.500 2.700h-7.500z"/><path d="M9.300 13.200v3.300h4.700l2-3.300"/>',
  auto: '<path d="M3 13l2-5.5A2.500 2.500 0 017.400 6h9.200A2.500 2.500 0 0119 7.500L21 13v5H3zM3 13h18M6.500 18v1.500M17.500 18v1.500"/>',
  tank: '<path d="M5 20V6a2 2 0 012-2h5a2 2 0 012 2v14M3.500 20h12M5 11h9M14 12h1.500a1.500 1.500 0 011.500 1.500V16a1.500 1.500 0 003 0V9l-3-3"/>',
  szerviz: '<path d="M14.500 6.500a4 4 0 015-1l-2.500 2.700 1.300 1.300L21 7a4 4 0 01-5.500 5L8 19.500a2 2 0 01-3-3L12.500 9a4 4 0 012-2.500z"/>',
  utak: '<circle cx="6" cy="18.500" r="2"/><circle cx="18" cy="5.500" r="2"/><path d="M8 18.500h7a3.200 3.200 0 000-6.500H9a3.200 3.200 0 010-6.500h7"/>',
  ktg: '<path d="M4 19V11M9.500 19V5M15 19v-6M20.500 19V8"/>',
  park: '<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M10 16.500V8h3a2.500 2.500 0 010 5.500h-3"/>', foto: '<path d="M4 8h3.500L9 5.500h6L16.500 8H20v11H4z"/><circle cx="12" cy="13" r="3.300"/>', pdf: '<path d="M6 3.500h8l4 4v13H6zM14 3.500v4h4M12 11v6M9.500 14.500L12 17l2.500-2.500"/>', cel: '<path d="M20 4L4 11l7 2 2 7z"/>',
  villam: '<path d="M13 3L5 13.500h6L10 21l8-10.500h-6z"/>', csuszka: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
  irat: '<path d="M5 4h14v16H5zM8.500 8.500h7M8.500 12h7M8.500 15.500h4"/>', csere: '<path d="M7 4v15M3.500 15.500L7 19l3.500-3.500M17 20V5M13.500 8.500L17 5l3.500 3.500"/>', le: '<path d="M12 4v11M7.500 11L12 15.500 16.500 11M5 20h14"/>', pipa: '<path d="M5 12.500l4.500 4.500L19 7.500"/>',
  fold: '<circle cx="12" cy="12" r="8.500"/><path d="M3.500 12h17M12 3.500c5 5 5 12 0 17M12 3.500c-5 5-5 12 0 17"/>', info: '<circle cx="12" cy="12" r="8.500"/><path d="M12 11v5M12 7.800v.2"/>', csillag: '<path d="M12 4l2.400 5 5.600.7-4.100 3.800 1.100 5.500-5-2.800-5 2.800 1.100-5.500L4 9.700 9.600 9z"/>',
  plusz: '<path d="M12 5v14M5 12h14"/>', vissza: '<path d="M15 5l-7 7 7 7"/>', kuka: '<path d="M5 7h14M10 7V4.500h4V7M7 7l1 12.500h8L17 7"/>', nyil: '<path d="M9 5l7 7-7 7"/>',
};
const ik = (n, s = 24) => `<svg aria-hidden="true" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${IK[n]}</svg>`;
const esc = (x) => String(x ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
// nyelv: a kulcs maga a magyar szöveg, a {0} helyére az értékek kerülnek
const VERZIO = new URL(import.meta.url).search, LOC = { hu: "hu-HU", en: "en-GB", de: "de-DE", sk: "sk-SK", ro: "ro-RO", sr: "sr-Latn-RS" };
let NY = "hu", SZO = {}, PZ = "HUF", TZ = ",";
const T = (s, ...v) => { const k = typeof s === "string" ? s : s.reduce((a, x, i) => a + (i ? `{${i - 1}}` : "") + x, ""); return v.reduce((r, x, i) => r.replace(`{${i}}`, () => x), SZO[k] ?? k); };
const EREDETI = JSON.stringify([TIPUS, SZIN, KAT, IRAT, HO]);
async function nyelvet(l) {
  const n = LOC[(l || "hu").slice(0, 2).toLowerCase()] ? (l || "hu").slice(0, 2).toLowerCase() : "en"; if (n === NY) return;
  try { SZO = n === "hu" ? {} : await (await fetch(new URL(`./nyelv/${n}.json${VERZIO}`, import.meta.url))).json(); NY = n; } catch { return; }
  const [t, s, k, i, h] = JSON.parse(EREDETI);
  for (const x in t) TIPUS[x][0] = T(t[x][0]); s.forEach((x, j) => { SZIN[j][0] = T(x[0]); }); for (const x in k) KAT[x][0] = T(k[x][0]); for (const x in i) IRAT[x] = T(i[x]); h.forEach((x, j) => { HO[j] = T(x); if (n !== "hu") HB[j] = HO[j][0].toUpperCase(); });
  if (n === "hu") ["J", "F", "M", "Á", "M", "J", "J", "A", "Sz", "O", "N", "D"].forEach((x, j) => { HB[j] = x; });
  TZ = n === "en" ? "." : ",";
}
const mentett = (v) => { try { if (v) localStorage.setItem("autonaplo-auto", v); return localStorage.getItem("autonaplo-auto"); } catch { return v || null; } };
const KEPEK = new Map(); // az autók saját képei, hogy újrarajzoláskor ne villogjanak
const NYEL = { hu: "Magyar", en: "English", de: "Deutsch", sk: "Slovenčina", ro: "Română", sr: "Srpski" };
const J = (p = PZ) => ({ HUF: "Ft", EUR: "€", RON: "lei", RSD: "din", CZK: "Kč", PLN: "zł", GBP: "£" })[p] || p;
const sz = (n, t = 0) => { if (n == null) return "–"; const r = Number(n).toLocaleString(LOC[NY], { minimumFractionDigits: 0, maximumFractionDigits: t }); return NY === "hu" ? r.replace(/^(-?\d)(\d{3})(,|$)/, "$1\u00a0$2$3") : r; };
const ft = (n) => { const e = PZ === "HUF" || Math.abs(n) >= 10000 || Number.isInteger(Math.round(n * 100) / 100) ? 0 : 2; return Number(n).toLocaleString(LOC[NY], { minimumFractionDigits: e, maximumFractionDigits: e }).replace(/^(-?\d)(\d{3})$/, NY === "hu" ? "$1\u00a0$2" : "$1$2") + "\u00a0" + J(); };
const eg = (n) => sz(n, Math.abs(n) >= 20 ? 1 : 3), kma = (n) => sz(n, n == null || n >= 20 ? 0 : 3);
const ido = (p) => !p ? "–" : p >= 60 ? T`${Math.floor(p / 60)} ó ${p % 60} p` : T`${p} perc`;
const hon = (h) => NY === "hu" ? `${h.slice(0, 4)}. ${HO[Number(h.slice(5, 7)) - 1]}` : `${HO[Number(h.slice(5, 7)) - 1]} ${h.slice(0, 4)}`;
const nap = (d) => { const [e, h, n] = d.slice(0, 10).split("-").map(Number); return NY === "hu" ? `${e}. ${HO[h - 1]} ${n}.` : new Date(e, h - 1, n).toLocaleDateString(LOC[NY], { year: "numeric", month: "short", day: "numeric" }); };
const napr = (d) => NY === "hu" ? `${d.replaceAll("-", ". ")}.` : new Date(`${d}T12:00`).toLocaleDateString(LOC[NY]);
const mai = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

const CSS = `
:host{--alul:var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px));display:block;--p:#ff5b45;--d:#a3aab5;color-scheme:dark}
*,*:before,*:after{box-sizing:border-box;min-width:0}
.k{position:relative;max-width:460px;margin:0 auto;min-height:640px;display:flex;flex-direction:column;overflow:clip;border-radius:32px;color:#fff;background:radial-gradient(120% 420px at 50% 110px,#262d3b 0,#101217 100%);font-family:Geist,-apple-system,"SF Pro Display",Inter,Roboto,system-ui,sans-serif;font-size:16px;line-height:1.35;-webkit-font-smoothing:antialiased}
.b{flex:1;padding:20px 20px 24px;display:flex;flex-direction:column;gap:14px}
h1{margin:0;font-size:28px;line-height:1.1;font-weight:500;letter-spacing:-.02em}h2{margin:0;font-size:17px;font-weight:500}
.d{color:var(--d);font-size:14px}.sor{display:flex;justify-content:space-between;align-items:center;gap:12px}
.g{background:linear-gradient(160deg,rgba(255,255,255,.115),rgba(255,255,255,.045));border:1px solid rgba(255,255,255,.12);box-shadow:inset 0 1px 0 rgba(255,255,255,.1);border-radius:22px;padding:14px 16px}
button{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer;text-align:inherit;-webkit-tap-highlight-color:transparent}
button:focus-visible,input:focus-visible,select:focus-visible,label:focus-within{outline:2px solid #fff;outline-offset:2px}
.cta{min-height:54px;border-radius:27px;background:var(--p);color:#160503;font-weight:600;font-size:17px;display:flex;align-items:center;justify-content:center;gap:10px;width:100%}
.cta[disabled]{opacity:.5}.msd{min-height:48px;border-radius:24px;border:1px solid rgba(255,255,255,.28);width:100%;text-align:center;font-weight:500}
.kk{width:44px;height:44px;flex:none;border-radius:22px;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.12)}
.nagy{font-weight:300;letter-spacing:-.045em;font-variant-numeric:tabular-nums;line-height:1}
.nav{position:sticky;bottom:calc(12px + var(--alul));margin:0 16px 16px;height:64px;padding:6px;border-radius:32px;display:grid;grid-template-columns:repeat(5,1fr);gap:2px;background:#262a32;border:1px solid rgba(255,255,255,.14);z-index:3}
.nav button{display:flex;align-items:center;justify-content:center;border-radius:26px;color:#c3c9d2}.nav button[aria-current]{background:#fff;color:#0c0e12}
.car{position:relative;isolation:isolate;margin:0 auto}.car img,.car i{position:absolute;inset:0;width:100%;height:100%;display:block}.car i{mix-blend-mode:multiply;-webkit-mask:var(--m) center/100% 100% no-repeat;mask:var(--m) center/100% 100% no-repeat}
.sajat{display:block;margin:0 auto;width:100%;min-height:120px;max-height:240px;object-fit:cover;border-radius:20px}.sajat.at{object-fit:contain;border-radius:0;max-height:230px}
.szp{position:relative;padding:4px 0 10px;display:block;width:100%}.szp:before{content:"";position:absolute;inset:0 -10px;background:radial-gradient(closest-side,rgba(150,170,205,.32),transparent)}.szp:after{content:"";position:absolute;left:14%;right:10%;bottom:-6px;height:52px;background:radial-gradient(closest-side,rgba(0,0,0,.85),transparent);z-index:-1}
.k2{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}.k3{display:grid;grid-template-columns:repeat(3,auto);justify-content:space-between;gap:10px}
.t{display:flex;flex-direction:column;gap:9px;padding:13px 14px;width:100%}.t b{font-weight:500;font-size:20px;letter-spacing:-.02em;white-space:nowrap}
.lej{color:#ff8c7b}.li{display:flex;align-items:center;gap:12px;padding:12px 16px;width:100%}.li>span:first-of-type{flex:1}
.ur{background:#171a21;border:1px solid rgba(255,255,255,.12);border-radius:26px;padding:18px;display:flex;flex-direction:column;gap:12px}
label.m{display:block;border-radius:16px;padding:9px 14px 7px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12)}label.m>span{display:block;font-size:13px;color:var(--d)}
label.m input,label.m select{width:100%;border:0;padding:0;margin:0;min-height:32px;background:transparent;color:#fff;font-family:inherit;font-weight:500;font-size:19px;line-height:1.3;outline:0;-webkit-appearance:none;appearance:none}label.m select option{background:#20242c}label.m input[type=date]{font-size:16px;letter-spacing:-.02em}
label.p{display:flex;justify-content:space-between;align-items:center;min-height:44px}label.p input{width:24px;height:24px;margin:0;accent-color:var(--p)}
.hiba{color:#ffb0a4;font-size:15px}.cs{display:flex;gap:2px;padding:4px;border-radius:24px;background:#1d2129;border:1px solid rgba(255,255,255,.1)}.cs button{flex:1;min-height:42px;border-radius:20px;text-align:center;font-weight:500;font-size:14px;color:#c3c9d2}.cs button[aria-pressed=true]{background:#fff;color:#0c0e12}
.osz{display:flex;margin-top:10px}.osz button{flex:1;height:126px;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:6px;font-size:13px;color:var(--d)}.osz i{display:block;border-radius:7px;background:linear-gradient(180deg,#dfe7f2,#7d8798)}.osz [aria-pressed=true]{color:#fff}.osz [aria-pressed=true] i{background:var(--p)}
.pt{width:10px;height:10px;border-radius:5px;flex:none}.von{position:relative;padding-left:34px;display:flex;flex-direction:column;gap:10px}.von:before{content:"";position:absolute;left:10px;top:18px;bottom:18px;width:2px;background:linear-gradient(180deg,rgba(255,255,255,.2),#fff 45%,var(--p) 55%,#3a3f49)}
.vp{position:relative}.vp:before{content:"";position:absolute;left:-30px;top:50%;margin-top:-7px;width:14px;height:14px;border-radius:7px;background:#12151a;border:3px solid #fff}.vp.r:before{background:#7b8492;border-color:#7b8492}.vp.most:before{background:var(--p);border-color:var(--p);box-shadow:0 0 0 7px rgba(255,91,69,.22),0 0 34px 8px rgba(255,91,69,.45)}
.ter{position:relative;height:240px;border-radius:22px;overflow:hidden;background:#1a1d24}.ter img{position:absolute;width:256px;height:256px;filter:invert(1) hue-rotate(180deg) brightness(.85) contrast(.9) saturate(.5)}.ter svg{position:absolute;inset:0;width:100%;height:100%}.ter a{position:absolute;right:0;bottom:0;background:rgba(16,18,23,.8);color:#d5dae2;font-size:11px;padding:2px 7px;text-decoration:none}
.szk{width:42px;height:42px;border-radius:21px;padding:4px;border:2px solid transparent;position:relative;flex:none}.szk[aria-pressed=true]{border-color:#fff}.szk>i{display:block;width:100%;height:100%;border-radius:50%;border:1px solid rgba(255,255,255,.28)}.szk input{position:absolute;inset:0;opacity:0;width:100%;height:100%;cursor:pointer}
.tip{display:grid;grid-template-columns:repeat(12,1fr);gap:8px}.tip button{grid-column:span 3;height:112px;border-radius:18px;padding:8px 4px;border:1.5px solid rgba(255,255,255,.1);background:rgba(255,255,255,.05);display:flex;flex-direction:column;align-items:center;justify-content:space-between;font-size:14px;font-weight:500}.tip button:nth-child(n+5){grid-column:span 4}.tip button[aria-pressed=true]{border-color:#fff;background:rgba(255,255,255,.16)}
.gomb{min-height:48px;border-radius:16px;border:1px solid rgba(255,255,255,.2);display:flex;align-items:center;justify-content:center;gap:8px;padding:0 10px;font-weight:500;font-size:15px;position:relative;text-decoration:none;color:#fff;cursor:pointer}.gomb input[type=file]{position:absolute;inset:0;opacity:0;width:100%;height:100%;cursor:pointer;font-size:0}.kepv{cursor:pointer}.kepv input{position:absolute;inset:0;width:100%;height:100%;opacity:0;font-size:0;cursor:pointer}.kepv>i,.szp>i{position:absolute;right:4px;bottom:8px;width:40px;height:40px;border-radius:20px;display:flex;align-items:center;justify-content:center;background:rgba(20,24,32,.72);border:1px solid rgba(255,255,255,.22);color:#fff;pointer-events:none}.kepv[aria-disabled=true]{opacity:.45;pointer-events:none}.gomb[aria-disabled=true]{opacity:.45;pointer-events:none}
.chk{display:flex;gap:8px;flex-wrap:wrap}.chk button{min-height:44px;padding:0 14px;border-radius:22px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.12);font-size:15px}.chk button[aria-pressed=true]{background:#fff;color:#0c0e12}
.par{display:grid;grid-template-columns:1fr 1fr;gap:12px 14px}.par>div>span{display:block}.par b{display:block;font-weight:500;font-size:18px;letter-spacing:-.01em}
.valt{position:relative;display:inline-flex;align-items:center;gap:6px;min-height:44px}.valt svg{transform:rotate(90deg);color:var(--d)}.valt select{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;font-size:16px}.valt option{background:#20242c;color:#fff}
.nyv{position:relative;display:flex;align-items:center;gap:7px;height:44px;padding:0 14px 0 12px;border-radius:22px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.12);font-size:14px;font-weight:500}.nyv select{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;font-size:16px}.nyv option{background:#20242c;color:#fff}
.fentr{display:flex;flex-direction:column;gap:10px}.fentr[hidden]{display:none}
.tet{display:grid;grid-template-columns:1fr 104px 44px;gap:8px;align-items:center}.tetelek{display:flex;flex-direction:column;gap:10px}.tetelek:empty{display:none}.adt{display:flex;justify-content:space-between;gap:16px;padding:12px 0}.adt+.adt{border-top:1px solid rgba(255,255,255,.1)}.adt b{font-weight:500;text-align:right;overflow-wrap:anywhere;user-select:text}
.prof{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;text-align:center}.fot{width:100%;border-radius:18px;display:block}
.cim{display:inline-block;font-size:12px;line-height:20px;padding:0 8px;border-radius:10px;background:rgba(255,255,255,.12);margin-left:6px}.cim.c{background:#fff;color:#0c0e12}
.pip{width:28px;height:28px;border-radius:14px;flex:none;border:2px solid #69717f;display:flex;align-items:center;justify-content:center}.pip.van{background:#fff;border-color:#fff;color:#0c0e12}
.fk{position:relative}.fk button{position:absolute;right:8px;top:8px;background:rgba(16,18,23,.82)}
.k.telo{max-width:none;border-radius:0;min-height:calc(100vh - var(--fent,56px) - var(--alul));min-height:calc(100dvh - var(--fent,56px) - var(--alul));box-shadow:0 60px 0 #101217}
/* átlátszó HA-fejléc alatt ne látsszon át a görgetett tartalom */
.k.telo:before{content:"";position:sticky;top:0;flex:none;height:var(--fent,56px);margin-top:calc(0px - var(--fent,56px));background:#171b24;z-index:2;pointer-events:none}
.k.telo .nav{bottom:max(12px,var(--alul));margin-bottom:max(0px,16px - var(--alul))}.k.telo .nav{isolation:isolate;background:none;border-color:transparent}.k.telo .nav:after{content:"";position:absolute;inset:0;border-radius:32px;background:#262a32;border:1px solid rgba(255,255,255,.14);z-index:-1}.k.telo .nav:before{content:"";position:absolute;inset:-22px -17px calc(-8px - max(16px,var(--alul)));background:linear-gradient(transparent,#101217 55%);z-index:-2;pointer-events:none}
@media(max-width:379px){.t b{font-size:17px}}.k.telo .toast{bottom:calc(76px + max(12px,var(--alul)))}
.ures{padding:26px 16px;text-align:center;color:var(--d)}
.toast{position:sticky;bottom:calc(88px + var(--alul));margin:0 20px;z-index:4;background:#fff;color:#12151b;border-radius:16px;padding:12px 16px;font-size:15px}
`;

class AutonaploCard extends HTMLElement {
  setConfig(c) { this._c = c || {}; }
  static getStubConfig() { return {}; }
  static getConfigForm() { return { schema: [{ name: "auto", selector: { text: {} } }], computeLabel: () => T`Autó neve (ha több van)` }; }
  getCardSize() { return 12; }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }

  set hass(h) { const uj = !this._h || this._h.connection !== h.connection; this._h = h; if (uj && this.isConnected) this._figyel(); }
  connectedCallback() { if (!this.shadowRoot) this._indul(); this._ro ||= new ResizeObserver(() => this._meret()); this._ro.observe(this); this._ab ||= () => this._meret(); window.addEventListener("resize", this._ab); if (this._h) this._figyel(); }
  disconnectedCallback() { this._ro?.disconnect(); window.removeEventListener("resize", this._ab); this._sor = (this._sor || 0) + 1; this._le?.(); this._le = null; }

  // telefonon, ha a kártya a lap tetején, peremtől peremig áll, kitölti a képernyőt
  _meret() {
    if (!this._k) return; const r = this.getBoundingClientRect(), fent = Math.round(r.top + window.scrollY), W = document.documentElement.clientWidth;
    const t = W <= 600 && r.width >= W - 2 && (this._k.classList.contains("telo") || fent <= 160);
    if (t && fent >= 0 && fent <= 160) this._k.style.setProperty("--fent", `${fent}px`); this._k.classList.toggle("telo", t);
  }
  _indul() {
    this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${CSS}</style><div class="k"></div>`;
    this._k = this.shadowRoot.querySelector(".k");
    this._s = { lap: "auto", urlap: null, ido: "12", kat: null, ho: null, ut: null };
    this._k.addEventListener("click", (e) => { const n = e.target.closest("a[data-n][href]"), o = this._o; if (n && o.koveto && !o.folyamatban && o.auto.nav_ut !== false) this._tesz("ut_indul").then(() => this._szol(T`Az út rögzítése elindult.`), (h) => this._szol(h.message)); const b = e.target.closest("[data-a]"); if (b && !b.disabled) this._katt(b.dataset.a, b.dataset.v, b); });
    // képválasztás közben frissülhet az oldal, ezért közvetlenül a mezőt is figyeljük
    this._k.addEventListener("click", (e) => { const t = e.target; if (t.dataset?.mit === "auto") t.onchange = (x) => { x.stopPropagation(); this._autokep(t); }; }, true);
    this._k.addEventListener("submit", (e) => { e.preventDefault(); this._kuld(e.target); });
    this._k.addEventListener("change", (e) => { const t = e.target; if (t.name === "fent") t.form.querySelector(".fentr").hidden = !t.checked; else if (t.name === "datum" && t.form?.dataset.f === "gumicsere") { const k = t.form.km; if (!k.value || k.value === k.defaultValue) k.value = t.value === mai() ? k.defaultValue : ""; } else if (t.dataset.mit === "auto") this._autokep(t); else if (t.dataset.v === "navut") this._tesz("ment", "auto", { nav_ut: t.checked }).catch((h) => this._szol(h.message)); else if (t.dataset.mit === "import") this._import(t.files[0], t); else if (t.dataset.mit === "irat") this._iratfoto(t); else if (t.type === "file") this._foto(t); else if (t.dataset.au) this._tesz("ment", "auto", { [t.dataset.au]: t.value.trim() ? szam(t.value) ?? "?" : null }).then(() => this._szol(T`Mentve.`), (h) => this._szol(h.message)); else if (t.dataset.er) this._tesz("ment", "auto", { ertesit: { [t.dataset.er]: t.checked } }).catch((h) => this._szol(h.message)); else if (t.dataset.v === "valt") { mentett(t.value); this._valt(t.value); } else if (t.dataset.v === "nyelv") this._tesz("ment", "nyelv", { nyelv: t.value }).catch((h) => this._szol(h.message)); else if (t.dataset.v === "utho") { this._s.utho = t.value; this._rajz(); } else if (t.dataset.v === "egyediszin") this._tesz("ment", "auto", { szin: t.value }); else if (t.dataset.v === "tol" || t.dataset.v === "ig") { this._s[t.dataset.v] = t.value; this._s.ho = null; this._rajz(); } });
    this._k.addEventListener("input", (e) => { const f = e.target.form; if (e.target.dataset.t === "ar") this._tetossz(f); if (e.target.dataset.v === "arfolyam" && f?._dev) { const a = szam(e.target.value), x = f._dev.eredeti; f.osszeg.value = a > 0 ? String(f._dev.deviza === "HUF" ? Math.round(x / a * 100) / 100 : PZ === "HUF" ? Math.round(x * a) : Math.round(x * a * 100) / 100).replace(".", TZ) : ""; } if (["tankolas", "toltes"].includes(f?.dataset.f)) { const l = szam(f.liter.value), o = szam(f.osszeg.value); f.querySelector(".ar").textContent = l && o ? `${eg(o / l)} ${J()}/${f.dataset.f === "toltes" ? "kWh" : "l"}` : ""; } if (e.target.dataset.v === "cel") { this._s.cel = e.target.value; this._s.celp = null; this._nav(); } if (e.target.dataset.v === "tav") { this._s.tav = e.target.value; this._k.querySelector("[data-ki=ut]").textContent = this._utar(); } });
    this._k.innerHTML = `<div class="ures">…</div>`;
  }

  // másik autó: minden félbehagyott állapot nélkül, a választás eszközönként megmarad
  _valt(id) { this._s = { lap: "auto", urlap: null, ido: "12", kat: null, ho: null, ut: null }; this._o = null; this._valasztott = id; this._figyel(); }
  async _figyel() {
    if (!this._k) return;
    const sor = this._sor = (this._sor || 0) + 1; this._le?.(); this._le = null;
    try {
      const [autok] = await Promise.all([this._h.callWS({ type: "autonaplo/autok" }), nyelvet(this._h.language || this._h.locale?.language)]);
      if (sor !== this._sor) return;
      const nev = (this._c.auto || "").toLowerCase(); const a = nev ? autok.find((x) => x.nev.toLowerCase() === nev || x.id === this._c.auto) : autok.find((x) => x.id === (this._valasztott || mentett())) || autok[0];
      this._autok = nev ? [] : autok;
      if (!a) { this._k.innerHTML = `<div class="ures">${autok.length ? T`Nincs ilyen nevű jármű.` : T`Még nincs jármű. Vedd fel itt: Settings → Devices &amp; services → Add integration → Autónapló.`}</div>`; return; }
      this._id = a.id;
      const le = await this._h.connection.subscribeMessage(async (o) => { if (this._id !== a.id) return; this._o = o; await nyelvet(o.auto.nyelv || this._h.language || this._h.locale?.language); if (o === this._o && !this._s.urlap) this._rajz(); }, { type: "autonaplo/figyel", auto: a.id });
      if (sor !== this._sor) le(); else this._le = le;
    } catch (h) { if (sor === this._sor) this._k.innerHTML = `<div class="ures">${T`Nem érem el az Autónaplót.`} ${esc(h?.message)}</div>`; }
  }

  async _tesz(mit, fajta = "", adat = {}, azon = "") {
    return this._h.callWS({ type: "autonaplo/tesz", auto: this._id, mit, fajta, adat, azon });
  }
  _szol(t) { this._t = t; this._rajz(); clearTimeout(this._to); this._to = setTimeout(() => { this._t = null; this._k.querySelector(".toast")?.remove(); }, 5000); }

  async _katt(a, v, b) {
    const s = this._s;
    if (a === "lap") { s.lap = v; s.urlap = null; s.ut = null; this._rajz(true); }
    else if (a === "urlap") { s.urlap = JSON.parse(v); this._rajz(true); }
    else if (a === "megse") { s.urlap = null; this._rajz(true); }
    else if (a === "mind") { s.mind = true; this._rajz(); }
    else if (a === "ido") { s.ido = v; s.ho = null; this._rajz(); }
    else if (a === "kat") { s.kat = s.kat === v ? null : v; this._rajz(); }
    else if (a === "ho") { s.ho = v; this._rajz(); }
    else if (a === "tipus") this._tesz("ment", "auto", { tipus: v });
    else if (a === "szin") this._tesz("ment", "auto", { szin: v });
    else if (a === "ut") { s.ut = v; s.pontok = null; this._rajz(true); try { s.pontok = await this._h.callWS({ type: "autonaplo/ut", auto: this._id, azon: v }); } catch { s.pontok = []; } if (s.ut === v) this._rajz(); }
    else if (a === "utki") { s.ut = null; this._rajz(true); }
    else if (a === "tobb") { const f = b.closest("form"); b.disabled = true; try { await this._tesz("ment", "toltesek", { lista: f._tobb }); s.urlap = null; this._szol(T`Mentve.`); } catch (h) { b.disabled = false; this._hiba(f, h.message); } }
    else if (a === "en") { s.en = v; s.mind = false; this._rajz(); }
    else if (a === "jarmu") this._tesz("ment", "auto", { jarmu: v }).catch((h) => this._szol(h.message));
    else if (a === "hajtas") this._tesz("ment", "auto", { hajtas: v }).catch((h) => this._szol(h.message));
    else if (a === "szl") { s.szl = v; this._rajz(true); }
    else if (a === "kepvissza") { try { await this._tesz("ment", "auto", { kep: "" }); } catch (h) { this._szol(h.message); } }
    else if (a === "ev") { s.ev = v; this._rajz(); }
    else if (a === "tetel") { const h = b.closest("form").querySelector(".tetelek"); h.insertAdjacentHTML("beforeend", this._tet()); h.lastElementChild.querySelector("input").focus(); }
    else if (a === "tetelki") { const f = b.closest("form"); b.closest(".tet").remove(); this._tetossz(f); }
    else if (a === "ksl") { s.ksl = v; this._rajz(true); }
    else if (a === "stat") { s.stat = v; this._rajz(); }
    else if (a === "cel") { const c = this._o.celok[Number(v)]; s.celp = s.celp?.nev === c?.nev && c ? null : v === "kut" ? { nev: T`benzinkút` } : v === "tolto" ? { nev: T`elektromos töltőállomás` } : c; s.cel = ""; this._rajz(); }
    else if (a === "parkol") { b.disabled = true; try { await this._tesz("parkol", "", await this._hely()); this._szol(T`Parkolóhely elmentve.`); } catch (h) { this._szol(h.message); } }
    else if (a === "ora") { try { await this._tesz("parkolo_ido", "", { perc: Number(v) }); this._szol(Number(v) ? T`Lejárat előtt 10 perccel szólok.` : T`Időzítő törölve.`); } catch (h) { this._szol(h.message); } }
    else if (a === "pdf") this._letolt("szerviztortenet.pdf", "szerviztortenet.pdf");
    else if (a === "csvt") this._letolt("export.csv?mit=toltes", "autonaplo_toltes.csv");
    else if (a === "csv") this._letolt("export.csv", "autonaplo.csv");
    else if (a === "utcsv") this._letolt(`utak.csv?ho=${s.utho || this._o.ma.slice(0, 7)}&cel=${s.utcel || ""}`, "utnyilvantartas.csv");
    else if (a === "utcel") { s.utcel = v; this._rajz(); }
    else if (a === "cimke") { const [id, c] = v.split("|"); this._tesz("ment", "ut", { id, cel: c }).catch((h) => this._szol(h.message)); }
    else if (a === "evszak") { s.evszak = v; this._rajz(); }
    else if (a === "pipa") { const [e, id, k] = v.split("|"); this._tesz("ment", "lista", { evszak: e, tetel: id, kesz: k === "1" }).catch((h) => this._szol(h.message)); }
    else if (a === "importki") { s.imp = null; this._rajz(); }
    else if (a === "importbe") { b.disabled = true; this._import(s.imp.fajl, null, true, s.imp.r.jarmu || ""); }
    else if (a === "importauto") this._import(s.imp.fajl, null, false, v);
    else if (a === "fotoki") { const f = b.closest("form"); f.kepek.value = f.kepek.value.split(",").filter((x) => x !== v).join(","); b.parentElement.remove(); }
    else if (a === "kep") { const d = b.closest("form").querySelector(".kephely"); if (d.innerHTML) { d.innerHTML = ""; return; } try { const r = await this._h.fetchWithAuth(`/api/autonaplo/${this._id}/foto/${v}`); if (!r.ok) throw 0; const u = URL.createObjectURL(await r.blob()); d.innerHTML = `<img class="fot" alt="${T`Mentett fotó`}" src="${u}">`; d.firstChild.onload = () => URL.revokeObjectURL(u); } catch { this._hiba(b.closest("form"), T`A fotó már nincs meg.`); } }
    else if (a === "torol") {
      if (b.dataset.b !== "1") { b.dataset.b = "1"; b.textContent = T`Biztosan törlöd? Koppints újra.`; return; }
      const [f, id] = v.split("|"); try { await this._tesz("torol", f, {}, id); s.urlap = null; s.ut = null; this._szol(T`Törölve.`); } catch (h) { this._szol(h.message); }
    } else if (a === "utgomb") { b.disabled = true; try { await this._tesz(v); if (v === "ut_vege") this._szol(T`Az út lezárva. A 300 méternél rövidebbet nem mentem el.`); } catch (h) { this._szol(h.message); } }
  }

  async _kuld(f) {
    // nem f.elements: a HA polyfillje felülírja, és azt nem lehet bejárni
    const d = {}; for (const el of f.querySelectorAll("input,select")) if (el.name) d[el.name] = el.type === "checkbox" ? el.checked : el.value.trim();
    for (const k of ["liter", "osszeg", "km", "ismet_ho", "ismet_km", "be", "je", "bh", "jh", "km_eddig", "fent_km", "dij", "tol", "ig", "sugar", "perc", "tav"]) if (d[k]) { const n = szam(d[k]); if (n == null) { this._hiba(f, T`Csak számot írj a mezőbe.`); return; } d[k] = n; }
    if (f.dataset.f === "koltseg") {
      d.tetelek = []; for (const t of f.querySelectorAll(".tet")) { const [n, a] = [...t.querySelectorAll("input")].map((i) => i.value.trim()), x = a ? szam(a) : 0; if (x == null) { this._hiba(f, T`Csak számot írj a mezőbe.`); return; } if (n) d.tetelek.push({ nev: n, osszeg: x }); else if (x) { this._hiba(f, T`Írd be, melyik tétel volt.`); return; } }
      if (!d.nev && !d.tetelek.length) { this._hiba(f, T`Írd be, mi volt.`); return; }
      d.kesz = [...f.querySelectorAll("[data-em]:checked")].map((x) => x.dataset.em);
    }
    const g = f.querySelector(".cta"); g.disabled = true;
    try {
      const u = this._s.urlap;
      const r = ["elvegez", "gumicsere", "parkolo_fizet"].includes(f.dataset.f) ? await this._tesz(f.dataset.f, "", d, u.id || "") : await this._tesz("ment", f.dataset.f, { ...d, ...(u.id ? { id: u.id } : {}) });
      this._s.urlap = null; this._szol(r?.figyelmeztetes ? `${T`Mentve, de nézd meg a km-t:`} ${r.figyelmeztetes}` : T`Mentve.`);
    } catch (h) { g.disabled = false; this._hiba(f, h.message || T`Nem sikerült menteni.`); }
  }
  _hely() { return new Promise((r) => navigator.geolocation && window.isSecureContext ? navigator.geolocation.getCurrentPosition((p) => r({ lat: p.coords.latitude, lon: p.coords.longitude }), () => r({}), { enableHighAccuracy: true, timeout: 10000 }) : r({})); }
  async _foto(t) {
    const f = t.form, mit = t.dataset.mit, file = t.files[0]; t.value = ""; if (!file) return; const g = t.parentElement, sp = g.querySelector("span"), sz0 = sp.textContent;
    g.setAttribute("aria-disabled", "true"); sp.textContent = T`Olvasom…`; this._hiba(f, "");
    try {
      const bl = file.type === "application/pdf" ? file : await this._kicsi(file), v = await this._h.fetchWithAuth(`/api/autonaplo/${this._id}/kep/${mit}`, { method: "POST", body: bl }), r = await v.json();
      if (!v.ok) throw new Error(r.message || T`Nem sikerült feltölteni.`); if (!f.isConnected) return;
      if (r.kep) f.kep.value = r.kep;
      if (r.tobb?.length > 1) { f._tobb = r.tobb; f.querySelector(".tobb").innerHTML = `<div class="d" style="margin-bottom:8px">${T`Több töltés van a képen, a legfelsőt írtam be. Felvehetem mindet, a már meglévőket kihagyom.`}</div><button class="msd" type="button" data-a="tobb">${T`Mind a ${r.tobb.length} felvétele`}</button>`; }
      if (f.querySelector(".valto")) { f._dev = r.eredeti ? r : null; f.querySelector(".valto").innerHTML = r.eredeti ? `<div class="d" style="margin-bottom:8px">${T`A blokkon ${sz(r.eredeti, 2)} ${J(r.deviza)} áll. Írd be az árfolyamot, és átváltom.`}</div><label class="m"><span>${r.deviza === "HUF" ? `1 ${J()} = ? Ft` : `1 ${J(r.deviza)} = ? ${J()}`}</span><input data-v="arfolyam" inputmode="decimal" enterkeyhint="done" autocomplete="off"></label>` : ""; if (r.eredeti) f.osszeg.value = ""; }
      const be = (n, x) => { if (x != null && x !== "" && f[n]) f[n].value = String(x).replace(".", TZ); };
      if (mit === "km") { be("km", r.km); if (!r.hiba && r.km != null && r.elso) this._szol(T`Ez az első óraállás, nincs mihez hasonlítanom. Nézd meg, jól olvastam-e.`); if (!r.hiba && r.km == null) r.hiba = T`Nem találtam biztos km-állást a képen, írd be kézzel.`; }
      else { be("liter", r.liter); be("osszeg", r.osszeg); if (r.datum && f.datum) f.datum.value = r.datum; be("kut", r.kut); if (mit === "blokk" && !r.hiba && !r.biztos) r.hiba = T`Nem minden adat biztos. ` + (r.figyelmeztetes || []).join(" ") + T` Hasonlítsd össze a blokkal.`; if (mit === "blokk" && !r.hiba && !r.datum) r.hiba = T`A dátumot nem találtam a blokkon, a mai napot hagytam benne. Nézd meg.`; if (mit === "parkolas" && !r.hiba && r.osszeg == null) r.hiba = T`Az összeget nem találtam meg, írd be kézzel.`; f.liter?.dispatchEvent(new Event("input", { bubbles: true })); }
      if (r.hiba) this._hiba(f, r.hiba); else if (mit === "blokk" && r.kedvezmeny) this._szol(T`Az üzemanyag kedvezményét levontam: ${ft(r.kedvezmeny)}.`); sp.textContent = r.hiba ? sz0 : mit === "szamla" ? T`Fotó csatolva` : T`Beolvasva, nézd át`;
    } catch (h) { this._hiba(f, h.message || T`Nem sikerült beolvasni.`); sp.textContent = sz0; }
    g.removeAttribute("aria-disabled");
  }
  async _letolt(ut, nev) { try { const r = await this._h.callWS({ type: "auth/sign_path", path: `/api/autonaplo/${this._id}/${ut}`, expires: 120 }); const l = document.createElement("a"); l.href = r.path; l.download = nev; document.body.append(l); l.click(); l.remove(); } catch (h) { this._szol(h.message); } }
  async _import(fajl, t, ment, jarmu = "") {
    if (!fajl) return; const s = this._s; if (t) t.value = ""; s.imp = { fajl, r: null }; if (!ment) this._rajz();
    try {
      const v = await this._h.fetchWithAuth(`/api/autonaplo/${this._id}/import?ment=${ment ? 1 : 0}${jarmu ? `&jarmu=${encodeURIComponent(jarmu)}` : ""}`, { method: "POST", body: fajl }), r = await v.json();
      if (!v.ok) throw new Error(r.message || T`Nem sikerült beolvasni.`);
      if (ment) { s.imp = null; this._szol(T`Átvett bejegyzések: ${r.tankolas}, egyéb költségek: ${r.koltseg}.`); } else { s.imp = { fajl, r }; this._rajz(); }
    } catch (h) { s.imp = null; this._szol(h.message || T`Nem sikerült beolvasni.`); }
  }
  async _kicsi(file) {
    const u = URL.createObjectURL(file), i = new Image(); i.src = u; try { await i.decode(); } catch { throw new Error(T`Ezt a képet nem tudom megnyitni.`); }
    const m = Math.min(1, 1800 / Math.max(i.naturalWidth, i.naturalHeight)), c = document.createElement("canvas"); c.width = Math.round(i.naturalWidth * m); c.height = Math.round(i.naturalHeight * m); c.getContext("2d").drawImage(i, 0, 0, c.width, c.height); URL.revokeObjectURL(u);
    return new Promise((r) => c.toBlob(r, "image/jpeg", .85));
  }
  async _iratfoto(t) {
    const f = t.form, F = [...t.files], g = t.parentElement, sp = g.querySelector("span"), sz0 = sp.textContent; t.value = ""; if (!F.length) return;
    g.setAttribute("aria-disabled", "true"); f.querySelector(".cta").disabled = true; sp.textContent = T`Mentem…`; this._hiba(f, "");
    try {
      for (const x of F) {
        if (f.kepek.value.split(",").filter(Boolean).length >= 8) throw new Error(T`Egy irathoz legfeljebb 8 fotó fér.`);
        const v = await this._h.fetchWithAuth(`/api/autonaplo/${this._id}/kep/irat`, { method: "POST", body: await this._kicsi(x) }), r = await v.json(); if (!v.ok) throw new Error(r.message || T`Nem sikerült feltölteni.`);
        f.kepek.value = [f.kepek.value, r.kep].filter(Boolean).join(","); await this._iratkepek(f, [r.kep]);
      }
    } catch (h) { this._hiba(f, h.message); }
    sp.textContent = sz0; g.removeAttribute("aria-disabled"); f.querySelector(".cta").disabled = false;
  }
  async _iratkepek(f, L) {
    for (const k of L) try {
      const r = await this._h.fetchWithAuth(`/api/autonaplo/${this._id}/foto/${k}`); if (!r.ok) continue; const u = URL.createObjectURL(await r.blob()); if (!f.isConnected) return;
      const d = document.createElement("div"); d.className = "fk"; d.innerHTML = `<img class="fot" alt="${T`Irat fotója`}"><button class="kk" type="button" data-a="fotoki" data-v="${esc(k)}" aria-label="${T`Fotó törlése`}">${ik("kuka", 20)}</button>`; d.firstChild.onload = () => URL.revokeObjectURL(u); d.firstChild.src = u; f.querySelector(".kepek").append(d);
    } catch { /* a többi fotó attól még megjelenik */ }
  }
  _fg(mit, l) { const pdf = mit === "toltes" ? ",application/pdf" : ""; return `<label class="gomb">${ik("foto", 22)}<span aria-live="polite">${l}</span><input type="file" accept="image/*${pdf}" data-mit="${mit}" aria-label="${l}"></label>`; }
  _kepsor(k) { return `<input type="hidden" name="kep" value="${esc(k ?? "")}">${k ? `<button class="msd" type="button" data-a="kep" data-v="${esc(k)}">${T`Mentett fotó megnézése`}</button><div class="kephely"></div>` : ""}`; }
  _kutak() {
    const c = this._h.config?.country || { hu: "HU", de: "DE", sk: "SK", ro: "RO", sr: "RS" }[NY];
    return { HU: ["MOL", "OMV", "Shell", "M-Petrol", "Orlen", "Auchan"], DE: ["Aral", "Shell", "Esso", "TotalEnergies", "JET", "AVIA"], AT: ["OMV", "Shell", "BP", "Eni", "JET"], SK: ["Slovnaft", "OMV", "Shell", "Orlen"], RO: ["Petrom", "OMV", "MOL", "Rompetrol", "Lukoil"], RS: ["NIS Petrol", "Gazprom", "MOL", "OMV", "Lukoil", "EKO"] }[c] || ["Shell", "BP", "Esso"];
  }
  _tet(n = "", a = "") { return `<div class="tet"><label class="m"><span>${T`Tétel`}</span><input value="${esc(n)}" autocomplete="off" placeholder="${T`pl. Levegőszűrő`}"></label><label class="m"><span>${T`Ára, ${J()}`}</span><input data-t="ar" value="${esc(a)}" inputmode="decimal" autocomplete="off"></label><button class="kk" type="button" data-a="tetelki" aria-label="${T`Tétel törlése`}">${ik("kuka", 20)}</button></div>`; }
  _tetossz(f) { const o = [...f.querySelectorAll("[data-t=ar]")].reduce((r, i) => r + (szam(i.value) || 0), 0); f.osszeg.value = o ? String(Math.round(o * 100) / 100).replace(".", TZ) : ""; }
  _hiba(f, t) { f.querySelector(".hiba").textContent = t; }

  // ---- rajzolás ----
  _rajz(fel) {
    if (!this._o) return; PZ = this._o.penznem; const o = this._nez(this._o), s = this._s;
    const lapja = () => s.urlap ? this._urlap(o, s.urlap) : { auto: () => this._auto(o), tank: () => this._tank(o), szerviz: () => this._szerviz(o), utak: () => this._utak(o), ktg: () => this._ktg(o), kar: () => this._kar(o), park: () => this._park(o), irat: () => this._irat(o), adat: () => this._adat(o), beall: () => this._beall(o), kis: () => this._kis(o), ev: () => this._ev(o) }[s.lap]();
    let t; try { t = lapja(); } catch (h) { console.error("autonaplo", h); t = `<div class="g ures" role="alert">${T`Ezt az oldalt nem tudtam megnyitni: ${esc(h.message)}`}</div>${s.lap === "auto" && !s.urlap ? "" : `<button class="msd" data-a="lap" data-v="auto">${T`Vissza`}</button>`}`; }
    const n = [["auto", o.auto.jarmu === "motor" ? T`Motor` : T`Autó`], ["tank", o.hajtas === "elektromos" ? T`Töltés` : T`Tankolás`], ["szerviz", T`Szerviz`], ["utak", T`Utak`], ["ktg", T`Költségek`]];
    this._k.innerHTML = `<div class="b">${t}</div>${this._t ? `<div class="toast" role="status">${esc(this._t)}</div>` : ""}<nav class="nav" aria-label="${T`Autónapló`}">${n.map(([k, c]) => `<button data-a="lap" data-v="${k}" aria-label="${c}" ${s.lap === k || (k === "auto" && ["kar", "park", "irat", "adat", "beall"].includes(s.lap)) ? 'aria-current="page"' : ""}>${ik(k === "tank" && o.hajtas === "elektromos" ? "villam" : k === "auto" && o.auto.jarmu === "motor" ? "motor" : k)}</button>`).join("")}</nav>`;
    if (s.urlap?.f === "irat") { const f = this._k.querySelector("form"); if (f?.kepek.value) this._iratkepek(f, f.kepek.value.split(",")); }
    if (s.lap === "utak" && !s.urlap && s.ut && s.pontok?.length > 1) this._terkep(s.pontok);
    if (s.lap === "park" && !s.urlap && o.parkolas) this._terkep([[o.parkolas.lat, o.parkolas.lon]]); if (s.lap === "utak" && !s.ut && !s.urlap) this._nav();
    if (fel && this.getBoundingClientRect().top < 0) this.scrollIntoView({ block: "start" });
  }
  // saját kép: a teljesen átlátszó szélt levágja, átlátszóság nélkül JPEG lesz belőle
  async _autokep(t) {
    const g = t.parentElement, sp = (t.isConnected ? this._k.querySelector(".gomb span") : g.querySelector("span")) || document.createElement("span"), sz0 = sp.textContent, file = t.files[0]; t.value = ""; if (!file) return;
    sp.textContent = T`Mentem…`; g.setAttribute("aria-disabled", "true");
    try {
      const u = URL.createObjectURL(file), i = new Image(); i.src = u; try { await i.decode(); } catch { throw new Error(T`Ezt a képet nem tudom megnyitni.`); }
      const m = Math.min(1, 1200 / Math.max(i.naturalWidth, i.naturalHeight)); let c = document.createElement("canvas"); const W = c.width = Math.max(1, Math.round(i.naturalWidth * m)), H = c.height = Math.max(1, Math.round(i.naturalHeight * m)), x = c.getContext("2d"); x.drawImage(i, 0, 0, W, H); URL.revokeObjectURL(u);
      const p = x.getImageData(0, 0, W, H).data; let a = W, b = H, k = -1, l = -1, n = 0;
      for (let y = 0, q = 3; y < H; y++) for (let z = 0; z < W; z++, q += 4) if (p[q] > 16) { if (z < a) a = z; if (z > k) k = z; if (y < b) b = y; if (y > l) l = y; } else n++;
      const at = n > W * H * .02 && k >= a; if (at) { const v = document.createElement("canvas"); v.width = k - a + 1; v.height = l - b + 1; v.getContext("2d").drawImage(c, a, b, v.width, v.height, 0, 0, v.width, v.height); c = v; }
      const bl = await new Promise((r) => at ? c.toBlob(r, "image/webp", .88) : c.toBlob(r, "image/jpeg", .86)), v = await this._h.fetchWithAuth(`/api/autonaplo/${this._id}/kep/auto`, { method: "POST", body: bl }), r = await v.json(); if (!v.ok) throw new Error(r.message || T`Nem sikerült feltölteni.`);
      await this._tesz("ment", "auto", { kep: r.kep }); this._szol(T`Mentve.`);
    } catch (h) { this._szol(h.message); sp.textContent = sz0; g.removeAttribute("aria-disabled"); }
  }
  _sajat(w) {
    const k = this._o.auto.kep, u = KEPEK.get(k); if (!k) return ""; if (u === null) return "";
    if (!u) this._kepbe(k); return `<img class="sajat ${u?.at ? "at" : ""}" alt="${esc(this._o.auto.nev)}" style="max-width:${w}" ${u ? `src="${u.src}"` : ""}>`;
  }
  async _kepbe(k) {
    if (this._tolt === k) return; this._tolt = k;
    try { const r = await this._h.fetchWithAuth(`/api/autonaplo/${this._id}/foto/${k}`); if (!r.ok) throw r.status; const b = await r.blob(); KEPEK.set(k, { src: URL.createObjectURL(b), at: b.type !== "image/jpeg" }); } catch (h) { if (h === 404) KEPEK.set(k, null); }
    this._tolt = null; if (KEPEK.has(k) && !this._s.urlap && ["auto", "kar"].includes(this._s.lap)) this._rajz();
  }
  _kocsi(t, szin, w) {
    const [n, a, b] = TIPUS[t] || TIPUS.hatch; if (!TIPUS[t]) t = "hatch";
    return `<div class="car" role="img" aria-label="${n}" style="width:${w};aspect-ratio:${a}/${b};--m:url(${ALAP}${t}-maszk.webp)"><img src="${ALAP}${t}-alap.webp" alt=""><i style="background:${esc(szin)}"></i><img src="${ALAP}${t}-feny.webp" alt=""></div>`;
  }
  _gyuru(p, c) { const k = 113.1; return `<svg aria-hidden="true" width="36" height="36" viewBox="0 0 44 44" style="flex:none"><circle cx="22" cy="22" r="18" fill="none" stroke="#3a3f49" stroke-width="4"/><circle cx="22" cy="22" r="18" fill="none" stroke="${c}" stroke-width="4" stroke-linecap="round" stroke-dasharray="${Math.max(k * p, 1).toFixed(1)} ${k}" transform="rotate(-90 22 22)"/></svg>`; }
  _u(d) { return `data-a="urlap" data-v="${esc(JSON.stringify(d))}"`; }
  _hatra(e) { const n = e.nap, k = e.hatra_km; const r = n == null ? k : k == null ? n : (e.allapot === "lejart" ? (n < 0 ? n : k) : n / 30 <= k / 1000 ? n : k); const az = r === n && n != null; return r < 0 ? T`Lejárt` : az ? (n === 0 ? T`Ma` : T`${sz(n)} nap`) : `${sz(k)} km`; }
  _mikor(e) { return [e.datum && nap(e.datum), e.km != null && T`${sz(e.km)} km-nél`].filter(Boolean).join(T`, vagy `); }

  _otthon(p) { return this._o.celok.some((c) => c.otthon && Math.hypot((c.lat - p.lat) * 111320, (c.lon - p.lon) * 111320 * Math.cos(p.lat * Math.PI / 180)) < 150); }
  _miota(i) { const p = Math.max(0, Math.round((Date.now() - new Date(i)) / 60000)); return p < 60 ? T`${p} perce` : p < 1440 ? T`${Math.floor(p / 60)} órája` : T`${Math.floor(p / 1440)} napja`; }
  _lejar(p) { if (!p.lejar) return ""; const m = Math.round((new Date(p.lejar) - Date.now()) / 60000); return m <= 0 ? T`Lejárt` : T`Fizetve eddig: ${new Date(p.lejar).toTimeString().slice(0, 5)}`; }
  _park(o) {
    const p = o.parkolas, fej = `<div class="sor" style="justify-content:flex-start"><button class="kk" data-a="lap" data-v="auto" aria-label="${T`Vissza`}">${ik("vissza")}</button><h1 style="font-size:24px">${T`Parkolás`}</h1></div>`;
    const zon = o.pzonak.length ? `<h2 style="margin-top:6px">${T`Fizetős helyeim`}</h2>${o.pzonak.map((z) => `<button class="g li" ${this._u({ f: "pzona", id: z.id })}><span><span style="font-weight:500;display:block">${esc(z.nev)}</span><span class="d">${z.hetvege ? T`Minden nap` : T`Hétköznap`} ${z.tol}:00–${z.ig}:00</span></span><span style="white-space:nowrap">${T`${ft(z.dij)}/óra`}</span></button>`).join("")}` : "";
    if (!p) return `${fej}<div class="g ures">${T`Most nincs mentett parkolóhely. Út végén magától bekerül, vagy mentsd el itt.`}</div><button class="cta" data-a="parkol">${ik("park")}Itt parkolok</button>${zon}`;
    const ll = `${p.lat},${p.lon}`;
    return `${fej}<div class="ter"></div><div class="sor"><div><div style="font-size:20px;font-weight:500">${esc(p.zona) || (o.auto.jarmu === "motor" ? T`Itt áll a motor` : T`Itt áll az autó`)}</div><div class="d">${this._miota(p.ido)}</div></div><div class="${this._lejar(p) === T`Lejárt` ? "lej" : ""}">${this._lejar(p)}</div></div>
    <a class="cta" style="text-decoration:none" target="_blank" rel="noreferrer" href="https://www.google.com/maps/dir/?api=1&travelmode=walking&destination=${ll}">${ik("cel")}${o.auto.jarmu === "motor" ? T`Vissza a motorhoz` : T`Vissza az autóhoz`}</a>
    <button class="msd" ${this._u({ f: "parkolo_fizet" })}>${T`Parkolási díj rögzítése`}</button>
    <div class="g"><div class="d" style="margin-bottom:10px">${T`Szóljon lejárat előtt 10 perccel. Meddig fizettél?`}</div><div class="chk">${[[30, T`30 perc`], [60, T`1 óra`], [120, T`2 óra`], [180, T`3 óra`]].map(([m, l]) => `<button data-a="ora" data-v="${m}">${l}</button>`).join("")}${p.lejar ? `<button data-a="ora" data-v="0">${T`Törlés`}</button>` : ""}</div></div>
    <button class="msd" ${this._u({ f: "pzona" })}>${T`Ez a hely fizetős`}</button><button class="msd" data-a="torol" data-v="parkolas|">${T`Parkolóhely törlése`}</button>${zon}`;
  }
  _navkartya(o) {
    const s = this._s; return `<div class="g" style="display:flex;flex-direction:column;gap:10px"><h2>${T`Navigálás`}</h2><label class="m"><span>${T`Hova?`}</span><input data-v="cel" enterkeyhint="done" autocomplete="off" placeholder="${T`Cím vagy hely neve`}" value="${esc(s.cel ?? "")}"></label><div class="chk">${o.celok.map((c, i) => `<button data-a="cel" data-v="${i}" aria-pressed="${s.celp?.nev === c.nev}">${esc(c.nev)}</button>`).join("")}${o.hajtas === "elektromos" ? "" : `<button data-a="cel" data-v="kut" aria-pressed="${s.celp?.nev === T`benzinkút`}">${T`Benzinkút`}</button>`}${o.hajtas === "uzemanyag" ? "" : `<button data-a="cel" data-v="tolto" aria-pressed="${s.celp?.nev === T`elektromos töltőállomás`}">${T`Töltőállomás`}</button>`}</div><div class="k2"><a class="gomb" data-n="waze" target="_blank" rel="noreferrer">${ik("cel", 20)}Waze</a><a class="gomb" data-n="maps" target="_blank" rel="noreferrer">${ik("cel", 20)}Google Maps</a></div>${o.koveto ? `<label class="p">${T`Az út rögzítése is induljon`}<input type="checkbox" data-v="navut" ${o.auto.nav_ut === false ? "" : "checked"}></label><div class="d">${T`Magától lezárja, ha 20 percig nem mozogsz.`}</div>` : ""}</div>`;
  }
  _nav() {
    const s = this._s, c = s.celp, q = (s.cel || "").trim() || (c && c.lat == null ? c.nev : ""), pt = !q && c ? `${c.lat},${c.lon}` : "";
    for (const a of this._k.querySelectorAll("[data-n]")) {
      const kell = q || pt; a.setAttribute("aria-disabled", kell ? "false" : "true"); if (!kell) { a.removeAttribute("href"); continue; }
      a.href = a.dataset.n === "waze" ? `https://waze.com/ul?${pt ? "ll=" + pt : "q=" + encodeURIComponent(q)}&navigate=yes` : q && c && c.lat == null && !s.cel ? `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(q)}` : `https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent(q || pt)}`;
    }
  }
  _gumik(o) {
    const mo = o.auto.jarmu === "motor", g = o.gumi.szettek, P = KER(mo), EV = { nyari: T`Nyári`, teli: T`Téli`, negy: T`Négyévszakos` }, f = g.find((x) => x.fent), kor = (x) => { const e = (x.gyartva || "").match(/(20\d\d)/); return e ? Number(o.ma.slice(0, 4)) - Number(e[1]) : null; };
    const pr = (x) => x.min_profil == null ? "" : `<div class="prof" ${mo ? 'style="grid-template-columns:repeat(2,1fr)"' : ""}>${P.map(([k, l]) => `<div><div style="font-size:20px;font-weight:500" class="${x.profil[k] != null && x.profil[k] < x.hatar ? "lej" : ""}">${sz(x.profil[k], 1)}<span class="d" style="font-size:13px"> ${T`mm`}</span></div><div class="d" style="font-size:12px">${l}</div></div>`).join("")}</div>`;
    return `${f ? `<button ${this._u({ f: "gumi", id: f.id })} style="display:flex;flex-direction:column;gap:12px;width:100%"><img src="${ALAP}${mo ? "motorkerek" : "kerek"}.webp" alt="" style="width:min(62%,240px);margin:0 auto;display:block"><div style="text-align:center;width:100%"><div style="font-size:22px;font-weight:500">${esc(f.nev)}</div><div class="d">${[EV[f.evszak], esc(f.meret), kor(f) != null && T`${kor(f)} éves`].filter(Boolean).join(", ")}</div>${o.gumi.fent_datum ? `<div class="d">${o.gumi.fent_km == null ? T`Fent van: ${nap(o.gumi.fent_datum)} óta` : o.gumi.fent_becsult ? T`Fent van: ${nap(o.gumi.fent_datum)} óta, kb. ${sz(o.gumi.fent_km)} km-től` : T`Fent van: ${nap(o.gumi.fent_datum)} óta, ${sz(o.gumi.fent_km)} km-től`}</div>` : ""}</div></button>
    <div class="k2"><div class="g t"><b>${sz(f.szezon_km)} km</b><span class="d">${T`Felszerelés óta`}</span></div><div class="g t"><b>${sz(f.km_ossz)} km</b><span class="d">${T`Összesen futott`}</span></div></div>${f.min_profil != null ? `<div class="g">${pr(f)}${f.csere ? `<div class="lej" style="margin-top:12px;font-size:15px">${f.evszak === "teli" ? T`4 mm alatt már nem számít téli guminak.` : T`Elkopott, ideje cserét tervezni.`}</div>` : ""}</div>` : ""}` : `<div class="g ures">${g.length ? T`Még nincs megjelölve, melyik szett van fent.` : T`Vedd fel a szettjeidet, és látni fogod, melyik mennyit futott és mennyire kopott.`}</div>`}
    ${g.filter((x) => !x.fent).map((x) => `<div class="g" style="display:flex;flex-direction:column;gap:12px"><button class="sor" ${this._u({ f: "gumi", id: x.id })}><span><span style="font-weight:500;display:block">${esc(x.nev)}</span><span class="d">${[esc(x.meret), x.hol && T`itt van: ${esc(x.hol)}`, x.km_ossz && `${sz(x.km_ossz)} km`].filter(Boolean).join(", ") || EV[x.evszak]}</span></span>${ik("nyil", 20)}</button>${pr(x)}<button class="msd" ${this._u({ f: "gumicsere", id: x.id })}>${T`Ezt szereltük fel`}</button></div>`).join("")}
    <button class="cta" ${this._u({ f: "gumi" })}>${T`Új szett`}</button>`;
  }
  _vonal(ert, cimke, szin) {
    if (ert.length < 3) return `<div class="d" style="padding:10px 0">${T`Három adattól rajzolok görbét.`}</div>`;
    const lo = Math.min(...ert), hi = Math.max(...ert), k = hi - lo || 1, W = 320, H = 92, p = ert.map((v, i) => [6 + i * (W - 12) / (ert.length - 1), 10 + (hi - v) / k * (H - 20)]), u = p[p.length - 1];
    return `<svg role="img" aria-label="${cimke}: ${T`Legkisebb`} ${eg(lo)}, ${T`Legnagyobb`} ${eg(hi)}, ${T`Most`} ${eg(ert[ert.length - 1])}" viewBox="0 0 ${W} ${H}" style="width:100%;display:block;margin:8px 0 4px;overflow:visible"><polyline points="${p.map((q) => q.map((n) => n.toFixed(1)).join()).join(" ")}" fill="none" stroke="${szin}" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"/><circle cx="${u[0]}" cy="${u[1].toFixed(1)}" r="5" fill="var(--p)"/></svg><div class="sor d" style="font-size:13px"><span>${T`Legkisebb`} ${eg(lo)}</span><span>${T`Legnagyobb`} ${eg(hi)}</span><span style="color:#fff">${T`Most`} ${eg(ert[ert.length - 1])}</span></div>`;
  }
  _statlap(o) {
    const s = this._s, st = s.stat || "tank", TK = o.tankolas, K = Object.keys(KAT), ma = o.ma, ev = ma.slice(0, 4), ho = ma.slice(0, 7), [ye, he] = ho.split("-").map(Number), eho = he === 1 ? `${ye - 1}-12` : `${ye}-${String(he - 1).padStart(2, "0")}`;
    const tv = Object.keys(o.havi).some((h) => h.startsWith(String(ye - 1)));
    const er = (sz1, k) => Object.entries(o.havi).filter(([h]) => h.startsWith(sz1)).reduce((r, [, v]) => r + (k ? v[k] || 0 : K.reduce((q, x) => q + (v[x] || 0), 0)), 0);
    const leg = (L, k, m) => L.length ? L.reduce((a, b) => (m * b[k] < m * a[k] ? b : a)) : null, atl = (L, f) => L.length ? L.reduce((r, x) => r + f(x), 0) / L.length : null, napk = (a, b) => Math.round((new Date(b) - new Date(a)) / 864e5);
    const par = (L) => `<div class="par">${L.map(([v, l, m]) => `<div><b>${v}</b><span class="d">${l}</span>${m ? `<span class="d" style="font-size:12px">${m}</span>` : ""}</div>`).join("")}</div>`, kart = (c, n, L, x = "") => `<div class="g"><div class="d">${c}</div>${n ? `<div class="nagy" style="font-size:34px;margin:6px 0 ${L ? 14 : 2}px">${n}</div>` : '<div style="height:8px"></div>'}${L ? par(L) : ""}${x}</div>`;
    const e = (v, t, m) => v == null ? "–" : `${sz(v, t)}<span style="font-size:.6em;letter-spacing:0;color:var(--d)"> ${m}</span>`, e2 = (v, x = "") => v == null ? "–" : `${eg(v)}<span style="font-size:.6em;letter-spacing:0;color:var(--d)"> ${J()}${x}</span>`, hol = (t) => t ? [nap(t.datum), esc(t.kut)].filter(Boolean).join(" ") : "";
    let be;
    if (st === "tank") {
      const F = TK.filter((t) => t.fogyasztas), A = TK.filter((t) => t.ar), olcso = leg(A, "ar", 1), draga = leg(A, "ar", -1), jo = leg(F, "fogyasztas", 1), ro = leg(F, "fogyasztas", -1), AT = o.el ? TK : TK.filter((t) => t.osszeg), kis = leg(AT, "osszeg", 1), nagy = leg(AT, "osszeg", -1), al = AT.reduce((r, t) => r + t.liter, 0);
      const l = TK.reduce((r, t) => r + t.liter, 0), f = TK.reduce((r, t) => r + t.osszeg, 0), kut = {}; for (const t of AT) if (t.kut) { const k = kut[t.kut] ||= [0, 0, 0]; k[0]++; k[1] += t.liter; k[2] += t.osszeg; }
      const kl = Object.entries(kut).map(([n, k]) => [n, k[0], k[2] / k[1]]).sort((a, b) => a[2] - b[2]);
      be = !TK.length ? `<div class="g ures">${T`Az első bejegyzés után itt lesznek a számok.`}</div>` : kart(T`Átlagfogyasztás`, e(o.atlag, 1, `${o.me}/100 km`), F.length ? [[e(jo.fogyasztas, 1, o.me), T`Legjobb`, hol(jo)], [e(ro.fogyasztas, 1, o.me), T`Legrosszabb`, hol(ro)]] : null, this._vonal(F.map((t) => t.fogyasztas).reverse().slice(-24), T`Fogyasztás`, "#dfe7f2"))
        + kart(o.el ? T`Átlagos áramár` : T`Átlagos literár`, e2(al ? f / al : null, `/${o.me}`), [[e2(olcso?.ar), T`Legolcsóbb`, hol(olcso)], [e2(draga?.ar), T`Legdrágább`, hol(draga)]], this._vonal(A.map((t) => t.ar).reverse().slice(-24), o.el ? T`Áramár` : T`Literár`, "#f2b35b"))
        + kart(o.el ? T`Töltések` : T`Tankolások`, sz(TK.length), [[e(l, 0, o.me), T`Összesen`], [e(l / TK.length, 1, o.me), o.el ? T`Átlagos töltés` : T`Átlagos tankolás`], [kis ? ft(kis.osszeg) : "–", T`Legkisebb számla`], [nagy ? ft(nagy.osszeg) : "–", T`Legnagyobb számla`], [e(TK.length > 1 ? napk(TK[TK.length - 1].datum, TK[0].datum) / (TK.length - 1) : null, 0, T`nap`), o.el ? T`Két töltés között` : T`Két tankolás között`], [AT.length ? ft(f / AT.length) : "–", T`Átlagos számla`]])
        + (kl.length ? `<div class="g"><div class="d" style="margin-bottom:6px">${o.el ? T`Töltőhelyek, átlagos árral` : T`Kutak, átlagos literárral`}</div>${kl.map(([n, d, a]) => `<div class="sor" style="min-height:40px"><span style="flex:1;font-weight:500">${esc(n)}</span><span class="d">${d}×</span><span style="min-width:84px;text-align:right">${eg(a)} ${J()}</span></div>`).join("")}</div>` : "");
    } else {
      const TM = [...o.tank.sorok, ...o.tolt.sorok]; const elso = [...TM.map((t) => t.datum), ...o.koltseg.map((k) => k.datum)].sort()[0] || ma, nk = Math.max(1, napk(elso, ma) + 1), mk = Math.max(1, nk / 30.44);
      const kmT = [...TM.filter((t) => t.km != null && !t.km_hiba).map((t) => [t.datum, t.km]), ...(o.km != null ? [[o.km_datum, o.km]] : [])].sort((a, b) => a[1] - b[1]), tav = kmT.length > 1 ? kmT[kmT.length - 1][1] - kmT[0][1] : 0, tn = kmT.length > 1 ? Math.max(1, napk(kmT[0][0], kmT[kmT.length - 1][0])) : 1;
      if (st === "ktg") {
        const ossz = er(""), egyeb = ossz - er("", "uzemanyag"), F = TK.filter((t) => t.ft_km), jo = leg(F, "ft_km", 1), ro = leg(F, "ft_km", -1), M = leg(Object.entries(o.havi).map(([h, v]) => ({ h, o: K.reduce((r, k) => r + (v[k] || 0), 0) })), "o", -1), N = leg(o.koltseg, "osszeg", -1);
        be = kart(T`Összes költség`, ft(ossz), [[ft(er(ev)), T`Idén`], [ft(er(ho)), T`Ebben a hónapban`], [tv ? ft(er(String(ye - 1))) : "–", T`Tavaly`], [ft(er(eho)), T`Előző hónapban`]])
          + kart(T`Egy kilométer ára, mindennel együtt`, e2(o.km_ar && tav ? o.km_ar + egyeb / tav : null, "/km"), [[e2(o.km_ar), KAT.uzemanyag[0]], [e2(tav ? egyeb / tav : null), T`Minden más`], [e2(jo?.ft_km), o.el ? T`Legolcsóbb töltés` : T`Legolcsóbb tank`, hol(jo)], [e2(ro?.ft_km), o.el ? T`Legdrágább töltés` : T`Legdrágább tank`, hol(ro)]])
          + kart(T`Átlagosan`, "", [[ft(ossz / nk), T`Naponta`], [ft(ossz / mk), T`Havonta`], [ft(ossz / nk * 365), T`Évente, ilyen tempóban`], [M ? ft(M.o) : "–", T`Legdrágább hónap`, M ? hon(M.h) : ""]])
          + (N ? kart(T`Legnagyobb egyéb tétel`, ft(N.osszeg), [[esc(N.nev), nap(N.datum)]]) : "");
      } else {
        const U = o.utak, le = leg(U, "tav", -1), LT = leg(TK.filter((t) => t.tav), "tav", -1), up = U.reduce((r, u) => r + u.perc, 0), ut = U.reduce((r, u) => r + u.tav, 0), H = Array.from({ length: 12 }, (_, i) => { const n = ye * 12 + he - 12 + i; return `${Math.floor(n / 12)}-${String(n % 12 + 1).padStart(2, "0")}`; }), hk = H.map((h) => er(h, "km")), mx = Math.max(1, ...hk);
        be = kart(T`Megtett út a napló kezdete óta`, e(tav, 0, "km"), [[e(er(ev, "km"), 0, "km"), T`Idén`], [e(er(ho, "km"), 0, "km"), T`Ebben a hónapban`], [e(tv ? er(String(ye - 1), "km") : null, 0, "km"), T`Tavaly`], [e(er(eho, "km"), 0, "km"), T`Előző hónapban`]])
          + `<div class="g"><div class="d">${T`Havonta, km`}</div><div class="osz" style="margin-top:4px">${H.map((h, i) => `<div style="flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:5px;height:140px;font-size:11px" class="d" aria-label="${HO[Number(h.slice(5)) - 1]}: ${sz(hk[i])} km"><span style="font-size:10px;letter-spacing:-.03em">${hk[i] ? Math.round(hk[i]) : ""}</span><i style="width:15px;height:${hk[i] ? Math.max(4, hk[i] / mx * 92) : 3}px"></i><span style="font-size:13px">${HB[Number(h.slice(5)) - 1]}</span></div>`).join("")}</div></div>`
          + kart(T`Átlagosan`, "", tav ? [[e(tav / tn, 0, "km"), T`Naponta`], [e(tav / tn * 30.44, 0, "km"), T`Havonta`], [e(tav / tn * 365, 0, "km"), T`Évente, ilyen tempóban`], [e(LT?.tav, 0, "km"), o.el ? T`Leghosszabb két töltés között` : T`Leghosszabb két tankolás között`, hol(LT)]] : null)
          + (U.length ? kart(U.length >= 200 ? T`Útnapló, az utolsó 200 út` : T`Útnapló`, sz(U.length), [[e(ut / U.length, 1, "km"), T`Átlagos út`], [e(le.tav, 1, "km"), T`Leghosszabb út`, nap(le.kezd)], [ido(up), T`Vezetéssel töltve`], [e(up ? ut / (up / 60) : null, 0, "km/h"), T`Átlagsebesség`]]) : "");
      }
    }
    return `<div class="chk">${[["tank", o.el ? T`Töltés` : T`Tankolás`], ["ktg", T`Költség`], ["tav", T`Távolság`]].map(([k, l]) => `<button data-a="stat" data-v="${k}" aria-pressed="${st === k}">${l}</button>`).join("")}</div>${st === "tav" ? "" : this._env(o)}${be}`;
  }
  _szeg(a, L, m) { return `<div class="cs">${L.map(([k, l]) => `<button data-a="${a}" data-v="${k}" aria-pressed="${m === k}">${l}</button>`).join("")}</div>`; }

  _auto(o) {
    const u = o.utolso, pk = o.parkolas && !o.folyamatban && !this._otthon(o.parkolas) ? o.parkolas : null;
    return `<div class="sor"><div>${this._autok?.length > 1 ? `<label class="valt"><h1 style="font-size:20px">${esc(o.auto.nev)}</h1>${ik("nyil", 18)}<select data-v="valt" aria-label="${T`Jármű választása`}">${this._autok.map((x) => `<option value="${esc(x.id)}" ${x.id === this._id ? "selected" : ""}>${esc(x.nev)}</option>`).join("")}</select></label>` : `<h1 style="font-size:20px">${esc(o.auto.nev)}</h1>`}<div class="d">${esc(o.auto.rendszam)}</div></div><span style="display:flex;align-items:center;gap:12px;flex:none">${o.folyamatban ? `<span class="lej" style="font-size:15px">${T`● Úton`}</span>` : ""}<label class="nyv">${ik("fold", 20)}<span aria-hidden="true">${NY.toUpperCase()}</span><select data-v="nyelv" aria-label="${T`Nyelv`}"><option value="">${T`Automatikus`}</option>${Object.entries(NYEL).map(([k, l]) => `<option value="${k}" ${o.auto.nyelv === k ? "selected" : ""}>${l}</option>`).join("")}</select></label></span></div>
    <button class="szp" data-a="lap" data-v="kar" aria-label="${T`Karosszéria és szín módosítása`}">${this._sajat("340px") || this._kocsi(o.auto.tipus, o.auto.szin, o.auto.jarmu === "motor" ? "min(74%,290px)" : "min(84%,340px)")}<i>${ik("ceruza", 18)}</i></button>
    <button ${this._u({ f: "oraallas" })} aria-label="${T`Új óraállás`}"><div class="nagy" style="font-size:52px">${o.km == null ? "– " : sz(o.km)}<span style="font-size:20px;letter-spacing:0;color:var(--d)"> km</span></div>
    ${o.km == null ? `<div class="d" style="margin-top:4px">${T`Koppints ide az első óraálláshoz`}</div>` : o.becsult_km > o.km ? `<div class="d" style="margin-top:4px">${T`Az utakkal együtt most kb. ${sz(o.becsult_km)} km`}</div>` : ""}</button>
    ${pk ? `<button class="g li" data-a="lap" data-v="park">${ik("park")}<span><span style="font-weight:500;display:block">${T`Itt parkolsz`}${pk.zona ? ": " + esc(pk.zona) : ""}</span><span class="d">${[this._miota(pk.ido), this._lejar(pk)].filter(Boolean).join(", ")}</span></span>${ik("nyil", 20)}</button>` : ""}
    <div class="k3">${[[sz(o.atlag, 1), `${o.me}/100 km`, T`Fogyasztás`], [kma(o.km_ar), `${J()}/km`, KAT.uzemanyag[0]], [sz(u?.tav), "km", o.el ? T`Utolsó töltés` : T`Utolsó tank`]].map(([v, e, l]) => `<div><div style="font-size:20px;font-weight:500;white-space:nowrap">${v}<span class="d"> ${e}</span></div><div class="d">${l}</div></div>`).join("")}</div>
    ${o.hatotav ? `<div class="d">${T`Kb. ${sz(o.hatotav.km)} km-re elég még az üzemanyag`}</div>` : ""}${o.megugrott ? `<button class="g li" data-a="lap" data-v="tank"><span><span class="lej" style="font-weight:500;display:block">${T`A fogyasztás ${o.megugrott.szazalek}%-kal nőtt`}</span><span class="d">${T`Nézd meg a guminyomást és a fékeket.`}</span></span>${ik("nyil", 20)}</button>` : ""}
    ${o.emlekezteto.length ? `<div class="k2">${o.emlekezteto.slice(0, 4).map((e) => `<button class="g t" ${this._u({ f: "elvegez", id: e.id })}><div class="sor"><b class="${e.allapot === "lejart" ? "lej" : ""}">${this._hatra(e)}</b>${this._gyuru(e.arany, e.allapot === "rendben" ? "#dfe7f2" : "var(--p)")}</div><div><div style="font-size:15px;font-weight:500">${esc(e.nev)}</div><div class="d" style="font-size:13px">${this._mikor(e)}</div></div></button>`).join("")}</div>` : `<button class="g ures" ${this._u({ f: "emlekezteto" })}>${o.hajtas === "elektromos" ? T`Még nincs emlékeztető. Koppints ide, és vedd fel a műszakit, a biztosítást vagy a matricát.` : T`Még nincs emlékeztető. Koppints ide, és vedd fel a műszakit, az olajcserét vagy a matricát.`}</button>`}
    ${o.hajtas === "hibrid" ? `<div class="k2"><button class="cta" ${this._u({ f: "tankolas" })}>${ik("tank")}${T`Tankolás`}</button><button class="cta" ${this._u({ f: "toltes" })}>${ik("villam")}${T`Töltés`}</button></div>` : this._ujt(o)}
    <div class="k2"><button class="g t" data-a="lap" data-v="irat">${ik("irat")}<span><span style="font-weight:500;display:block">${(o.auto.jarmu === "motor" ? T`Iratok` : T`Kesztyűtartó`)}</span><span class="d ${o.irat.some((i) => i.allapot === "lejart") ? "lej" : ""}">${o.irat.some((i) => i.allapot === "lejart") ? T`Lejárt irat` : o.irat.length ? T`Iratok: ${o.irat.length}` : T`Iratok, lejáratok`}</span></span></button><button class="g t" data-a="lap" data-v="adat">${ik("csere")}<span><span style="font-weight:500;display:block">${T`Import, export`}</span><span class="d">${T`Fuelio és más appok`}</span></span></button><button class="g t" data-a="lap" data-v="kis">${ik("info")}<span><span style="font-weight:500;display:block">${(o.auto.jarmu === "motor" ? T`A motor adatai` : T`Az autó adatai`)}</span><span class="d">${o.auto.jarmu === "motor" ? T`Olaj, lánc, guminyomás` : T`Olaj, izzó, guminyomás`}</span></span></button><button class="g t" data-a="lap" data-v="ev">${ik("csillag")}<span><span style="font-weight:500;display:block">${T`Éves összegzés`}</span><span class="d">${T`Mennyibe került eddig?`}</span></span></button></div>
    <button class="g li" data-a="lap" data-v="beall">${ik("csuszka")}<span style="font-weight:500">${T`Jármű, értesítések`}</span>${ik("nyil", 20)}</button>`;
  }
  _nez(o) {
    const k = o.hajtas === "elektromos" || (o.hajtas === "hibrid" && this._s.en === "tolt") ? "tolt" : "tank", v = o[k], el = k === "tolt";
    KAT.uzemanyag[0] = o.hajtas === "elektromos" ? T`Töltés` : o.hajtas === "hibrid" ? T`Üzemanyag és áram` : T`Üzemanyag`;
    // ismeretlen típus (pl. kézzel módosított napló): az alapképre esik vissza
    const au = TIPUS[o.auto.tipus] ? o.auto : { ...o.auto, tipus: o.auto.jarmu === "motor" ? "motor" : "hatch" };
    return { ...o, auto: au, tankolas: v.sorok, atlag: v.atlag, ft_km: v.ft_km, utolso: v.utolso, megugrott: v.megugrott, el, me: el ? "kWh" : "l" };
  }
  _env(o) { return o.hajtas === "hibrid" ? this._szeg("en", [["tank", T`Benzin`], ["tolt", T`Áram`]], o.el ? "tolt" : "tank") : ""; }
  _ujt(o) { return `<button class="cta" ${this._u({ f: o.el ? "toltes" : "tankolas" })}>${ik(o.el ? "villam" : "tank")}${o.el ? T`Új töltés` : T`Új tankolás`}</button>`; }
  _beall(o) {
    const a = o.auto, mo = a.jarmu === "motor", me = (k, l, p) => `<label class="m"><span>${l}</span><input data-au="${k}" inputmode="decimal" enterkeyhint="done" autocomplete="off" value="${esc(a[k] == null ? "" : String(a[k]).replace(".", TZ))}" placeholder="${p}"></label>`;
    const er = [["havi", T`Havi összefoglaló`, T`A hónap elején az előző hónap költsége és kilométere.`], ...(o.hajtas === "elektromos" ? [] : [["keves", T`Fogy az üzemanyag`, T`Kell hozzá a tank mérete, és az útnapló vagy egy km-szenzor.`]]), ["fogy", T`Megugrott a fogyasztás`, T`Ha három mérés óta legalább 15%-kal több.`]];
    return `${this._fejv(T`Jármű, értesítések`)}<div class="chk">${[["auto", T`Autó`], ["motor", T`Motor`]].map(([k, l]) => `<button data-a="jarmu" data-v="${k}" aria-pressed="${mo === (k === "motor")}">${l}</button>`).join("")}</div>
    <div class="chk">${(mo ? [["uzemanyag", T`Benzin`], ["elektromos", T`Elektromos`]] : [["uzemanyag", T`Benzin, dízel, gáz`], ["elektromos", T`Elektromos`], ["hibrid", T`Plug-in hibrid`]]).map(([k, l]) => `<button data-a="hajtas" data-v="${k}" aria-pressed="${o.hajtas === k}">${l}</button>`).join("")}</div>
    ${o.hajtas === "elektromos" ? "" : me("tartaly", T`Tank mérete, liter`, mo ? "17" : "55")}${o.hajtas === "uzemanyag" ? "" : me("otthoni_ar", T`Otthoni áramár, ${J()}/kWh`, T`ezzel számolok, ha nem írsz összeget`)}
    <h2 style="margin-top:6px">${T`Értesítések`}</h2>${o.van_ertesito ? "" : `<div class="hiba">${T`Nincs beállítva, hova menjenek. Itt add meg: Settings → Devices &amp; services → Autónapló → Configure.`}</div>`}
    <div class="g" style="padding:4px 16px">${er.map(([k, l, d], i) => `<label class="p" style="gap:14px;padding:10px 0;${i ? "border-top:1px solid rgba(255,255,255,.1)" : ""}"><span><span style="display:block">${l}</span><span class="d">${d}</span></span><input type="checkbox" data-er="${k}" ${o.ertesit[k] ? "checked" : ""} style="flex:none"></label>`).join("")}</div>
    <div class="d">${T`A jármű saját km-óráját, a fali töltő mérőjét és egy üzemanyagár-szenzort is hozzáadhatsz a Configure ablakban.`}</div>`;
  }
  _fejv(c, x = "") { return `<div class="sor" style="justify-content:flex-start"><button class="kk" data-a="lap" data-v="auto" aria-label="${T`Vissza`}">${ik("vissza")}</button><h1 style="font-size:24px;flex:1">${c}</h1>${x}</div>`; }
  _kis(o) {
    const k = o.auto.adatlap || {}, L = Object.keys(KIS).filter((x) => k[x]);
    return `${this._fejv((o.auto.jarmu === "motor" ? T`A motor adatai` : T`Az autó adatai`), `<button class="kk" aria-label="${T`Adatok szerkesztése`}" ${this._u({ f: "adatlap" })}>${ik("csuszka")}</button>`)}
    ${L.length ? `<div class="g" style="padding:4px 16px">${L.map((x) => `<div class="adt"><span class="d">${T(KIS[x])}</span><b>${esc(k[x])}</b></div>`).join("")}</div>` : `<div class="g ures">${o.auto.jarmu === "motor" ? T`Milyen olaj kell bele, mekkora a guminyomás, milyen lánc van rajta? Írd be egyszer, és a boltban vagy a kútnál kéznél lesz.` : T`Milyen olaj kell bele, mekkora a guminyomás, melyik izzó jó? Írd be egyszer, és a boltban vagy a kútnál kéznél lesz.`}</div>`}
    <button class="${L.length ? "msd" : "cta"}" ${this._u({ f: "adatlap" })}>${L.length ? T`Módosítás` : T`Kitöltöm`}</button>`;
  }
  _ev(o) {
    const K = Object.keys(KAT), TM = [...o.tank.sorok, ...o.tolt.sorok], evek = [...new Set([o.ma.slice(0, 4), ...Object.keys(o.havi).map((h) => h.slice(0, 4))])].sort().reverse(), ev = evek.includes(this._s.ev) ? this._s.ev : evek[0];
    const er = (e, k) => Object.entries(o.havi).filter(([h]) => h.startsWith(e)).reduce((r, [, v]) => r + (k ? v[k] || 0 : K.reduce((q, x) => q + (v[x] || 0), 0)), 0), ossz = er(ev), km = er(ev, "km"), elo = String(ev - 1), van = evek.includes(elo) && er(elo) > 0;
    const S = (L) => L.filter((t) => t.datum.startsWith(ev)), atl = (L) => { const F = S(L).filter((t) => t.fogyasztas && t.tav), t = F.reduce((r, x) => r + x.tav, 0); return t ? F.reduce((r, x) => r + x.fogyasztas * x.tav, 0) / t : null; }, l = (L) => S(L).reduce((r, t) => r + t.liter, 0);
    const kut = {}; for (const t of S(TM)) if (t.kut) kut[t.kut] = (kut[t.kut] || 0) + 1; const kedv = Object.entries(kut).sort((a, b) => b[1] - a[1])[0], M = Object.entries(o.havi).filter(([h]) => h.startsWith(ev)).map(([h, v]) => [h, K.reduce((r, k) => r + (v[k] || 0), 0)]).sort((a, b) => b[1] - a[1])[0];
    const sp = S(o.tank.sorok).filter((t) => t.piac), nyer = sp.reduce((r, t) => r + (t.piac - t.ar) * t.liter, 0), nagy = Math.max(1, ...K.map((k) => er(ev, k)));
    const e = (v, t, m) => v == null ? "–" : `${sz(v, t)}<span class="d"> ${m}</span>`, cel = (v, n, x = "") => `<div><b>${v}</b><span class="d">${n}</span>${x ? `<span class="d" style="font-size:12px">${x}</span>` : ""}</div>`;
    const a = o.auto, mind = Object.values(o.havi).reduce((r, v) => r + K.reduce((q, x) => q + (v[x] || 0), 0), 0), telj = a.vetelar == null ? null : a.vetelar + mind - (a.mai_ertek || 0), me = (k, c) => `<label class="m"><span>${c}</span><input data-au="${k}" inputmode="decimal" enterkeyhint="done" autocomplete="off" value="${esc(a[k] == null ? "" : String(a[k]).replace(".", TZ))}" placeholder="${T`nem kötelező`}"></label>`;
    return `${this._fejv(T`Éves összegzés`)}${evek.length > 1 ? `<div class="chk">${evek.slice(0, 4).map((x) => `<button data-a="ev" data-v="${x}" aria-pressed="${x === ev}">${x}</button>`).join("")}</div>` : ""}
    ${ossz || km ? `<div class="g" style="display:flex;flex-direction:column;gap:16px"><div><div class="d">${T`${ev} összesen`}</div><div class="nagy" style="font-size:44px;margin-top:6px">${ft(ossz)}</div>${van ? `<div class="d" style="margin-top:8px">${ossz === er(elo) ? T`Ugyanannyi, mint az előző évben` : ossz > er(elo) ? T`Az előző évnél ${ft(ossz - er(elo))} több` : T`Az előző évnél ${ft(er(elo) - ossz)} kevesebb`}</div>` : ""}</div>
      <div class="par">${cel(e(km, 0, "km"), T`Megtett út`)}${cel(km ? ft(ossz / km * 100) : "–", T`100 km ára, mindennel`)}${o.hajtas === "elektromos" ? "" : cel(e(atl(o.tank.sorok), 1, "l/100 km"), T`Átlagfogyasztás`) + cel(e(l(o.tank.sorok), 0, "l"), T`Tankolva`, T`${S(o.tank.sorok).length} alkalom`)}${o.hajtas === "uzemanyag" ? "" : cel(e(atl(o.tolt.sorok), 1, "kWh/100 km"), T`Átlagfogyasztás`) + cel(e(l(o.tolt.sorok), 0, "kWh"), T`Töltve`, T`${S(o.tolt.sorok).length} alkalom`)}${kedv ? cel(esc(kedv[0]), T`Leggyakoribb kút`, `${kedv[1]}×`) : ""}${M?.[1] ? cel(ft(M[1]), T`Legdrágább hónap`, hon(M[0])) : ""}</div></div>
    <div class="g" style="display:flex;flex-direction:column;gap:12px">${K.filter((k) => er(ev, k)).map((k) => `<div><div class="sor" style="font-size:15px"><span>${KAT[k][0]}</span><span>${ft(er(ev, k))}</span></div><div style="height:6px;border-radius:3px;margin-top:6px;background:rgba(255,255,255,.08)"><div style="height:100%;border-radius:3px;width:${(er(ev, k) / nagy * 100).toFixed(1)}%;background:${KAT[k][1]}"></div></div></div>`).join("")}</div>
    ${sp.length && Math.abs(nyer) >= .5 ? `<div class="g"><div style="font-size:20px;font-weight:500">${ft(Math.abs(nyer))}</div><div class="d">${nyer > 0 ? T`Ennyivel fizettél kevesebbet az átlagárnál` : T`Ennyivel fizettél többet az átlagárnál`}. ${T`Összevetett tankolások: ${sp.length}.`}</div></div>` : ""}` : `<div class="g ures">${T`Ebben az évben még nincs bejegyzés.`}</div>`}
    <h2 style="margin-top:6px">${T`Mennyibe került eddig?`}</h2><div class="k2">${me("vetelar", T`Vételár, ${J()}`)}${me("mai_ertek", T`Mai értéke, ${J()}`)}</div>
    ${telj == null ? `<div class="d">${T`Add meg a vételárat, és hozzáadom mindazt, amit a naplóban rá költöttél. Ha a mai értékét is beírod, azt levonom.`}</div>` : `<div class="g"><div class="nagy" style="font-size:34px">${ft(telj)}</div><div class="d" style="margin-top:8px">${T`Vételár: ${ft(a.vetelar)}, a naplóban: ${ft(mind)}`}${a.mai_ertek ? `, ${T`mai értéke levonva: ${ft(a.mai_ertek)}`}` : ""}.</div></div>`}`;
  }
  _irat(o) {
    return `${this._fejv((o.auto.jarmu === "motor" ? T`Iratok` : T`Kesztyűtartó`), `<button class="kk" aria-label="${T`Új irat`}" ${this._u({ f: "irat" })}>${ik("plusz")}</button>`)}
    ${o.irat.length ? o.irat.map((i) => `<button class="g li" ${this._u({ f: "irat", id: i.id })}>${ik("irat")}<span><span style="font-weight:500;display:block">${esc(i.nev)}</span><span class="d">${[IRAT[i.fajta] !== i.nev && IRAT[i.fajta], i.kepek.length && T`Fotók: ${i.kepek.length}`].filter(Boolean).join(", ")}</span></span><span style="text-align:right;white-space:nowrap">${i.nap == null ? "" : `<span class="${i.allapot === "rendben" ? "" : "lej"}">${i.nap < 0 ? T`Lejárt` : i.nap === 0 ? T`Ma lejár` : i.nap > 90 ? T`${sz(i.nap / 30.44)} hónap` : T`${i.nap} nap`}</span><span class="d" style="display:block;font-size:13px">${napr(i.datum)}</span>`}</span></button>`).join("") : `<div class="g ures">${T`Biztosítás, forgalmi, garancia: fotózd le, add meg a lejáratot, és időben szólok.`}</div>`}
    <button class="cta" ${this._u({ f: "irat" })}>${T`Új irat`}</button><div class="d">${T`A fotók a saját gépeden maradnak. Aki be tud lépni a Home Assistantodba, az látja őket.`}</div>`;
  }
  _adat(o) {
    const i = this._s.imp, r = i?.r, u = o.import;
    const be = !i ? `<div class="g" style="display:flex;flex-direction:column;gap:12px"><h2>${T`Régi napló átvétele`}</h2><div class="d">${T`Fuelio, Olajfolt, Drivvo, Spritmonitor vagy saját táblázat CSV-ben. A Fuelio ZIP-mentése is jó. Előbb megmutatom, mit találtam.`}</div><label class="cta" style="position:relative;cursor:pointer">${T`Fájl kiválasztása`}<input type="file" data-mit="import" accept=".csv,.txt,.zip,text/csv,application/zip" aria-label="${T`Fájl kiválasztása`}" style="position:absolute;inset:0;opacity:0;width:100%;height:100%;font-size:0;cursor:pointer"></label></div>` : !r ? `<div class="g ures">${T`Olvasom…`}</div>`
      : `<div class="g" style="display:flex;flex-direction:column;gap:14px"><div class="sor"><h2>${r.tankolas + r.koltseg ? T`Ezt találtam` : T`Nincs benne új adat`}</h2><span class="d">${esc(r.forras)}</span></div>${r.autok.length > 1 ? `<div><div class="d" style="margin-bottom:8px">${T`Több jármű van a fájlban. Melyiket vegyem át ide: ${esc(o.auto.nev)}?`}</div><div class="chk">${r.autok.map((a) => `<button data-a="importauto" data-v="${esc(a.id)}" aria-pressed="${a.id === r.jarmu}">${esc(a.nev)}</button>`).join("")}</div></div>` : ""}${r.tankolas + r.koltseg ? `<div class="par"><div><b>${sz(r.tankolas)}</b><span class="d">${r.kwh ? T`Töltés` : T`Tankolás`}</span></div><div><b>${sz(r.koltseg)}</b><span class="d">${T`Egyéb költség`}</span></div><div><b>${ft(r.ft)}</b><span class="d">${T`Összesen`}</span></div><div><b>${sz(r.atlag, 1)} ${r.kwh ? "kWh" : "l"}</b><span class="d">${T`Átlag 100 km-en`}</span></div></div><div class="d">${nap(r.tol)} – ${nap(r.ig)}</div>${r.minta.map((t) => `<div class="sor" style="font-size:14px;gap:6px;white-space:nowrap"><span>${napr(t.datum)}</span><span>${sz(t.liter, 2)} ${r.kwh ? "kWh" : "l"}</span><span>${ft(t.osszeg)}</span><span class="d">${t.km == null ? "" : sz(t.km) + " km"}</span></div>`).join("")}` : ""}${r.adatlap && r.tankolas + r.koltseg ? `<div class="d">${o.auto.jarmu === "motor" ? T`A motor adatai közé is átveszek: ${r.adatlap}.` : T`Az autó adatai közé is átveszek: ${r.adatlap}.`}</div>` : ""}${r.volt ? `<div class="d">${T`Már megvan a naplóban, ezért kihagyom: ${r.volt}.`}</div>` : ""}${r.figyelmeztetes.map((x) => `<div class="hiba">${esc(x)}</div>`).join("")}${r.tankolas + r.koltseg ? `<button class="cta" data-a="importbe">${T`Átveszem`}</button>` : ""}<button class="msd" data-a="importki">${r.tankolas + r.koltseg ? T`Mégse` : T`Másik fájl`}</button></div>`;
    return `${this._fejv(T`Import, export`)}${be}${u && !i ? `<div class="g" style="display:flex;flex-direction:column;gap:12px"><div><div style="font-weight:500">${T`Utolsó import`}</div><div class="d">${esc(u.forras)}, ${T`Bejegyzések: ${u.db}`}, ${nap(u.mikor)}</div></div><button class="msd" data-a="torol" data-v="import|">${T`Import visszavonása`}</button></div>` : ""}
    <div class="g" style="display:flex;flex-direction:column;gap:12px"><h2>${T`Mentés fájlba`}</h2><div class="d">${o.hajtas === "elektromos" ? T`Töltések és költségek CSV-fájlban. Táblázatkezelő is megnyitja.` : T`Tankolások és költségek Fuelio formátumban. Táblázatkezelő is megnyitja.`}</div><button class="msd" data-a="csv">${T`CSV letöltése`}</button>${o.hajtas === "hibrid" ? `<button class="msd" data-a="csvt">${T`Töltések CSV-ben`}</button>` : ""}<button class="msd" data-a="pdf">${T`Szerviztörténet PDF-ben`}</button></div>`;
  }
  _lista(o) {
    const L = o.lista, e = this._s.evszak || L.most, l = L[e], k = l.tetelek.filter((t) => t.kesz).length;
    return `<div class="chk">${(o.auto.jarmu === "motor" ? [["tel", T`Téli tárolás`], ["nyar", T`Szezonkezdés`]] : [["tel", T`Tél előtt`], ["nyar", T`Nyár előtt`]]).map(([x, n]) => `<button data-a="evszak" data-v="${x}" aria-pressed="${e === x}">${n}</button>`).join("")}</div>
    <div class="g sor"><div><div style="font-size:20px;font-weight:500">${k === l.tetelek.length ? T`Minden kész` : T`Kész: ${k}, hátravan: ${l.tetelek.length - k}`}</div><div class="d">${e === "tel" ? `${l.ev}/${String(Number(l.ev) + 1).slice(2)}` : l.ev}</div></div>${this._gyuru(k / l.tetelek.length, "#dfe7f2")}</div>
    <div class="g" style="padding:4px 16px">${l.tetelek.map((t, i) => `<div class="sor" style="${i ? "border-top:1px solid rgba(255,255,255,.1)" : ""}"><button role="checkbox" aria-checked="${t.kesz}" ${t.auto ? "disabled" : ""} data-a="pipa" data-v="${e}|${t.id}|${t.kesz ? 0 : 1}" style="display:flex;align-items:center;gap:12px;min-height:52px;flex:1"><span class="pip ${t.kesz ? "van" : ""}">${t.kesz ? ik("pipa", 18) : ""}</span><span><span style="display:block">${esc(t.sajat ? t.nev : T(t.nev))}</span>${t.auto ? `<span class="d" style="font-size:13px">${T`A Gumik alapján rendben`}</span>` : ""}</span></button>${t.sajat ? `<button class="kk" style="background:none;border:0" data-a="torol" data-v="lista|${t.id}" aria-label="${T`Törlés`}: ${esc(t.nev)}">${ik("kuka", 20)}</button>` : ""}</div>`).join("")}</div>
    <button class="msd" ${this._u({ f: "lista", e })}>${T`Saját tétel`}</button><div class="d">${T`Minden évben üresen indul. Október 10. és március 20. körül szólok, ha van még teendő.`}</div>`;
  }
  _tank(o) {
    return `<div class="sor"><h1>${o.el ? T`Töltések` : T`Tankolások`}</h1><button class="kk" aria-label="${o.el ? T`Új töltés` : T`Új tankolás`}" ${this._u({ f: o.el ? "toltes" : "tankolas" })}>${ik("plusz")}</button></div>${this._env(o)}
    ${o.atlag ? `<div class="g sor"><div><div class="nagy" style="font-size:40px">${sz(o.atlag, 1)}<span style="font-size:16px;letter-spacing:0;color:var(--d)"> ${o.me}/100 km</span></div><div class="d" style="margin-top:4px">${o.el ? T`Átlag, azonos töltöttségtől számolva` : T`Átlag, tele tanktól tele tankig`}</div></div><div style="text-align:right"><div style="font-size:20px;font-weight:500">${kma(o.ft_km)}</div><div class="d">${J()}/km</div></div></div>` : ""}
    ${o.tankolas.length ? o.tankolas.slice(0, this._s.mind ? 9999 : 10).map((t) => `<button class="g li" ${this._u({ f: o.el ? "toltes" : "tankolas", id: t.id })}><span><span style="font-weight:500;display:block">${sz(t.liter, 2)} ${o.me}${o.el || t.osszeg ? `, ${ft(t.osszeg)}` : ""}</span><span class="d" style="display:block">${nap(t.datum)}${t.kut ? " " + esc(t.kut) : ""}</span><span class="d ${t.km_hiba ? "lej" : ""}" style="display:block">${t.km == null ? T`km nélkül` : sz(t.km) + " km"}${t.km_hiba ? T`, ez kevesebb az előzőnél` : ""}</span>${t.piac && Math.abs(t.piac - t.ar) >= t.piac * .002 ? `<span class="d" style="display:block">${t.ar < t.piac ? T`${eg(t.piac - t.ar)} ${J()}/l-rel az átlagár alatt` : T`${eg(t.ar - t.piac)} ${J()}/l-rel az átlagár fölött`}</span>` : ""}</span><span style="text-align:right;white-space:nowrap">${t.fogyasztas ? `${sz(t.fogyasztas, 1)}<span class="d"> ${o.me}/100</span>` : `<span class="d">${t.kiindulo ? T`Kiindulópont` : t.tele ? "" : o.el ? T`Résztöltés` : T`Résztankolás`}</span>`}</span></button>`).join("") : `<div class="g ures">${o.el ? T`Az első töltés lesz a kiindulópont. Fogyasztást a másodiktól látsz.` : T`Az első tankolás lesz a kiindulópont. Fogyasztást a második tele tanktól látsz.`}</div>`}
    ${o.tankolas.length > 10 && !this._s.mind ? `<button class="msd" data-a="mind">${T`Mind a ${o.tankolas.length} mutatása`}</button>` : ""}
    ${this._ujt(o)}`;
  }
  _szerviz(o) {
    const m = o.koltseg.filter((k) => k.kat === "szerviz");
    if (this._s.szl === "lista") return `<h1>${T`Szezonális lista`}</h1>${this._szeg("szl", [["ut", T`Szerviznapló`], ["gumi", T`Gumik`], ["lista", T`Lista`]], "lista")}${this._lista(o)}`;
    const gu = this._s.szl === "gumi", fej = `<div class="sor"><h1>${gu ? T`Gumik` : T`Szerviznapló`}</h1><span style="display:flex;gap:8px">${gu ? "" : `<button class="kk" aria-label="${T`Szerviztörténet letöltése PDF-ben`}" data-a="pdf">${ik("pdf")}</button>`}<button class="kk" aria-label="${gu ? T`Új szett` : T`Új emlékeztető`}" ${this._u({ f: gu ? "gumi" : "emlekezteto" })}>${ik("plusz")}</button></span></div>${this._szeg("szl", [["ut", T`Szerviznapló`], ["gumi", T`Gumik`], ["lista", T`Lista`]], gu ? "gumi" : "ut")}`;
    if (gu) return fej + this._gumik(o);
    return `${fej}
    <div class="von">${[...o.emlekezteto].reverse().map((e) => `<div class="vp"><button class="g li" ${this._u({ f: "elvegez", id: e.id })}><span><span style="font-weight:500;display:block">${esc(e.nev)}</span><span class="d">${this._mikor(e)}</span></span><span class="${e.allapot === "rendben" ? "" : "lej"}" style="white-space:nowrap">${this._hatra(e)}</span></button></div>`).join("")}
    <div class="vp most" style="padding:14px 0"><div class="nagy" style="font-size:42px">${sz(o.becsult_km)}<span style="font-size:18px;letter-spacing:0;color:var(--d)"> km</span></div><div class="lej" style="margin-top:4px;font-size:15px">${T`Itt tartasz most`}</div></div>
    ${m.map((k) => `<div class="vp r"><button class="li" style="border:1px solid rgba(255,255,255,.09);border-radius:20px" ${this._u({ f: "koltseg", id: k.id })}><span><span style="font-weight:500;display:block">${esc(k.nev)}</span><span class="d">${nap(k.datum)}${k.osszeg ? " " + ft(k.osszeg) : ""}</span>${k.tetelek && k.nev !== k.tetelek.map((t) => t.nev).join(", ") ? `<span class="d" style="display:block">${esc(k.tetelek.map((t) => t.nev).join(", "))}</span>` : ""}</span><span class="d" style="white-space:nowrap">${k.km != null ? sz(k.km) + " km" : ""}</span></button></div>`).join("")}</div>
    <button class="cta" ${this._u({ f: "koltseg", kat: "szerviz" })}>${T`Új munka rögzítése`}</button><button class="msd" ${this._u({ f: "emlekezteto" })}>${T`Új emlékeztető`}</button>`;
  }
  _utak(o) {
    const s = this._s, f = o.folyamatban;
    if (s.ut) {
      const u = o.utak.find((x) => x.id === s.ut); if (!u) { s.ut = null; return this._utak(o); }
      const seb = u.perc ? u.tav / (u.perc / 60) : null;
      return `<div class="sor" style="justify-content:flex-start"><button class="kk" data-a="utki" aria-label="${T`Vissza`}">${ik("vissza")}</button><h1 style="font-size:22px">${this._utnev(u)}</h1></div>
      ${s.pontok?.length > 1 ? '<div class="ter"></div>' : `<div class="g ures">${u.forras === "kezi" ? T`Kézzel felvett út, ehhez nincs térkép.` : s.pontok ? T`Ehhez az úthoz már nincs meg a térképes útvonal.` : T`Betöltés…`}</div>`}
      <div class="nagy" style="font-size:46px">${sz(u.tav, 1)}<span style="font-size:18px;letter-spacing:0;color:var(--d)"> km</span></div>
      <div class="k2">${[[T`Idő`, ido(u.perc)], [KAT.uzemanyag[0], u.ar == null ? "–" : ft(u.ar)], [T`Átlagsebesség`, `${sz(seb)} km/h`], [T`Indulás`, nap(u.kezd) + " " + u.kezd.slice(11, 16)]].map(([l, v]) => `<div class="g" style="padding:11px 14px"><div class="d" style="font-size:13px">${l}</div><div style="font-weight:500">${v}</div></div>`).join("")}</div>
      ${u.becsult ? `<div class="d">${u.forras === "waze" ? T`A távot a Waze útvonala alapján számoltam, a térképen a vonal csak a rögzített pontokat köti össze.` : T`Kevés helyadat érkezett, ezért a táv csak becslés.`}</div>` : ""}
      <div class="chk">${[["ceges", T`Céges`], ["magan", T`Magán`], ["", T`Nincs jelölve`]].map(([k, l]) => `<button data-a="cimke" data-v="${u.id}|${k}" aria-pressed="${(u.cel || "") === k}">${l}</button>`).join("")}</div>
      <button class="g li" ${this._u({ f: "ut", id: u.id })}><span><span class="d" style="display:block">${T`Út célja, megjegyzés`}</span><span>${esc(u.megj) || T`Koppints ide a kitöltéshez`}</span></span>${ik("nyil", 20)}</button>
      <button class="msd" data-a="torol" data-v="utak|${u.id}">${T`Út törlése`}</button>`;
    }
    const most = o.ma.slice(0, 7), hk = [...new Set([...Array.from({ length: 12 }, (_, i) => { const d = new Date(Date.UTC(Number(most.slice(0, 4)), Number(most.slice(5)) - 1 - i, 1)); return d.toISOString().slice(0, 7); }), ...Object.keys(o.ut_havi)])].sort().reverse(), ho = hk.includes(s.utho) ? s.utho : most, H = o.ut_havi[ho], cel = s.utcel || "", CK = [["", T`Mind`], ["ceges", T`Céges`], ["magan", T`Magán`], ["nincs", T`Jelöletlen`]];
    const ossz = (k) => H ? (cel ? H[cel][k] : H.ceges[k] + H.magan[k] + H.nincs[k]) : 0, e = o.utak.filter((u) => u.kezd.slice(0, 7) === ho && (!cel || (u.cel || "nincs") === cel)), hnev = hon;
    return `<div class="sor"><h1>${T`Utak`}</h1><button class="kk" aria-label="${T`Út felvétele kézzel`}" ${this._u({ f: "ut" })}>${ik("plusz")}</button></div>
    ${!o.koveto ? `<div class="g ures">${T`Az automatikus útnaplóhoz válaszd ki a telefonodat: Settings → Devices &amp; services → Autónapló → Configure.`}</div>` : f ? `<div class="g"><div class="lej">${T`● Rögzítés`}</div><div class="nagy" style="font-size:46px;margin:8px 0 12px">${sz(f.tav, 1)}<span style="font-size:18px;letter-spacing:0;color:var(--d)"> km</span></div><button class="cta" data-a="utgomb" data-v="ut_vege">${T`Út befejezése`}</button></div>` : `<button class="msd" data-a="utgomb" data-v="ut_indul">${T`Út indítása kézzel`}</button>`}
    ${this._navkartya(o)}
    <button class="g li" data-a="lap" data-v="park">${ik("park")}<span style="font-weight:500">${o.parkolas ? T`Parkolóhely és díj` : T`Itt parkolok`}</span>${ik("nyil", 20)}</button>
    <h2 style="margin-top:6px">${T`Útnyilvántartás`}</h2>
    <label class="m"><span>${T`Hónap`}</span><select data-v="utho">${hk.map((h) => `<option value="${h}" ${h === ho ? "selected" : ""}>${hnev(h)}</option>`).join("")}</select></label>
    <div class="chk">${CK.map(([k, l]) => `<button data-a="utcel" data-v="${k}" aria-pressed="${cel === k}" style="padding:0 12px">${l}</button>`).join("")}</div>
    <div class="g"><div class="sor"><div><div style="font-size:24px;font-weight:500">${sz(ossz("km"), 1)} km</div><div class="d">${T`Utak: ${ossz("db")}`}</div></div><div style="text-align:right"><div style="font-size:20px;font-weight:500">${ft(ossz("ar"))}</div><div class="d">${KAT.uzemanyag[0]}</div></div></div>
      ${cel === "ceges" ? `<div class="k2" style="margin-top:14px;align-items:end"><label class="m"><span>${T`Térítés, ${J()}/km`}</span><input data-au="terites" inputmode="decimal" enterkeyhint="done" value="${esc(o.auto.terites ?? "")}" placeholder="${T`a céged szerint`}"></label><div style="padding-bottom:6px;text-align:right"><div style="font-size:20px;font-weight:500">${o.auto.terites ? ft(o.auto.terites * ossz("km")) : "–"}</div><div class="d">${T`Elszámolható`}</div></div></div>` : ""}
      ${ossz("db") ? `<button class="msd" data-a="utcsv" style="margin-top:14px">${T`Letöltés Excelhez`}</button>` : ""}</div>
    ${e.map((u) => `<button class="g li" data-a="ut" data-v="${u.id}"><span><span style="font-weight:500;display:block">${this._utnev(u)}</span><span class="d">${nap(u.kezd)} ${u.kezd.slice(11, 16)}${u.cel ? `<span class="cim ${u.cel === "ceges" ? "c" : ""}">${u.cel === "ceges" ? T`Céges` : T`Magán`}</span>` : ""}</span></span><span style="text-align:right;white-space:nowrap">${sz(u.tav, 1)} km<span class="d" style="display:block">${u.ar == null ? "" : ft(u.ar)}</span></span></button>`).join("")}
    ${e.length < ossz("db") ? `<div class="d">${T`Itt csak az utolsó 200 út látszik, a letöltésben mind benne van.`}</div>` : !e.length ? `<div class="ures">${cel ? T`Nincs ilyen út ebben a hónapban.` : T`Ebben a hónapban még nincs rögzített út.`}</div>` : ""}`;
  }
  _utnev(u) { return u.honnan && u.hova ? (u.honnan === u.hova ? T`${esc(u.honnan)}, körút` : `${esc(u.honnan)} – ${esc(u.hova)}`) : u.hova ? T`Út ide: ${esc(u.hova)}` : u.honnan ? T`Út innen: ${esc(u.honnan)}` : T`Út`; }
  _terkep(p) {
    const d = this._k.querySelector(".ter"); if (!d) return; const W = d.clientWidth || 380, H = 240;
    const vet = (la, lo, z) => { const n = 256 * 2 ** z, r = la * Math.PI / 180; return [(lo + 180) / 360 * n, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n]; };
    let z = 16, q; for (; z > 3; z--) { q = p.map(([a, b]) => vet(a, b, z)); const x = q.map((v) => v[0]), y = q.map((v) => v[1]); if (Math.max(...x) - Math.min(...x) < W - 60 && Math.max(...y) - Math.min(...y) < H - 60) break; }
    q = p.map(([a, b]) => vet(a, b, z)); const x = q.map((v) => v[0]), y = q.map((v) => v[1]);
    const ox = (Math.max(...x) + Math.min(...x)) / 2 - W / 2, oy = (Math.max(...y) + Math.min(...y)) / 2 - H / 2; let h = "";
    for (let i = Math.floor(ox / 256); i <= Math.floor((ox + W) / 256); i++) for (let j = Math.floor(oy / 256); j <= Math.floor((oy + H) / 256); j++) h += `<img alt="" referrerpolicy="origin" src="https://tile.openstreetmap.org/${z}/${i}/${j}.png" style="left:${(i * 256 - ox).toFixed(0)}px;top:${(j * 256 - oy).toFixed(0)}px">`;
    const v = q.map(([a, b]) => [a - ox, b - oy]), A = v[0], B = v[v.length - 1];
    d.innerHTML = `${h}<svg role="img" aria-label="${T`Az út térképen`}" viewBox="0 0 ${W} ${H}"><polyline points="${v.map((c) => c.map((n) => n.toFixed(1)).join()).join(" ")}" fill="none" stroke="#ff5b45" stroke-width="4.500" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${A[0]}" cy="${A[1]}" r="7" fill="#101217" stroke="#fff" stroke-width="3"/><circle cx="${B[0]}" cy="${B[1]}" r="8" fill="#ff5b45" stroke="#fff" stroke-width="3"/></svg><a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">${T`© OpenStreetMap`}</a>`;
  }
  _utar() { const o = this._nez(this._o), t = szam(this._s.tav ?? "350"), a = o.tankolas.find((x) => x.ar)?.ar; return !t ? "–" : o.hajtas === "hibrid" ? (o.km_ar ? ft(t * o.km_ar) : "–") : o.atlag && a ? ft(t * o.atlag / 100 * a) : "–"; }
  _ktg(o) {
    const s = this._s, ks = this._szeg("ksl", [["ktg", T`Költségek`], ["stat", T`Kimutatások`]], s.ksl === "stat" ? "stat" : "ktg"); if (s.ksl === "stat") return `<h1>${T`Kimutatások`}</h1>${ks}${this._statlap(o)}`;
    const most = o.ma.slice(0, 7), i = (h) => { const [e, m] = h.split("-").map(Number); return e * 12 + m - 1; }, v = (n) => `${Math.floor(n / 12)}-${String(n % 12 + 1).padStart(2, "0")}`;
    const elso = Object.keys(o.havi)[0] || most, min = Math.min(i(elso), i(most)), max = Math.max(i(most), i(Object.keys(o.havi).pop() || most)), eg = s.ido === "egyedi";
    if (!s.tol) { s.tol = v(Math.max(min, max - 11)); s.ig = v(max); }
    let a = eg ? Math.min(i(s.tol), i(s.ig)) : s.ido === "mind" ? min : max - Number(s.ido) + 1, b = eg ? Math.max(i(s.tol), i(s.ig)) : max;
    const K = Object.keys(KAT), er = (n, k) => o.havi[v(n)]?.[k] || 0, sum = (x, y, k) => { let r = 0; for (let n = x; n <= y; n++) r += er(n, k); return r; };
    const ossz = Object.fromEntries(K.map((k) => [k, sum(a, b, k)])), mind = K.reduce((r, k) => r + ossz[k], 0), ert = s.kat ? ossz[s.kat] : mind, km = sum(a, b, "km"), h = b - a + 1;
    const hn = (n) => hon(v(n)); let has = `${hn(a)} – ${hn(b)}`;
    if (a - h >= min) { const e = (s.kat ? [s.kat] : K).reduce((r, k) => r + sum(a - h, a - 1, k), 0), d = Math.round((ert - e) * 100) / 100; has = !d ? T`Ugyanannyi, mint az előző ${h} hónapban` : d > 0 ? T`${ft(d)} többlet az előző ${h} hónaphoz képest` : T`${ft(-d)} megtakarítás az előző ${h} hónaphoz képest`; }
    const kor = 2 * Math.PI * 84; let e = 0; const iv = K.map((k) => { const l = mind ? ossz[k] / mind * kor : 0, r = l ? `<circle r="84" fill="none" stroke="${KAT[k][1]}" stroke-width="13" stroke-dasharray="${Math.max(l - (l < kor - 1 ? 4 : 0), 1).toFixed(1)} ${kor.toFixed(1)}" stroke-dashoffset="${(-e).toFixed(1)}" opacity="${!s.kat || s.kat === k ? 1 : .22}" transform="rotate(-90)"/>` : ""; e += l; return r; }).join("");
    const gk = s.kat || "uzemanyag"; let ho = s.ho == null ? b : Number(s.ho); if (ho < a || ho > b) ho = b;
    const H = []; for (let n = a; n <= b; n++) H.push(n); const cs = Math.max(1, ...H.map((n) => er(n, gk))), le = h > 14 ? Math.ceil(h / 12) : 1;
    const vl = (n) => `<label class="m"><span>${n === "tol" ? T`Ettől` : T`Eddig`}</span><select data-v="${n}">${Array.from({ length: max - min + 1 }, (_, q) => `<option value="${v(min + q)}" ${s[n] === v(min + q) ? "selected" : ""}>${hn(min + q)}</option>`).join("")}</select></label>`;
    return `<div class="sor"><h1>${T`Költségek`}</h1><button class="kk" aria-label="${T`Új költség`}" ${this._u({ f: "koltseg", kat: "egyeb" })}>${ik("plusz")}</button></div>${ks}
    <div class="cs">${[["3", T`3 hó`], ["6", T`6 hó`], ["12", T`1 év`], ["mind", T`Mind`], ["egyedi", T`Egyedi`]].map(([k, n]) => `<button data-a="ido" data-v="${k}" aria-pressed="${s.ido === k}">${n}</button>`).join("")}</div>
    ${eg ? `<div class="k2">${vl("tol")}${vl("ig")}</div>` : ""}
    <div style="position:relative;height:168px"><svg aria-hidden="true" width="168" height="168" viewBox="-94 -94 188 188" style="position:absolute;left:calc(50% - 84px)"><circle r="84" fill="none" stroke="#262b35" stroke-width="13"/>${iv}</svg><div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center"><div class="d" style="font-size:13px">${s.kat ? KAT[s.kat][0] : T`Összesen`}</div><div class="nagy" style="font-size:28px;line-height:1.15">${ft(ert).replace(`\u00a0${J()}`, "")}</div><div class="d" style="font-size:13px">${J()}${km ? `, ${kma(ert / km)} ${J()}/km` : ""}</div></div></div>
    <div style="text-align:center;font-size:15px">${has}</div>
    <div class="k2" style="gap:8px">${K.map((k) => `<button data-a="kat" data-v="${k}" aria-pressed="${s.kat === k}" style="display:flex;gap:10px;padding:8px 10px;border-radius:14px;border:1px solid ${s.kat === k ? "#fff" : "rgba(255,255,255,.1)"};background:rgba(255,255,255,${s.kat === k ? .14 : .04})"><span style="width:4px;border-radius:2px;background:${KAT[k][1]}"></span><span><span style="display:block;font-weight:500;white-space:nowrap">${ft(ossz[k])}</span><span class="d" style="font-size:13px">${KAT[k][0]}</span></span></button>`).join("")}</div>
    <div class="g"><div class="sor"><h2>${T`${KAT[gk][0]} havonta`}</h2><span class="lej" style="font-size:14px">${ft(er(ho, gk))}</span></div>
      <div class="osz">${H.map((n, q) => `<button data-a="ho" data-v="${n}" aria-pressed="${n === ho}" aria-label="${hn(n)}: ${ft(er(n, gk))}"><i style="width:${h > 14 ? "70%" : h > 6 ? "15px" : "26px"};height:${er(n, gk) ? Math.max(4, Math.round(er(n, gk) / cs * 96)) : 3}px"></i><span style="height:17px">${q % le ? "" : HB[n % 12]}</span></button>`).join("")}</div>
      <div style="margin-top:10px;padding-top:12px;border-top:1px solid rgba(255,255,255,.12)"><div class="sor" style="font-size:17px;font-weight:500;padding-bottom:6px"><span>${hn(ho)}</span><span>${ft(K.reduce((r, k) => r + er(ho, k), 0))}</span></div>${K.map((k) => `<div class="sor" style="min-height:34px;font-size:15px"><span class="pt" style="background:${KAT[k][1]}"></span><span style="flex:1;color:#d5dae2">${KAT[k][0]}</span><span class="${er(ho, k) ? "" : "d"}">${er(ho, k) ? ft(er(ho, k)) : T`nem volt`}</span></div>`).join("")}</div></div>
    ${o.koltseg.filter((k) => i(k.datum) >= a && i(k.datum) <= b && (!s.kat || s.kat === k.kat)).slice(0, 30).map((k) => `<button class="g li" ${this._u({ f: "koltseg", id: k.id })}><span class="pt" style="flex:none;background:${KAT[k.kat][1]}"></span><span style="flex:1"><span style="display:block;font-weight:500">${esc(k.nev)}</span><span class="d">${nap(k.datum)}</span></span><span style="white-space:nowrap;text-align:right">${ft(k.osszeg)}${k.becsult ? `<span class="d" style="display:block">${T`becsült`}</span>` : ""}</span></button>`).join("")}
    <div class="g" style="display:grid;grid-template-columns:112px 1fr;gap:16px;align-items:end"><label class="m" style="background:#fff"><span style="color:#4a5160">${T`Út, km`}</span><input data-v="tav" inputmode="numeric" value="${esc(s.tav ?? "350")}" style="color:#0c0e12"></label><div><div class="d">${T`Becsült költség`}</div><div class="nagy" data-ki="ut" style="font-size:30px;line-height:1.3">${this._utar()}</div></div></div>`;
  }
  _kar(o) {
    const a = o.auto, mo = a.jarmu === "motor", k = SZIN.find((x) => x[1] === a.szin);
    return `<div class="sor" style="justify-content:flex-start"><button class="kk" data-a="lap" data-v="auto" aria-label="${T`Vissza`}">${ik("vissza")}</button><h1 style="flex:1">${a.kep ? T`Saját kép` : TIPUS[a.tipus][0]}</h1>${a.kep ? "" : `<span class="d">${k ? k[0] : T`Egyedi szín`}</span>`}</div>
    <label class="szp kepv">${this._sajat("360px") || this._kocsi(a.tipus, a.szin, mo ? "min(78%,310px)" : "min(90%,360px)")}<i>${ik("foto", 20)}</i><input type="file" accept="image/*" data-mit="auto" aria-label="${a.kep ? T`Másik kép választása` : T`Saját kép feltöltése`}"></label>
    ${this._fg("auto", a.kep ? T`Másik kép választása` : T`Saját kép feltöltése`)}${a.kep ? `<button class="msd" data-a="kepvissza">${mo ? T`Vissza a rajzolt motorra` : T`Vissza a rajzolt autóra`}</button>` : `<div class="d">${T`Oldalról vagy szemből-oldalról készült fotó mutat a legjobban. Átlátszó hátterű PNG-vel olyan lesz, mint a rajzolt kép.`}</div>`}
    <div ${a.kep ? "hidden" : ""}><div style="display:flex;justify-content:space-between;flex-wrap:wrap">${SZIN.map(([n, c]) => `<button class="szk" data-a="szin" data-v="${c}" aria-label="${n}" aria-pressed="${c === a.szin}"><i style="background:${c}"></i></button>`).join("")}<label class="szk" aria-pressed="${!k}"><i style="background:conic-gradient(#e5383b,#f2b705,#3fae5a,#2a9fd6,#5b4bd6,#d63aa0,#e5383b)"></i><input type="color" data-v="egyediszin" aria-label="${T`Egyedi szín`}" value="${esc(a.szin)}"></label></div>
    <div class="tip" style="margin-top:16px">${Object.entries(TIPUS).filter(([t]) => MOTOROK.includes(t) === mo).map(([t, x], q) => `<button data-a="tipus" data-v="${t}" aria-pressed="${t === a.tipus}"><span style="display:flex;align-items:center;height:72px">${this._kocsi(t, a.szin, mo ? "88px" : q < 4 ? "76px" : "100px")}</span>${x[0]}</button>`).join("")}</div></div>
    <button class="cta" data-a="lap" data-v="auto">${T`Kész`}</button>`;
  }
  _urlap(o, u) {
    const mo = o.auto.jarmu === "motor", m = (n, l, v, x = "") => `<label class="m"><span>${l}</span><input name="${n}" value="${esc(v ?? "")}" autocomplete="off" ${x}></label>`, sza = 'inputmode="decimal"', ho = (v) => v == null ? "" : String(v).replace(".", TZ);
    const da = (n, l, v, k = true) => m(n, l, v, `type="date" ${k ? "required" : ""}`);
    let cim, be, f = u.f, t = null, torl = "";
    if (f === "tankolas" || f === "toltes") {
      const el = f === "toltes", me = el ? "kWh" : "l", S = (el ? o.tolt : o.tank).sorok, r = S.find((x) => x.id === u.id); cim = r ? (el ? T`Töltés módosítása` : T`Tankolás módosítása`) : el ? T`Új töltés` : T`Új tankolás`; if (r) torl = `${f}|${r.id}`;
      const kut = [...new Set(S.map((x) => x.kut).filter(Boolean))], oa = o.auto.otthoni_ar, olv = !el && o.penznem === "HUF";
      be = `<div class="k2">${this._fg(el ? "toltes" : olv ? "blokk" : "szamla", el ? T`Számla, PDF is` : olv ? T`Blokk fotózása` : T`Számla fotózása`)}${this._fg("km", T`Km-óra fotózása`)}</div>${this._kepsor(r?.kep)}<div class="tobb"></div><div class="valto"></div><div class="k2">${m("liter", el ? "kWh" : T`Liter`, ho(r?.liter), sza + " required")}${m("osszeg", T`Fizetve, ${J()}`, ho(r?.osszeg), el ? `${sza} placeholder="${oa ? T`otthoni ár` : "0"}"` : `${sza} placeholder="${T`nem kötelező`}"`)}</div><div class="ar d" aria-live="polite">${r ? `${eg(r.ar)} ${J()}/${me}` : ""}</div>${el && oa && !r ? `<div class="d">${T`Otthoni töltésnél hagyd üresen az összeget: ${eg(oa)} ${J()}/kWh árral számolok.`}</div>` : ""}${m("km", `${T`Kilométeróra`}${!r && o.km != null ? T`, legutóbb ${sz(o.km)}` : ""}`, r?.km, 'inputmode="numeric"')}<div class="k2">${da("datum", T`Dátum`, r?.datum || mai())}${m("kut", el ? T`Hol?` : T`Kút`, r?.kut, 'list="kutak"')}</div><datalist id="kutak">${[...new Set([...kut, ...(el ? [T`Otthon`] : this._kutak())])].map((k) => `<option value="${esc(k)}">`).join("")}</datalist><label class="p">${el ? T`A szokásos szintig töltöttem` : T`Teletankoltam`}<input type="checkbox" name="tele" ${!r || r.tele ? "checked" : ""}></label><label class="p">${el ? T`Előtte kimaradt egy töltés` : T`Előtte kimaradt egy tankolás`}<input type="checkbox" name="kimaradt" ${r?.kimaradt ? "checked" : ""}></label>`;
    } else if (f === "koltseg") {
      const r = o.koltseg.find((x) => x.id === u.id); cim = r ? T`Költség módosítása` : u.kat === "szerviz" ? T`Új munka` : T`Új költség`; if (r) torl = `koltseg|${r.id}`; const k = r?.kat || u.kat;
      be = `${this._fg("szamla", T`Számla fotózása`)}${this._kepsor(r?.kep)}${m("nev", T`Mi volt?`, r?.nev, `placeholder="${k === "szerviz" ? (o.hajtas === "elektromos" ? (mo ? T`pl. Fékbetét csere` : T`pl. Pollenszűrő csere`) : T`pl. Olajcsere és szűrők`) : T`pl. Éves matrica`}"`)}<label class="m"><span>${T`Kategória`}</span><select name="kat">${["szerviz", "biztositas", "parkolas", "egyeb"].map((x) => `<option value="${x}" ${x === k ? "selected" : ""}>${KAT[x][0]}</option>`).join("")}</select></label><div class="k2">${m("osszeg", T`Összeg, ${J()}`, ho(r?.osszeg), sza + " required")}${da("datum", T`Dátum`, r?.datum || mai())}</div>${m("km", T`Kilométeróra, ha tudod`, r?.km, 'inputmode="numeric"')}${k === "szerviz" ? `<div class="tetelek">${(r?.tetelek || []).map((t) => this._tet(t.nev, ho(t.osszeg || ""))).join("")}</div><button class="msd" type="button" data-a="tetel">${T`Tétel hozzáadása`}</button>${r || !o.emlekezteto.length ? "" : `<div><div class="d">${T`Ezek is elkészültek? A következőt magától beállítom.`}</div>${o.emlekezteto.map((e) => `<label class="p">${esc(e.nev)}<input type="checkbox" data-em="${e.id}"></label>`).join("")}</div>`}${r || !o.gumi.szettek.some((x) => !x.fent) ? "" : `<label class="m"><span>${T`Gumicsere is volt? Melyik szett került fel?`}</span><select name="szett"><option value="">${T`Nem volt`}</option>${o.gumi.szettek.filter((x) => !x.fent).map((x) => `<option value="${x.id}">${esc(x.nev)}</option>`).join("")}</select></label>`}` : ""}`;
    } else if (f === "emlekezteto") {
      const r = o.emlekezteto.find((x) => x.id === u.id); cim = r ? T`Emlékeztető módosítása` : T`Új emlékeztető`; if (r) torl = `emlekezteto|${r.id}`;
      be = `${m("nev", T`Mi az?`, r?.nev, `required placeholder="${T`pl. Műszaki vizsga`}" list="teendok"`)}<datalist id="teendok">${(mo ? [...(o.hajtas === "elektromos" ? [] : [T`Olajcsere és szűrők`, T`Gyertyacsere`, T`Szelephézag ellenőrzése`]), T`Lánc kenése`, T`Láncfeszesség ellenőrzése`, T`Lánc és lánckerekek cseréje`, T`Villaolaj csere`, T`Fékfolyadék csere`, T`Fékbetét ellenőrzése`, T`Gumicsere`, T`Műszaki vizsga`, T`Kötelező biztosítás`, T`Éves matrica`] : [T`Műszaki vizsga`, T`Éves matrica`, T`Kötelező biztosítás`, T`Fékbetét ellenőrzése`, T`Gumicsere`, T`Fékfolyadék csere`, ...(o.hajtas === "elektromos" ? [T`Pollenszűrő csere`, T`Hűtőfolyadék ellenőrzése`] : [T`Olajcsere és szűrők`, T`Vezérlés csere`])]).map((k) => `<option value="${k}">`).join("")}</datalist><div class="d">${T`Elég a dátum vagy a km. Ha mindkettőt megadod, amelyik előbb jön.`}</div><div class="k2">${da("datum", T`Esedékes`, r?.datum, false)}${m("km", T`Vagy km-nél`, r?.km, 'inputmode="numeric"')}</div><div class="k2">${m("ismet_ho", T`Ismétlés, hónap`, r?.ismet_ho, `inputmode="numeric" placeholder="${T`nem ismétlődik`}"`)}${m("ismet_km", T`Ismétlés, km`, r?.ismet_km, `inputmode="numeric" placeholder="${T`nem ismétlődik`}"`)}</div><label class="m"><span>${T`Költség kategóriája`}</span><select name="kat">${["szerviz", "biztositas", "egyeb"].map((x) => `<option value="${x}" ${x === (r?.kat || "szerviz") ? "selected" : ""}>${KAT[x][0]}</option>`).join("")}</select></label>`;
    } else if (f === "elvegez") {
      const r = o.emlekezteto.find((x) => x.id === u.id); if (!r) { this._s.urlap = null; return ""; } cim = esc(r.nev);
      be = `<div class="d">${this._mikor(r)}. ${r.ismet_ho || r.ismet_km ? T`Ha kész, magától beállítom a következőt.` : T`Ha kész, lekerül a listáról.`}</div><div class="k2">${da("datum", T`Mikor készült el?`, mai())}${m("osszeg", T`Mennyibe került, ${J()}`, "", sza)}</div>${m("km", T`Kilométeróra`, o.becsult_km, 'inputmode="numeric"')}`;
      t = `<button class="msd" type="button" ${this._u({ f: "emlekezteto", id: r.id })}>${T`Emlékeztető módosítása`}</button>`;
    } else if (f === "gumi") {
      const r = o.gumi.szettek.find((x) => x.id === u.id); cim = r ? T`Szett módosítása` : T`Új szett`; if (r) torl = `gumi|${r.id}`;
      be = `${m("nev", T`Név`, r?.nev, `required placeholder="${mo ? "Michelin Road 6" : T`pl. Michelin Alpin`}"`)}<div class="k2"><label class="m"><span>${T`Évszak`}</span><select name="evszak">${[["nyari", T`Nyári`], ["teli", T`Téli`], ["negy", T`Négyévszakos`]].map(([k, l]) => `<option value="${k}" ${k === (r?.evszak || (mo ? "nyari" : "teli")) ? "selected" : ""}>${l}</option>`).join("")}</select></label>${m("meret", T`Méret`, r?.meret, `placeholder="${mo ? "120/70, 180/55" : "195/65 R15"}"`)}</div><div class="k2">${m("gyartva", T`Gyártási év`, r?.gyartva, 'inputmode="numeric" placeholder="2024"')}${m("hol", T`Hol tárolod?`, r?.hol, `placeholder="${T`pl. garázs`}"`)}</div><div class="d">${T`Profilmélység milliméterben, ha megmérted`}</div><div class="k2">${KER(mo).map(([k, l]) => m(k, l, ho(r?.profil[k]), sza)).join("")}</div>${r ? "" : `<label class="p">${mo ? T`Most ez van a motoron` : T`Most ez van az autón`}<input type="checkbox" name="fent" ${o.gumi.szettek.some((x) => x.fent) ? "" : "checked"}></label>`}<div class="fentr" ${(r ? r.fent : !o.gumi.szettek.some((x) => x.fent)) ? "" : "hidden"}><div class="k2">${da("fent_datum", T`Mikor került fel?`, r?.fent ? o.gumi.fent_datum : mai())}${m("fent_km", T`Km-állás akkor`, r?.fent && !o.gumi.fent_becsult ? o.gumi.fent_km : "", `inputmode="numeric" placeholder="${T`kiszámolom`}"`)}</div><div class="d">${T`Ha a km-t üresen hagyod, a dátum alapján a tankolásaidból számolom ki.`}</div></div>${m("km_eddig", T`Korábban futott km, e felszerelés előtt`, r?.km_eddig || "", `inputmode="numeric" placeholder="${T`új guminál 0`}"`)}`;
    } else if (f === "gumicsere") {
      const r = o.gumi.szettek.find((x) => x.id === u.id), le = o.gumi.szettek.find((x) => x.fent); cim = T`Gumicsere`;
      be = `<div class="d">${T`Felkerül: ${esc(r?.nev)}.`}${le ? ` ${T`Lekerül: ${esc(le.nev)}, a futott km hozzá íródik.`}` : ""}</div><div class="k2">${da("datum", T`Mikor?`, mai())}${m("km", T`Kilométeróra`, o.becsult_km, `inputmode="numeric" placeholder="${T`kiszámolom`}"`)}</div><div class="k2">${m("osszeg", T`Ára, ${J()}`, "", sza)}${le ? m("hol", T`Hova került a régi?`, le.hol) : ""}</div>`;
    } else if (f === "parkolo_fizet") {
      cim = T`Parkolási díj`; be = `${this._fg("parkolas", T`Parkolójegy fotózása`)}<input type="hidden" name="kep">${m("osszeg", T`Fizetve, ${J()}`, "", sza + " required")}<div class="k2">${da("datum", T`Dátum`, mai())}${m("perc", T`Hány percre?`, "", `inputmode="numeric" placeholder="${T`nem kötelező`}"`)}</div><div class="d">${T`Ha megadod a percet, lejárat előtt 10 perccel szólok.`}</div>`;
    } else if (f === "pzona") {
      const r = o.pzonak.find((x) => x.id === u.id); cim = r ? T`Fizetős hely módosítása` : T`Fizetős hely`; if (r) torl = `pzona|${r.id}`;
      be = `<div class="d">${r ? "" : T`Ha legközelebb itt állsz meg, szólok, hogy fizetős. `}${T`Elinduláskor a becsült díj magától bekerül a költségek közé.`}</div>${m("nev", T`Név`, r?.nev, `required placeholder="${T`pl. Belváros`}"`)}<div class="k2">${m("dij", T`Ár, ${J()}/óra`, r?.dij, sza + " required")}${m("sugar", T`Körzet, méter`, r?.sugar ?? 200, 'inputmode="numeric"')}</div><div class="k2">${m("tol", T`Fizetős ettől, óra`, r?.tol ?? 8, 'inputmode="numeric" required')}${m("ig", T`Eddig, óra`, r?.ig ?? 18, 'inputmode="numeric" required')}</div><label class="p">${T`Hétvégén is fizetős`}<input type="checkbox" name="hetvege" ${r?.hetvege ? "checked" : ""}></label>`;
    } else if (f === "irat") {
      const r = o.irat.find((x) => x.id === u.id); cim = r ? esc(r.nev) : T`Új irat`; if (r) torl = `irat|${r.id}`;
      be = `<div class="kepek" style="display:flex;flex-direction:column;gap:10px"></div><input type="hidden" name="kepek" value="${esc((r?.kepek || []).join(","))}"><label class="gomb">${ik("foto", 22)}<span aria-live="polite">${T`Fotó hozzáadása`}</span><input type="file" accept="image/*" multiple data-mit="irat" aria-label="${T`Fotó hozzáadása`}"></label>${m("nev", T`Név`, r?.nev, `required placeholder="${T`pl. Kötelező biztosítás`}"`)}<label class="m"><span>${T`Fajta`}</span><select name="fajta">${Object.entries(IRAT).filter(([k]) => k !== "torzskonyv" || NY !== "sr" || r?.fajta === k).map(([k, l]) => `<option value="${k}" ${k === (r?.fajta || "biztositas") ? "selected" : ""}>${l}</option>`).join("")}</select></label>${da("datum", T`Lejárat, ha van`, r?.datum, false)}${m("szam", T`Szám, például kötvényszám`, r?.szam)}${m("megj", T`Megjegyzés`, r?.megj)}`;
    } else if (f === "adatlap") {
      const k = o.auto.adatlap || {}, me = (x, p, a = "") => m(x, T(KIS[x]), k[x], `placeholder="${p}" ${a}`); cim = (o.auto.jarmu === "motor" ? T`A motor adatai` : T`Az autó adatai`);
      be = `<div class="d">${T`Amit nem tudsz, hagyd üresen.`}</div>${o.hajtas === "elektromos" ? "" : `<div class="k2">${me("olaj", mo ? "10W-40" : "5W-30 C3")}${me("olajl", mo ? "3,2 l" : "4,3 l")}</div>`}<div class="k2">${me("nyomas_elol", mo ? "2,5 bar" : "2,2 bar")}${me("nyomas_hatul", mo ? "2,9 bar" : "2,4 bar")}</div>${mo ? `<div class="k2">${me("lanc", "525, 16/45")}${o.hajtas === "elektromos" ? me("fekfoly", "DOT 4") : me("gyertya", "CR9EK")}</div><div class="k2">${me("villaolaj", "10W, 480 ml")}${o.hajtas === "elektromos" ? me("huto", "G12") : me("fekfoly", "DOT 4")}</div><div class="k2">${me("tompitott", "H4")}${me("akku", "12 V, 8,6 Ah")}</div>${o.hajtas === "elektromos" ? me("nyomatek", "65 / 100 Nm") : `<div class="k2">${me("nyomatek", "65 / 100 Nm")}${me("huto", "G12")}</div>`}` : `<div class="k2">${me("tompitott", "H7")}${me("tavolsagi", "H1")}</div><div class="k2">${me("akku", "60 Ah, 540 A")}${me("lapat", "530/480 mm")}</div><div class="k2">${me("nyomatek", "120 Nm")}${me("huto", "G12")}</div>`}${me("alvaz", "", 'autocapitalize="characters"')}${me("megj", "")}`;
    } else if (f === "lista") {
      cim = T`Saját tétel`; be = `<input type="hidden" name="evszak" value="${esc(u.e)}">${m("nev", T`Mit kell megnézni?`, "", `required placeholder="${T`pl. Hólánc`}"`)}<div class="d">${u.e === "tel" ? T`Minden tél előtt felkerül a listára.` : T`Minden nyár előtt felkerül a listára.`}</div>`;
    } else if (f === "ut") {
      const r = o.utak.find((x) => x.id === u.id); cim = r ? T`Út adatai` : T`Út felvétele kézzel`;
      be = `${r ? "" : `<div class="k2">${da("datum", T`Dátum`, mai())}${m("ido", T`Indulás`, "08:00", 'type="time" required')}</div><div class="k2">${m("tav", T`Táv, km`, "", sza + " required")}${m("perc", T`Hány perc?`, "", `inputmode="numeric" placeholder="${T`nem kötelező`}"`)}</div>`}<div class="k2">${m("honnan", T`Honnan`, r?.honnan)}${m("hova", T`Hova`, r?.hova)}</div><label class="m"><span>${T`Jelölés`}</span><select name="cel">${[["", T`Nincs jelölve`], ["ceges", T`Céges`], ["magan", T`Magán`]].map(([k, l]) => `<option value="${k}" ${k === (r?.cel || "") ? "selected" : ""}>${l}</option>`).join("")}</select></label>${m("megj", T`Út célja, megjegyzés`, r?.megj, `placeholder="${T`pl. ügyfél, helyszíni szerelés`}"`)}`;
    } else { cim = T`Új óraállás`; be = `${m("km", T`Kilométeróra`, "", `inputmode="numeric" required placeholder="${o.becsult_km ?? ""}"`)}${da("datum", T`Dátum`, mai())}`; }
    return `<div class="sor" style="justify-content:flex-start"><button class="kk" data-a="megse" aria-label="${T`Vissza`}">${ik("vissza")}</button><div><h1 style="font-size:24px">${cim}</h1>${this._autok?.length > 1 ? `<div class="d">${esc(o.auto.nev)}</div>` : ""}</div></div><form class="ur" data-f="${f}">${be}<div class="hiba" role="alert"></div><button class="cta" type="submit">${f === "elvegez" ? T`Kész van` : T`Mentés`}</button>${t || ""}${torl ? `<button class="msd" type="button" data-a="torol" data-v="${torl}">${T`Törlés`}</button>` : ""}</form>`;
  }
}
function szam(x) { const t = String(x ?? "").replace(/[\s\u00a0]/g, "").replace(",", "."); return t !== "" && /^\d+(\.\d+)?$/.test(t) ? Number(t) : null; }

if (!customElements.get("autonaplo-card")) {
  customElements.define("autonaplo-card", AutonaploCard);
  (window.customCards = window.customCards || []).push({ type: "autonaplo-card", name: T`Autónapló`, description: T`Tankolás, költségek, szerviz és útnapló`, preview: false });
}
