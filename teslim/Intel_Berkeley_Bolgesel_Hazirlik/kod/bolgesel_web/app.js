"use strict";
const $ = id => document.getElementById(id);
const D = JSON.parse($("data").textContent);
const fmt = (v, n=2) => v === "" || v == null ? "—" : Number(v).toLocaleString("tr-TR", {maximumFractionDigits:n});
const pct = v => "%" + fmt(100*Number(v), 1);
const X = x => 552 - 12*x, Y = y => 31 + 12*y;
const sensor = new Map(D.nodes.map(([id,x,y]) => [id,[x,y]]));
const nx = D.grid.nx, ny = D.grid.ny;

function fill(id, values, initial) {
    $(id).replaceChildren(...values.map(([v,l]) => new Option(l, v)));
    $(id).value = initial;
}
function row(cells, current) {
    const tr = document.createElement("tr");
    if (current) tr.setAttribute("aria-current", "true");
    tr.innerHTML = cells.map(c => `<td>${c}</td>`).join("");
    return tr;
}
function pairs(model, param) {
    if (model === "m") return D.edges.filter(e => e[2] >= Number(param)).map(e => [e[0], e[1]]);
    const out = [], lim = param * param;
    for (const [a,[xa,ya]] of sensor) for (const [b,[xb,yb]] of sensor)
        if (a < b && (xa-xb)**2 + (ya-yb)**2 <= lim) out.push([a,b]);
    return out;
}
function currentRef() {
    const model = $("model").value, p = $("param").value;
    return model === "m" ? D.refM.find(r => Number(r.tau) === Number(p)) : D.refD.find(r => Number(r.rc_m) === Number(p));
}
function render() {
    const model = $("model").value, param = $("param").value, rf = Number($("rf").value);
    const ix = Number($("ix").value), iy = Number($("iy").value);
    $("ixo").textContent = ix; $("iyo").textContent = iy;
    const center = D.centers[ix * ny + iy];
    const s = D.scen[`${rf}|${ix}|${iy}`];
    const failed = new Set(s.failed);
    const c = $("map"), ctx = c.getContext("2d");
    ctx.clearRect(0,0,c.width,c.height);
    ctx.fillStyle = "#c8d4df";
    for (const m of D.centers) { ctx.beginPath(); ctx.arc(X(m.x), Y(m.y), 1.6, 0, 7); ctx.fill(); }
    if ($("edges").checked) {
        ctx.strokeStyle = model === "m" ? "rgba(20,104,92,.22)" : "rgba(154,81,39,.22)"; ctx.lineWidth = 1;
        ctx.beginPath();
        for (const [a,b] of pairs(model, param)) {
            const [xa,ya] = sensor.get(a), [xb,yb] = sensor.get(b);
            ctx.moveTo(X(xa), Y(ya)); ctx.lineTo(X(xb), Y(yb));
        }
        ctx.stroke();
    }
    ctx.beginPath(); ctx.arc(X(center.x), Y(center.y), rf*12, 0, 7);
    ctx.fillStyle = "rgba(179,38,30,.10)"; ctx.fill(); ctx.strokeStyle = "#b3261e"; ctx.lineWidth = 1.5; ctx.stroke();
    ctx.beginPath(); ctx.arc(X(center.x), Y(center.y), 4, 0, 7); ctx.fillStyle = "#b3261e"; ctx.fill();
    ctx.font = "10px system-ui"; ctx.textAlign = "center";
    for (const [id,x,y] of D.nodes) {
        const bad = failed.has(id);
        ctx.beginPath(); ctx.arc(X(x), Y(y), 5, 0, 7);
        ctx.fillStyle = bad ? "#b3261e" : "#14685c"; ctx.fill();
        ctx.fillStyle = "#223a4b"; ctx.fillText(id, X(x), Y(y) - 8);
    }
    $("scenario").innerHTML = [
        ["Senaryo", s.id], ["Küme", s.set], ["Merkez", `${center.x.toLocaleString("tr-TR",{maximumFractionDigits:3})} ; ${center.y.toLocaleString("tr-TR",{maximumFractionDigits:3})} m`],
        ["R<sub>f</sub>", rf + " m"], ["Etkilenen", s.failed.length], ["Çalışan", 54 - s.failed.length],
        ["Aynı kümeyi veren senaryo", D.setCounts[s.set]], ["Merkez kimliği", center.id]
    ].map(([k,v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("");
    $("failed").textContent = s.failed.length ? s.failed.join(", ") : "Hiçbir sensör etkilenmiyor";
    const r = currentRef();
    $("ref").innerHTML = [["Yay", r.arcs], ["İzole sensör", r.isolated_count], ["Zayıf bileşen", r.weak_count],
        ["Güçlü bileşen", r.strong_count], ["En büyük güçlü", r.largest_strong], ["Erişilebilir çift", pct(r.reachable_share)],
        ["Ortalama hop", fmt(r.mean_hops)], ["Zayıf kesme noktası", r.weak_articulation_count]]
        .map(([k,v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("");
    $("refnote").textContent = Number(r.arcs) === 0 ? "Bu ağda arıza öncesinde hiç kenar yok." : "";
    document.querySelectorAll("#radius-rows tr").forEach(tr => tr.toggleAttribute("aria-current", Number(tr.dataset.rf) === rf));
}
function setParam() {
    const m = $("model").value;
    if (m === "m") fill("param", D.taus.map(t => [t, "τ = " + t.toLocaleString("tr-TR")]), 0.2);
    else fill("param", D.rcs.map(r => [r, "r_c = " + r + " m"]), 28);
}
function init() {
    $("startup").hidden = true;
    for (const id of ["viewer","radii","refs"]) $(id).hidden = false;
    fill("rf", D.rfs.map(r => [r, r + " m"]), 6);
    $("ix").max = nx - 1; $("iy").max = ny - 1; $("ix").value = Math.floor(nx/2); $("iy").value = Math.floor(ny/2);
    setParam();
    $("radius-rows").replaceChildren(...D.radius.map(r => {
        const tr = row([r.R_f_m, r.min_failed, fmt(r.median_failed), fmt(r.mean_failed), r.max_failed,
            `${r.zero_failed_scenarios} (${pct(r.zero_failed_share)})`, r.unique_sets]);
        tr.dataset.rf = r.R_f_m; return tr;
    }));
    $("m-rows").replaceChildren(...D.refM.map(r => row([fmt(r.tau), r.arcs, r.isolated_count, r.weak_count, r.strong_count, r.largest_strong, pct(r.reachable_share), fmt(r.mean_hops)])));
    $("d-rows").replaceChildren(...D.refD.map(r => row([r.rc_m, r.arcs, r.isolated_count, r.weak_count, r.largest_weak, pct(r.reachable_share), fmt(r.mean_hops)])));
    $("model").addEventListener("change", () => { setParam(); render(); });
    for (const id of ["param","rf","ix","iy","edges"]) $(id).addEventListener("input", render);
    $("map").addEventListener("click", e => {
        const b = $("map").getBoundingClientRect(), k = 600 / b.width;
        const px = (e.clientX - b.left) * k, py = (e.clientY - b.top) * k;
        let best = 0, bd = Infinity;
        D.centers.forEach((m, i) => { const d = (X(m.x)-px)**2 + (Y(m.y)-py)**2; if (d < bd) { bd = d; best = i; } });
        $("ix").value = Math.floor(best / ny); $("iy").value = best % ny; render();
    });
    render();
}
init();
