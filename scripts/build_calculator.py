#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成离线单页计算器（铅酸恒功率法 + 输入/输出/电池三组开关线材规格），数据来自 battery_data.json。
用法：python3 build_calculator.py <输出路径.html> [--title "XX项目 UPS 电池选型"]
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "battery_data.json"), encoding="utf-8"))

TPL = r"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#f5f7fb;--card:#fff;--bd:#e3e8f0;--tx:#1f2937;--mut:#6b7280;--pri:#2563eb;--pri-l:#e8f0fe;--ok:#0d9488}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:24px;margin:0 0 6px}
.sub{color:var(--mut);margin:0 0 22px;font-size:13px}
.grid{display:grid;grid-template-columns:392px 1fr;gap:20px;align-items:start}
.grid>*{min-width:0}
@media(max-width:900px){.grid{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--bd);border-radius:14px;padding:20px}
.card h2{font-size:15px;margin:0 0 14px;padding-bottom:10px;border-bottom:1px solid var(--bd)}
label{display:block;font-size:12px;color:var(--mut);margin:0 0 4px}
input,select{width:100%;padding:8px 10px;border:1px solid var(--bd);border-radius:8px;font-size:14px;background:#fff;color:var(--tx)}
.f{margin-bottom:12px}
.hint{font-size:11px;color:var(--mut);margin-top:3px}
button{width:100%;padding:11px;border:0;border-radius:9px;background:var(--pri);color:#fff;font-size:14px;font-weight:600;cursor:pointer}
button.sec{background:#fff;border:1px solid var(--bd);color:var(--mut);margin-top:8px}
.sec{margin-bottom:18px}
.sec h3{font-size:13px;margin:0 0 9px;color:var(--pri);font-weight:600;display:flex;align-items:center;gap:7px}
.sec h3:before{content:"";width:3px;height:13px;background:var(--pri);border-radius:2px}
.res{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
@media(max-width:640px){.res{grid-template-columns:repeat(2,1fr)}}
.r{background:#fafbfe;border:1px solid var(--bd);border-radius:10px;padding:9px 12px}
.r span{display:block;font-size:11px;color:var(--mut)}
.r b{font-size:16px;font-weight:700}
.r.hi{background:var(--pri-l);border-color:#bcd3fb}.r.hi b{color:var(--pri)}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{border-bottom:1px solid var(--bd);padding:7px 9px;text-align:left;white-space:nowrap}
th{background:#f7f9fd;color:var(--mut);font-weight:600;font-size:12px}
td b{font-size:13.5px}
td.chk{color:var(--mut);font-size:11.5px}
tr:last-child td{border-bottom:0}
.concl{margin-top:4px;background:#f0fdfa;border:1px solid #ccece7;border-left:4px solid var(--ok);border-radius:10px;padding:13px 16px;font-size:13px;line-height:1.9}
.concl b{color:var(--ok)}
.tips{margin:10px 0 0;padding-left:18px;font-size:12.5px;color:var(--mut);line-height:1.9}
.tips li{margin-bottom:2px}
.err{color:#b91c1c;font-size:12.5px;margin-top:8px;display:none}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%}
.tw::-webkit-scrollbar{height:6px}
.tw::-webkit-scrollbar-thumb{background:#cbd5e1;border-radius:3px}
.tw::-webkit-scrollbar-track{background:transparent}
details{margin-top:14px;border:1px solid var(--bd);border-radius:12px;background:#fff;overflow:hidden}
summary{padding:13px 18px;cursor:pointer;font-weight:600;font-size:14px;list-style:none}
summary::-webkit-details-marker{display:none}
summary:before{content:"▸";margin-right:8px;color:var(--pri)}
details[open] summary:before{content:"▾"}
.body{padding:0 18px 18px}
.foot{margin-top:22px;color:var(--mut);font-size:11.5px;text-align:center}
.sw{display:none;float:right;font-style:normal;font-size:11px;color:var(--mut);font-weight:400}
/* ---------- 结果卡标题 + 复制按钮 ---------- */
.hd{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 14px;padding-bottom:10px;border-bottom:1px solid var(--bd)}
.hd h2{margin:0;padding:0;border:0;font-size:15px}
.copybtn{width:auto;padding:6px 12px;border:0;border-radius:7px;background:var(--pri);color:#fff;font-size:12px;font-weight:600;cursor:pointer;white-space:nowrap;transition:background .15s}
.copybtn:active{transform:translateY(1px)}
.copybtn.done{background:var(--ok)}
.copybtn.fail{background:#b91c1c}
/* ---------- 参考资料工具条 ---------- */
.refbar{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:22px 0 10px}
.refttl{font-size:13px;font-weight:600;color:var(--mut);margin-right:auto}
.mini{width:auto;padding:6px 11px;border:1px solid var(--bd);border-radius:7px;background:#fff;color:var(--tx);font-size:12px;font-weight:500;cursor:pointer}
.mini:hover{border-color:var(--pri);color:var(--pri)}
#refs{display:none}   /* 默认隐藏，JS 按记忆决定是否显示 */
/* ---------- 移动端自适应 ---------- */
@media(max-width:640px){
  .wrap{padding:16px 13px 44px}
  h1{font-size:19px;line-height:1.45}
  .sub{font-size:12px;line-height:1.65;margin-bottom:15px;overflow-wrap:anywhere}
  .grid{gap:14px}
  .card{padding:15px 14px;border-radius:12px}
  .card h2{font-size:14px;margin-bottom:12px;padding-bottom:9px}
  input,select{font-size:16px;padding:10px 11px}          /* 16px 防 iOS 聚焦自动放大 */
  button{padding:13px;font-size:15px}
  .f{margin-bottom:14px}
  .res{grid-template-columns:repeat(2,1fr);gap:8px}
  .r{padding:8px 10px;border-radius:8px}
  .r span{font-size:10.5px;line-height:1.45}
  .r b{font-size:14.5px}
  .sec{margin-bottom:15px}
  .sec h3{font-size:12.5px}
  table{font-size:12px}
  th,td{padding:6px 8px}
  th{font-size:11px}
  td b{font-size:12.5px}
  td.chk{font-size:11px}
  .concl{font-size:12.5px;line-height:1.85;padding:11px 13px;border-radius:9px}
  .tips{font-size:12px;padding-left:16px}
  details{margin-top:11px;border-radius:10px}
  summary{padding:12px 13px;font-size:13px}
  .body{padding:0 13px 13px}
  .foot{font-size:11px;line-height:1.7;margin-top:16px}
  #res-s th,#res-s td{white-space:normal}
  #res-s td:first-child,#res-s td:nth-child(2),#res-s td:nth-child(3){white-space:nowrap}
  #res-s th:nth-child(1),#res-s th:nth-child(2),#res-s th:nth-child(3){white-space:nowrap}
  #res-s td{padding:7px 8px}
  #res-s td.chk{font-size:11px;line-height:1.55}
  .tw table th:first-child,.tw table td:first-child{position:sticky;left:0;z-index:2;background:#fff}
  .tw table th:first-child{background:#f7f9fd}
  .sw{display:inline-block}
  .hd{margin-bottom:12px;padding-bottom:9px}
  .hd h2{font-size:14px}
  .copybtn{padding:8px 13px;font-size:12.5px}
  .refbar{margin:16px 0 9px;gap:8px}
  .refttl{font-size:12px;width:100%;margin:0 0 2px}
  .mini{padding:9px 13px;font-size:12.5px}
}
@media print{.refbar,.copybtn{display:none}}
@media(max-width:320px){
  .res{grid-template-columns:1fr}
  h1{font-size:18px}
}
</style></head><body><div class="wrap">
<h1>__TITLE__</h1>
<p class="sub">恒功率法（W/单体，1.75V/cell @25℃）· 阀控铅酸蓄电池选型 · 输出电池配置与输入 / 输出 / 电池三组开关线材规格</p>
<div class="grid">
  <div class="card">
    <h2>设计输入</h2>
    <div class="f"><label>UPS 容量 kVA</label><input id="kva" type="number" min="1" max="800" value="10"></div>
    <div class="f"><label>UPS 供电</label><select id="supply"><option value="220">220V 单相</option><option value="380">380V 三相</option></select><div class="hint">10kVA 及以下单相，以上三相</div></div>
    <div class="f"><label>负载率 %</label><input id="load" type="number" min="1" max="100" value="80"><div class="hint">单机建议 ≤70%，并机 ≤50%</div></div>
    <div class="f"><label>功率因数 cosφ</label><select id="pf"><option value="0.8">0.8 工频机</option><option value="0.9" selected>0.9 高频机</option><option value="1">1.0 高频机</option></select></div>
    <div class="f"><label>逆变效率 %</label><input id="eff" type="number" min="1" max="100" value="95"></div>
    <div class="f"><label>主机电池电压 Vdc</label><input id="batv" type="number" min="24" max="600" step="12" value="192"></div>
    <div class="f"><label>单节电池电压</label><select id="cellv"><option value="12">12V</option><option value="2">2V</option><option value="auto">自动（12V 优先，不足转 2V）</option></select></div>
    <div class="f"><label>后备时间</label><select id="time">__TIMES__</select></div>
    <div class="f"><label><input id="eng" type="checkbox" style="width:auto;margin-right:6px">启用工程裕量（老化1.25×设计1.10）</label></div>
    <button id="go">立即计算</button><button id="rs" class="sec">重置为默认值</button>
    <div id="err" class="err"></div>
  </div>
  <div class="card">
    <div class="hd"><h2>计算结果</h2><button id="copy" class="copybtn" type="button">复制结果</button></div>
    <div class="sec"><h3>电气量</h3><div class="res" id="res-e"></div></div>
    <div class="sec"><h3>电池选型</h3><div class="res" id="res-b"></div></div>
    <div class="sec"><h3>输入 / 输出 / 电池连接 规格</h3><div class="tw" id="res-s"></div></div>
    <div id="concl"></div>
    <div id="tips"></div>
  </div>
</div>
<div class="refbar">
  <span class="refttl">参考资料 · 4 张数据表</span>
  <button id="refAll" class="mini" type="button">全部展开</button>
  <button id="refHide" class="mini" type="button">显示表格</button>
</div>
<div id="refs">
<details><summary>UPS 主机配套规格（开关 / 线材 / 重量 / 尺寸）<em class="sw">左右滑动 →</em></summary><div class="body tw" id="t-host"></div></details>
<details><summary>12V 阀控铅酸蓄电池恒功率放电表（W/单体 @1.75V/cell）<em class="sw">左右滑动 →</em></summary><div class="body tw" id="t-12"></div></details>
<details><summary>2V 阀控铅酸蓄电池恒功率放电表（W/单体 @1.75V/cell）<em class="sw">左右滑动 →</em></summary><div class="body tw" id="t-2"></div></details>
<details><summary>电池柜规格与可放节数<em class="sw">左右滑动 →</em></summary><div class="body tw" id="t-cab"></div></details>
</div>
<p class="foot">结果用于方案初步测算，工程实施须结合厂家放电曲线与 GB 50174 / YD-T 799 等规范复核。</p>
</div>
<script>
const D=__DATA__;
const $=s=>document.querySelector(s);
const n=v=>{const x=parseFloat(String(v??"").replace(/[^\d.\-]/g,""));return isFinite(x)?x:0};
const f=(x,d=2)=>isFinite(x)?x.toFixed(d):"--";
/* 纯文本排版：按显示宽度对齐（中文/全角算 2 列） */
const WIDE=/[\u1100-\u115F\u2E80-\uA4CF\uAC00-\uD7A3\uF900-\uFAFF\uFE30-\uFE6F\uFF00-\uFF60\uFFE0-\uFFE6]/;
const cw=s=>[...String(s)].reduce((a,c)=>a+(WIDE.test(c)?2:1),0);
const pad=(s,w,right)=>{s=String(s);const d=Math.max(0,w-cw(s));return right?" ".repeat(d)+s:s+" ".repeat(d)};
const kv=(k,v)=>pad("  "+k,20)+v;
function alignTable(head,rows){
  const all=[head,...rows],w=head.map((_,i)=>Math.max(...all.map(r=>cw(r[i]??"")))+2);
  return all.map(r=>r.map((c,i)=>pad(c??"",w[i])).join("").replace(/[ ]+$/,"")).join("\n");
}
function copyText(t){
  if(navigator.clipboard&&window.isSecureContext)return navigator.clipboard.writeText(t);
  return new Promise((ok,no)=>{
    const ta=document.createElement("textarea");
    ta.value=t;ta.setAttribute("readonly","");ta.style.cssText="position:fixed;top:-9999px;opacity:0";
    document.body.appendChild(ta);ta.select();ta.setSelectionRange(0,t.length);
    let r=false;try{r=document.execCommand("copy")}catch(e){}
    document.body.removeChild(ta);r?ok():no(new Error("execCommand copy failed"));
  });
}

const HDR={"UPS输入电缆":"UPS输入线材","UPS输出电缆":"UPS输出线材","电池组电缆":"电池线材"};
function table(el,rows){
  if(!rows||!rows.length)return;
  const cols=Object.keys(rows[0]);
  el.innerHTML="<table><thead><tr>"+cols.map(c=>`<th>${HDR[c]||c}</th>`).join("")+"</tr></thead><tbody>"+
    rows.map(r=>"<tr>"+cols.map(c=>`<td>${String(r[c]??"")}</td>`).join("")+"</tr>").join("")+"</tbody></table>";
}
function hostFor(kva,supply){
  const c=D.upsHosts.filter(h=>+h["UPS供电"]===+supply&&n(h["UPS容量"])>=kva);
  return c.length?c.reduce((a,b)=>n(a["UPS容量"])<=n(b["UPS容量"])?a:b):null;
}
function cabinetFor(model,cells){
  // 取容量足够且最接近的柜（最小够用者）；表中同档顺序为 4/8/16/32/20/40，非升序
  let best=null;
  for(const c of D.cabinets){const cap=n(c[model]); if(cap&&cap>=cells&&(!best||cap<best.cap))best={型号:c["电池柜型号"],尺寸:c["电池柜尺寸"],cap};}
  return best;
}
function pickLead(req,cellvPref,batv,timeKey){
  const pool = cellvPref==="auto"?[12,2]:[+cellvPref];
  let att=[];
  for(const cv of pool){
    const rows=(cv===12?D.lead12:D.lead2).map(r=>({r,w:n(r[timeKey])})).filter(o=>o.w>0).sort((a,b)=>a.w-b.w);
    if(!rows.length)continue;
    let found=false;
    for(let g=1;g<=4&&!found;g++){
      for(const o of rows){ if(o.w*g>=req-1e-9){ att.push({g,cv,w:o.w*g,row:o.r,margin:o.w*g/req}); found=true; break; } }
    }
  }
  if(!att.length)return null;
  att.sort((a,b)=> a.g-b.g || (a.cv===12?0:1)-(b.cv===12?0:1) || a.margin-b.margin);
  const best=att[0]; best.alts=att.slice(1,3);
  best.cells=Math.round(batv/best.cv);
  return best;
}
function cards(el,items,hiFrom){
  el.innerHTML=items.map((it,i)=>`<div class="r${hiFrom!==undefined&&i>=hiFrom?" hi":""}"><span>${it[0]}</span><b>${it[1]}</b></div>`).join("");
}
function specTable(sp,e){
  if(!sp){
    return `<div style="font-size:12.5px;color:#b45309;background:#fef6e7;border:1px solid #fde3b5;border-radius:9px;padding:10px 12px">
      未匹配到标准主机规格，请按 ≥1.25×持续电流 自行选配：输入 ${f(e.最大输入电流A*1.25,1)} A / 输出 ${f(e.最大输出电流A*1.25,1)} A / 电池 ${f(e.电池组最大电流A*1.25,1)} A。</div>`;
  }
  const row=(name,sw,ca,need)=>{
    const swv=parseFloat(sw)||0, ratio=need>0?swv/need:9;
    let tag,style;
    if(swv<need){ tag=`⚠ ${f(ratio,2)} 倍，小于持续电流，须换大`; style=' style="color:#dc2626;font-weight:600"'; }
    else if(swv<need*1.25){ tag=`${f(ratio,2)} 倍（标准等级）`; style=' style="color:#b45309"'; }
    else { tag=`${f(ratio,2)} 倍 ✓`; style=' style="color:#15803d"'; }
    return `<tr><td><b>${name}</b></td><td><b>${sw} A</b></td><td><b>${ca}</b></td>`+
      `<td class="chk"${style}>≥1.25×${f(need,1)} = ${f(need*1.25,1)} A ｜ ${tag}</td></tr>`;
  };
  return `<table><thead><tr><th>回路</th><th>开关规格</th><th>线材规格</th><th>校核（持续电流 × 1.25，括号内为实际倍数）</th></tr></thead><tbody>
    ${row("输入侧",sp.input.switch_a,sp.input.cable,e.最大输入电流A)}
    ${row("输出侧",sp.output.switch_a,sp.output.cable,e.最大输出电流A)}
    ${row("电池连接",sp.battery.switch_a,sp.battery.cable,e.电池组最大电流A)}
  </tbody></table>`;
}

let REPORT="";
const nowStr=()=>{const d=new Date(),p=x=>String(x).padStart(2,"0");
  return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;};

function calc(){
  const kva=n($("#kva").value), supply=+$("#supply").value, load=n($("#load").value), pf=n($("#pf").value),
        eff=n($("#eff").value), batv=n($("#batv").value), cellv=$("#cellv").value,
        timeKey=$("#time").value, eng=$("#eng").checked;
  const errs=[];
  if(!(kva>=1&&kva<=800))errs.push("UPS 容量需 1~800kVA");
  if(!(load>=1&&load<=100))errs.push("负载率需 1~100%");
  if(!(eff>=1&&eff<=100))errs.push("逆变效率需 1~100%");
  if(!(batv>=24&&batv<=600)||batv%12!==0)errs.push("电池电压需 24~600V 且为 12 的倍数");
  if(errs.length){const el=$("#err");el.style.display="block";el.textContent="⚠ "+errs.join("；");return;}
  $("#err").style.display="none";

  const actual=kva*pf*load/100;
  const inA=supply===220?kva*1000/220/0.8:kva*1000/380/1.73/0.8;
  const outA=inA*0.8, groupA=kva*1000*pf/batv*1.15;
  const cellPower=actual*1000/(eff/100)/batv*2;
  const factor=eng?1.25*1.1:1, req=cellPower*factor;
  const e={"最大输入电流A":inA,"最大输出电流A":outA,"电池组最大电流A":groupA};
  const host=hostFor(kva,supply);
  const sp=host?{input:{switch_a:host["UPS输入开关"],cable:host["UPS输入电缆"]},
                 output:{switch_a:host["UPS输出开关"],cable:host["UPS输出电缆"]},
                 battery:{switch_a:host["电池组开关"],cable:host["电池组电缆"]}}:null;

  /* ---- 纯文本报告（供复制） ---- */
  const R=["UPS 蓄电池选型计算结果","生成时间："+nowStr(),"计算方法：恒功率法（W/单体 @1.75V/cell，25℃）",""];
  R.push("【输入条件】",
    kv("UPS 容量",kva+" kVA"),
    kv("UPS 供电",supply===220?"220V 单相":"380V 三相"),
    kv("负载率",load+"%"),
    kv("功率因数 cosφ",String(pf)),
    kv("逆变效率",eff+"%"),
    kv("主机电池电压",batv+" Vdc"),
    kv("单节电池电压",cellv==="auto"?"自动（12V 优先，不足转 2V）":cellv+"V"),
    kv("后备时间",timeKey),
    kv("工程裕量",eng?"启用（老化 1.25× × 设计 1.10×）":"未启用"),"");
  R.push("【电气量】",
    kv("UPS 实际功率",f(actual)+" kW"),
    kv("最大输入电流",f(inA)+" A"),
    kv("最大输出电流",f(outA)+" A"),
    kv("电池组最大电流",f(groupA)+" A"),
    kv("电池单体功率",f(cellPower)+" W/单体"),
    kv("需求功率(含裕量)",f(req)+" W/单体"),"");
  const specTxt=["【开关与线材规格】"];
  if(sp){
    const vd=(s,nd)=>{const x=parseFloat(s)||0;return x<nd?"⚠ 须换大":(x<nd*1.25?"△ 裕量<1.25":"✓")};
    specTxt.push(alignTable(["回路","开关规格","线材规格","持续电流","需求(1.25×)","判定"],[
      ["输入侧",sp.input.switch_a+" A",String(sp.input.cable),f(inA,1)+" A",f(inA*1.25,1)+" A",vd(sp.input.switch_a,inA)],
      ["输出侧",sp.output.switch_a+" A",String(sp.output.cable),f(outA,1)+" A",f(outA*1.25,1)+" A",vd(sp.output.switch_a,outA)],
      ["电池连接",sp.battery.switch_a+" A",String(sp.battery.cable),f(groupA,1)+" A",f(groupA*1.25,1)+" A",vd(sp.battery.switch_a,groupA)]
    ]));
  }else{
    specTxt.push(kv("输入侧","未匹配标准主机，按 ≥1.25× 自选 "+f(inA*1.25,1)+" A"),
                 kv("输出侧","未匹配标准主机，按 ≥1.25× 自选 "+f(outA*1.25,1)+" A"),
                 kv("电池连接","未匹配标准主机，按 ≥1.25× 自选 "+f(groupA*1.25,1)+" A"));
  }
  specTxt.push("");

  cards($("#res-e"),[["UPS 实际功率",f(actual)+" kW"],["最大输入电流",f(inA)+" A"],["最大输出电流",f(outA)+" A"],
    ["电池组最大电流",f(groupA)+" A"],["电池单体功率",f(cellPower)+" W"],["需求 W/单体(含裕量)",f(req)]]);
  $("#res-s").innerHTML=specTable(sp,e);

  const pick=pickLead(req,cellv,batv,timeKey);
  if(!pick){
    $("#res-b").innerHTML=`<div class="r"><span>选型</span><b>无匹配</b></div>`;
    $("#concl").innerHTML=`<div class="concl" style="border-left-color:#b91c1c;background:#fef2f2;border-color:#fecaca">
      4 组并联内（含 12V / 2V 全型号）无法满足 ${f(req)} W/单体，请缩短后备时间或提高直流电压平台。</div>`;
    $("#tips").innerHTML="";
    R.push("【电池选型】",kv("选型结果","无匹配（4 组并联内 12V / 2V 全型号均不满足 "+f(req)+" W/单体）"),"");
    R.push(...specTxt);
    R.push("【建议】","  缩短后备时间，或提高主机直流电压平台后重新计算。","");
    REPORT=R.join("\n");return;
  }
  const model=pick.row["型号"], total=pick.cells*pick.g, wt=n(pick.row["重量"])*total;
  const cab=pick.cv===12?cabinetFor(model,pick.cells):null;
  cards($("#res-b"),[["推荐型号",model],["电池组数",pick.g+" 组"],["组内节数",pick.cells+" 节"],
    ["电池总数",total+" 节"],["选型功率",f(pick.w)+" W"],["裕量",f(pick.margin)+" 倍"],
    ["电池总重",f(wt,1)+" kg"],["电池柜",cab?cab.型号:"电池架/定制柜"]],0);

  $("#concl").innerHTML=`<div class="concl">结论：配置 <b>${pick.g}</b> 组 × <b>${pick.cells}</b> 节 <b>${model}</b>
    （${pick.row["系列"]} 系列，${pick.row["容量"]}Ah/${pick.row["电压"]}V，${pick.row["尺寸"]}mm，单只 ${pick.row["重量"]}kg），
    共 <b>${total}</b> 节，电池总重 ≈ <b>${f(wt,1)}</b> kg，裕量 <b>${f(pick.margin)}</b> 倍。
    ${pick.alts.length?"<br>备选："+pick.alts.map(a=>`${String(a.row["型号"]).startsWith(String(a.row["系列"]))?a.row["型号"]:a.row["系列"]+" "+a.row["型号"]}×${a.g}组（${f(a.margin)}倍）`).join("；"):""}</div>`;

  const tips=[];
  if(cab)tips.push(`电池柜：${pick.g} 个 ${cab.型号}（${cab.尺寸}mm），单柜 ${cab.cap} 节，共可放 ${pick.g*cab.cap} 节 ≥ ${total} 节，请核对安装空间与门宽`);
  else tips.push("2V 电池按电池架/定制柜配置，需厂家出图并核对承重");
  tips.push(`总重 ${f(wt,1)} kg，超过 1 吨须做楼板荷载复核（机房活荷载一般 8~10 kN/m²）`);
  if(sp){
    tips.push(`开关校核：输入 ${sp.input.switch_a}A 对 ${f(inA*1.25,1)}A；输出 ${sp.output.switch_a}A 对 ${f(outA*1.25,1)}A；电池 ${sp.battery.switch_a}A 对 ${f(groupA*1.25,1)}A`);
    const pr=[["输入",sp.input.switch_a,inA],["输出",sp.output.switch_a,outA],["电池",sp.battery.switch_a,groupA]];
    const bad=pr.filter(([n,sw,need])=>parseFloat(sw)<need);
    if(bad.length)tips.push(`⚠ 开关额定电流小于持续电流，必须换大：`+bad.map(([n,sw,need])=>`${n} ${sw}A &lt; ${f(need,1)}A`).join("；"));
    const tight=pr.filter(([n,sw,need])=>parseFloat(sw)>=need&&parseFloat(sw)<need*1.25);
    if(tight.length)tips.push(`开关取厂家标准等级、裕量不足 1.25 倍（须按样本确认脱扣整定）：`+tight.map(([n,sw,need])=>`${n} ${sw}A/${f(need,1)}A=${f(sw/need,2)}`).join("；"));
  }
  if(pick.g>1)tips.push(`并联 ${pick.g} 组：须同型号同批次、等长电缆、做均流；组数须 ≤4 组`);
  if(load>80)tips.push("负载率偏高：单机建议 ≤70%，并机 ≤50%");
  $("#tips").innerHTML="<ul class='tips'>"+tips.map(t=>`<li>${t}</li>`).join("")+"</ul>";

  /* ---- 报告：电池选型 + 规格 + 结论 + 复核提示 ---- */
  const altTxt=pick.alts.length?pick.alts.map(a=>`${String(a.row["型号"]).startsWith(String(a.row["系列"]))?a.row["型号"]:a.row["系列"]+" "+a.row["型号"]}×${a.g}组（${f(a.margin)}倍）`).join("；"):"无";
  R.push("【电池选型】",
    kv("推荐型号",String(model).startsWith(String(pick.row["系列"]))?model:pick.row["系列"]+" "+model),
    kv("系列 / 容量",`${pick.row["系列"]} 系列 / ${pick.row["容量"]}Ah / ${pick.row["电压"]}V`),
    kv("单只尺寸",pick.row["尺寸"]+" mm"),
    kv("单只重量",pick.row["重量"]+" kg"),
    kv("电池组数",pick.g+" 组"),
    kv("组内节数",pick.cells+" 节"),
    kv("电池总数",total+" 节"),
    kv("选型功率",f(pick.w)+" W/单体"),
    kv("选型裕量",f(pick.margin)+" 倍（需求 "+f(req)+" W/单体）"),
    kv("电池总重",f(wt,1)+" kg"),
    kv("电池柜",cab?`${cab.型号}（${cab.尺寸}mm，单柜 ${cab.cap} 节）`:"电池架 / 定制柜"),
    kv("备选方案",altTxt),"");
  R.push(...specTxt);
  R.push("【结论】",
    kv("推荐配置",`${pick.g} 组 × ${pick.cells} 节 ${model}`),
    kv("电池总数 / 总重",`${total} 节 / ${f(wt,1)} kg`),"");
  R.push("【复核提示】");
  tips.forEach((t,i)=>R.push("  "+(i+1)+". "+t.replace(/&lt;/g,"<").replace(/&gt;/g,">")));
  R.push("");
  R.push("—— 由「UPS 蓄电池选型计算器」生成；工程实施须结合厂家放电曲线与 GB 50174 / YD-T 799 复核。");
  REPORT=R.join("\n");
}

$("#go").onclick=calc;
$("#rs").onclick=()=>{$("#kva").value=10;$("#supply").value=220;$("#load").value=80;$("#pf").value="0.9";
  $("#eff").value=95;$("#batv").value=192;$("#cellv").value=12;$("#time").value="1小时";$("#eng").checked=false;calc();};
$("#kva").addEventListener("input",e=>{$("#supply").value=(parseFloat(e.target.value)||0)>10?380:220});

/* ---------- 复制结果 ---------- */
$("#copy").onclick=async()=>{
  const b=$("#copy");
  if(!REPORT){b.textContent="请先计算";setTimeout(()=>b.textContent="复制结果",1500);return;}
  try{await copyText(REPORT);b.textContent="✓ 已复制";b.classList.add("done");}
  catch(e){b.textContent="复制失败，请手选";b.classList.add("fail");}
  setTimeout(()=>{b.textContent="复制结果";b.classList.remove("done","fail");},2000);
};

/* ---------- 参考表：默认隐藏 / 按需显示 / 一键展开（记忆） ---------- */
const refs=$("#refs"), dets=[...refs.querySelectorAll("details")];
let refOpen=false, refVisible=false;
const applyAll=()=>{$("#refAll").textContent=refOpen?"全部收起":"全部展开";};
const syncRefAll=v=>{if(v!==undefined){refOpen=v;dets.forEach(d=>{d.open=v});}applyAll();};
const setRefVisible=v=>{
  refVisible=v;
  refs.style.display=v?"block":"none";
  $("#refHide").textContent=v?"隐藏表格":"显示表格";
  try{localStorage.setItem("upsCalc.refVisible",v?"1":"0")}catch(e){}
};
$("#refHide").onclick=()=>setRefVisible(!refVisible);
$("#refAll").onclick=()=>{
  if(!refVisible){setRefVisible(true);syncRefAll(true);return;}  /* 隐藏状态下点「全部展开」：先显示再全部展开 */
  syncRefAll(!refOpen);
};
dets.forEach(d=>d.addEventListener("toggle",()=>{
  refOpen=dets.every(x=>x.open);applyAll();
}));
let initVis=false;
try{initVis=localStorage.getItem("upsCalc.refVisible")==="1"}catch(e){}
setRefVisible(initVis);

table($("#t-host"),D.upsHosts);
table($("#t-12"),D.lead12);
table($("#t-2"),D.lead2);
table($("#t-cab"),D.cabinets);
calc();
</script></body></html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--title", default="UPS 蓄电池选型计算器")
    a = ap.parse_args()
    times = "\n".join(
        f'<option value="{k}"{" selected" if k == "1小时" else ""}>{k}</option>' for k in
        ["15分钟", "30分钟", "1小时", "1.5小时", "2小时", "3小时", "4小时", "6小时", "8小时"])
    html = (TPL.replace("__TITLE__", a.title)
               .replace("__TIMES__", times)
               .replace("__DATA__", json.dumps(
                   {k: DATA[k] for k in ("upsHosts", "lead12", "lead2", "cabinets")},
                   ensure_ascii=False)))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ 已生成：{a.out}（{len(html)/1024:.1f} KB）")


if __name__ == "__main__":
    main()
