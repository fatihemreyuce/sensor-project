"use strict";
const $ = id => document.getElementById(id);
const data = JSON.parse($("data").textContent);
const fmt = value => Number(value).toLocaleString("tr-TR", {maximumFractionDigits:2});
const percent = ratio => "%" + fmt(100 * ratio);
const key = (a,b) => a * 100 + b;
const byPair = new Map(data.edges.map(edge => [key(edge[0], edge[1]), edge]));
const points = new Map(data.nodes.map(([id,x,y]) => [id,[552-12*x,31+12*y]]));
const ink = "#223a4b";

function options(id, values, initial) {
    $(id).replaceChildren(...values.map(([value,label]) => new Option(label,value)));
    $(id).value = initial;
}

function shortestPath(edges, source, target) {
    const adjacency = new Map(data.nodes.map(([id]) => [id,[]]));
    for (const [a,b] of edges) adjacency.get(a).push(b);
    const queue = [source], previous = new Map([[source,null]]);
    for (let i=0; i<queue.length && !previous.has(target); i++) {
        for (const b of adjacency.get(queue[i])) {
            if (previous.has(b)) continue;
            previous.set(b,queue[i]);
            queue.push(b);
        }
    }
    if (!previous.has(target)) return [];
    const path = [];
    for (let i=target; i!==null; i=previous.get(i)) path.push(i);
    return path.reverse();
}

function segment(ctx, a, b, offset, arrow) {
    const [x,y] = points.get(a), [u,v] = points.get(b);
    const length = Math.hypot(u-x,v-y);
    const dx=(u-x)/length, dy=(v-y)/length;
    const s=[x+8*dx-dy*offset,y+8*dy+dx*offset];
    const e=[u-9*dx-dy*offset,v-9*dy+dx*offset];
    ctx.moveTo(...s); ctx.lineTo(...e);
    if (arrow) {
        ctx.moveTo(e[0]-6*dx-3*dy,e[1]-6*dy+3*dx);
        ctx.lineTo(...e);
        ctx.lineTo(e[0]-6*dx+3*dy,e[1]-6*dy-3*dx);
    }
}

function draw(id, edges, source, target, path, directed) {
    const c = $(id), ctx = c.getContext("2d");
    const color = directed ? "#14685c" : "#9a5127";
    ctx.clearRect(0,0,c.width,c.height);
    ctx.lineWidth=1;
    ctx.strokeStyle="#e3ebe4";
    ctx.fillStyle="#52676a";
    ctx.font="12px system-ui";
    ctx.beginPath();
    for (let i=0;i<=40;i+=10) {
        const x=552-12*i;
        ctx.moveTo(x,31); ctx.lineTo(x,403);
        ctx.fillText(i,x-5,421);
    }
    for (let i=0;i<=30;i+=10) {
        const y=31+12*i;
        ctx.moveTo(66,y); ctx.lineTo(552,y);
        ctx.fillText(i,565,y+4);
    }
    ctx.stroke();
    ctx.fillText("m",575,421);
    ctx.strokeStyle=directed ? "#14685c22" : "#9a512722";
    ctx.lineWidth=.8;
    ctx.beginPath();
    for (const [a,b] of edges) {
        if (directed || a<b) segment(ctx,a,b,directed ? 1 : 0,false);
    }
    ctx.stroke();
    ctx.strokeStyle=color;
    ctx.lineWidth=1.35;
    ctx.beginPath();
    for (const [a,b] of edges) {
        if (a===source) segment(ctx,a,b,directed ? 1 : 0,directed);
    }
    ctx.stroke();
    if (path.length>1) {
        ctx.strokeStyle=ink;
        ctx.lineWidth=2.5;
        ctx.beginPath();
        path.slice(1).forEach((node,i) => segment(ctx,path[i],node,0,directed));
        ctx.stroke();
    }
    ctx.font="bold 9px system-ui";
    ctx.textAlign="center";
    ctx.textBaseline="middle";
    for (const [node,[x,y]] of points) {
        ctx.beginPath();
        ctx.arc(x,y,8,0,2*Math.PI);
        ctx.fillStyle=node===source ? ink : "#f7faf4";
        ctx.fill();
        ctx.strokeStyle=node===source || node===target ? ink : color;
        ctx.lineWidth=node===source || node===target ? 2 : .9;
        ctx.setLineDash(node===target ? [2,2] : []);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle=node===source ? "#fff" : ink;
        ctx.fillText(node,x,y+.4);
    }
    ctx.textAlign="start";
    ctx.textBaseline="alphabetic";
}

function metrics(id, values) {
    $(id).replaceChildren(...values.map(([term,value]) => {
        const cell = document.createElement("div");
        const dt = document.createElement("dt"), dd = document.createElement("dd");
        dt.textContent=term; dd.textContent=value;
        cell.append(dt,dd);
        return cell;
    }));
}

function pathLabel(path) {
    return path.length ? path.join(" → ") + ` (${path.length-1} atlama)` : "Yol yok";
}

function renderSink(tau, source) {
    const row=data.sink.find(r=>Number(r.tau)===tau);
    const maximin=data.maximin.find(r=>Number(r.id)===source);
    const hop=data.sinkHops.find(r=>Number(r.tau)===tau && Number(r.id)===source);
    metrics("sink-summary",[["Sink’e erişim",row.sink_fraction],["Doğrudan erişen",row.direct],
        ["Yalnız çok atlamalı erişen",row.multihop_only],["Erişemeyen",row.unreachable],
        ["54 sensör arasında yönlü çift erişimi",percent(row.sensor_pair_reachable_share)]]);
    const distribution=row.hop_distribution.split(" ").filter(Boolean).map(entry=>{
        const [steps,count]=entry.split(":");
        return `${steps} atlama: ${count} sensör`;
    }).join(" · ");
    $("sink-hops").textContent=`Atlama dağılımı: ${distribution || "—"}. Erişemeyen kimlikler: ${row.unreachable_ids || "—"}.`;
    const access=hop.hops ? `${hop.hops} atlama` : "bu eşikte erişemiyor";
    $("sink-mote").textContent=`Sensör ${source}: ${access}. Maximin eşiği: ${Number(maximin.maximin).toLocaleString("tr-TR",{maximumFractionDigits:8})}. Örnek maximin yolu: ${maximin.witness_path}.`;
}

function render() {
    const tau=Number($("threshold").value), radius=Number($("radius").value);
    const source=Number($("sender").value), target=Number($("receiver").value);
    const measured=data.edges.filter(edge => edge[2]>=tau);
    const geometric=data.edges.filter(edge => edge[3]<=radius);
    const first=shortestPath(measured,source,target), second=shortestPath(geometric,source,target);
    draw("measured",measured,source,target,first,true);
    draw("geometric",geometric,source,target,second,false);
    const [,,p,d]=byPair.get(key(source,target));
    const reverse=byPair.get(key(target,source))[2];
    $("pair").textContent=`${source} → ${target}: ${percent(p)} · ${target} → ${source}: ${percent(reverse)} · Uzaklık: ${fmt(d)} m`;
    $("paths").replaceChildren(
        document.createTextNode(`Ölçülen graf: ${pathLabel(first)}`),document.createElement("br"),
        document.createTextNode(`Disk grafı: ${pathLabel(second)}`));
    const row=data.thresholds.find(r => Number(r.tau)===tau);
    const disk=data.topology.find(r => Number(r.radius_m)===radius);
    const compare=data.comparison.find(r => Number(r.tau)===tau && Number(r.radius_m)===radius);
    metrics("overlap",[["Her iki grafta",compare.TP],["Yalnız disk grafında",compare.FP],
        ["Yalnız ölçülen grafta",compare.FN],["Jaccard",compare.jaccard ? percent(compare.jaccard) : "—"]]);
    metrics("real-summary",[["Yönlü kenar",row.arcs],["Erişilebilir çift",percent(row.reachable_share)],
        ["Zayıf bileşen",row.weak_count],["Güçlü bileşen",row.strong_count],
        ["En büyük güçlü bileşen",row.largest_strong]]);
    metrics("disk-summary",[["İki yönde sayılan kenar",disk.arcs_both_directions],
        ["Erişilebilir çift",percent(disk.reachable_share)],["Bileşen",disk.components],
        ["En büyük bileşen",disk.largest_component]]);
    $("cuts").textContent=`Güçlü kesme düğümleri: ${row.strong_articulation_ids || "—"} · Zayıf: ${row.weak_articulation_ids || "—"}`;
    $("threshold-rows").innerHTML=data.thresholds.map(r => `<tr aria-current="${Number(r.tau)===tau}"><td>${percent(r.tau)}</td><td>${r.arcs}</td><td>${r.weak_count}</td><td>${r.strong_count}</td><td>${r.largest_strong}</td><td>${percent(r.reachable_share)}</td></tr>`).join("");
    renderSink(tau,source);
}

options("threshold",data.thresholds.map(r=>[r.tau,percent(r.tau)]),"0.2");
options("radius",data.topology.map(r=>[r.radius_m,`${fmt(r.radius_m)} m`]),12);
const sensors=data.nodes.map(([id])=>[id,`Sensör ${id}`]);
options("sender",sensors,5);
options("receiver",sensors.filter(([id])=>id!==5),4);
$("sender").addEventListener("change",()=>{
    const target=$("receiver").value;
    options("receiver",sensors.filter(([id])=>id!==Number($("sender").value)),
        target===$("sender").value ? sensors.find(([id])=>id!==Number(target))[0] : target);
    render();
});
for (const id of ["threshold","radius","receiver"]) $(id).addEventListener("change",render);
render();
$("experiment").hidden=false;
$("sensitivity").hidden=false;
$("sink-panel").hidden=false;
$("startup").hidden=true;
