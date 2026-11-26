"use strict";
const $ = id => document.getElementById(id);
const data = JSON.parse($("data").textContent);
const p = data.protocol;
const names = {random:"Rastgele", square:"Yaklaşık kare", triangular:"Üçgensel kafes", vogel:"Vogel",
    canonical:"Mevcut üçgensel kafes · kontrol", boundary:"Sınırları dolduran üçgensel kafes"};
const colors = ["#a94f20", "#2661ad", "#007968", "#813987"];
const nodeColors = {reach:"#087e72", lost:"#ad540a", failed:"#a23a60", sink:"#233e78"};
const labels = {delta_C_pp:"Kapsama farkı (yüzde puan)", C_eff_pct:"Etkin kapsama (%)",
    fully_connected_alive:"Tam sink erişimi (%)", C_area_pct:"Geometrik kapsama (%)",
    R_sink_pct:"Sink erişimi / 50 (%)", R_alive_pct:"Sink erişimi / çalışan (%)",
    component_count:"Bağlı bileşen sayısı", largest_component:"En büyük bileşen (düğüm)",
    articulation_count:"Kesme düğümü sayısı", articulation_sensor_count:"Kesme sensörü sayısı",
    sink_critical_sensor_count:"Sink için kritik sensör", mean_hops:"Ortalama minimum hop"};
const fmt = value => value == null ? "—" : Number(value).toLocaleString("tr-TR", {maximumFractionDigits:2});
const indices = count => Array.from({length:count}, (_, i) => i);

function options(id, items, previous) {
    const el = $(id);
    el.replaceChildren(...items.map(([value, label]) => new Option(label, value)));
    if (items.some(([value]) => String(value) === String(previous))) el.value = previous;
}

function evaluate(points, failedIds, radius) {
    const nodes = [...points, p.sink_m];
    const sink = nodes.length - 1;
    const failed = new Set(failedIds.map(id => id - 1));
    const live = indices(nodes.length).filter(i => !failed.has(i));
    const adj = nodes.map(() => []);
    const edges = [];
    for (const i of live) for (const j of live) {
        if (j <= i) continue;
        const [x, y] = nodes[i], [u, v] = nodes[j];
        if ((x-u)**2 + (y-v)**2 > (radius + p.esik_toleransi_m)**2) continue;
        adj[i].push(j);
        adj[j].push(i);
        edges.push([i, j]);
    }
    function traverse(start, excluded = -1, seen = new Set()) {
        const queue = [start], depth = [0];
        seen.add(start);
        for (let head = 0; head < queue.length; head++) {
            for (const peer of adj[queue[head]]) {
                if (peer === excluded || seen.has(peer)) continue;
                seen.add(peer);
                queue.push(peer);
                depth.push(depth[head] + 1);
            }
        }
        return [queue, depth];
    }
    function components(excluded = -1) {
        const seen = new Set(), sizes = [];
        for (const i of live) {
            if (i !== excluded && !seen.has(i)) sizes.push(traverse(i, excluded, seen)[0].length);
        }
        return sizes;
    }
    const [reachable, depth] = traverse(sink);
    const reach = new Set(reachable.slice(1));
    const sizes = components();
    const cuts = live.filter(i => components(i).length > sizes.length);
    const critical = cuts.filter(i => reach.has(i));
    const count = Math.round(100 / p.kapsama_hucre_adimi_m);
    const step = p.kapsama_hucre_adimi_m, limit = p.algilama_yaricapi_m;
    const cells = new Uint8Array(count * count);
    for (const i of live) {
        if (i === sink) continue;
        const [x, y] = points[i];
        const level = reach.has(i) ? 2 : 1;
        for (let row = Math.max(0, Math.floor((y-limit)/step)); row < Math.min(count, Math.ceil((y+limit)/step)); row++) {
            for (let col = Math.max(0, Math.floor((x-limit)/step)); col < Math.min(count, Math.ceil((x+limit)/step)); col++) {
                if (((col+.5)*step-x)**2 + ((row+.5)*step-y)**2 > limit**2) continue;
                const id = row * count + col;
                cells[id] = Math.max(cells[id], level);
            }
        }
    }
    let geo = 0, eff = 0;
    for (const cell of cells) {
        geo += Number(cell > 0);
        eff += Number(cell === 2);
    }
    const area = geo / cells.length * 100, effective = eff / cells.length * 100;
    const alive = live.length - 1;
    return {nodes, edges, reach, failed, cells, count, critical, metrics:{
        C_area_pct:area, C_eff_pct:effective, delta_C_pp:area-effective,
        R_sink_pct:reach.size/50*100, R_alive_pct:alive ? reach.size/alive*100 : null,
        fully_connected_alive:alive > 0 && alive === reach.size, component_count:sizes.length,
        largest_component:Math.max(...sizes), articulation_count:cuts.length,
        articulation_sensor_count:cuts.filter(i => i !== sink).length,
        sink_critical_sensor_count:critical.length,
        mean_hops:reach.size ? depth.reduce((sum, value) => sum+value, 0)/reach.size : null
    }};
}

function drawMap(state, control) {
    const canvas = $("map"), ctx = canvas.getContext("2d");
    const margin = 40, span = 540;
    const x = value => margin + span*value/100;
    const y = value => margin + span*(100-value)/100;
    ctx.clearRect(0, 0, 620, 620);
    ctx.fillStyle = "#fff";
    ctx.fillRect(margin, margin, span, span);
    if ($("coverage").checked) {
        const raster = document.createElement("canvas");
        raster.width = raster.height = state.count;
        const layer = raster.getContext("2d");
        const image = layer.createImageData(state.count, state.count);
        state.cells.forEach((level, i) => {
            if (!level) return;
            const row = Math.floor(i/state.count), col = i%state.count;
            const index = ((state.count-1-row)*state.count+col)*4;
            image.data.set(level === 2 && !control ? [192,231,222,255] : [248,224,199,255], index);
        });
        layer.putImageData(image, 0, 0);
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(raster, margin, margin, span, span);
    }
    ctx.font = "13px system-ui";
    ctx.fillStyle = "#50686c";
    ctx.strokeStyle = "#cadad9";
    ctx.beginPath();
    for (const value of [0,20,40,60,80,100]) {
        ctx.moveTo(x(value), y(0)); ctx.lineTo(x(value), y(100));
        ctx.moveTo(x(0), y(value)); ctx.lineTo(x(100), y(value));
        ctx.fillText(value, x(value)-5, y(0)+19);
        ctx.fillText(value, 8, y(value)+4);
    }
    ctx.stroke();
    if ($("links").checked && !control) {
        ctx.strokeStyle = "#476d7770";
        ctx.beginPath();
        for (const [i,j] of state.edges) {
            ctx.moveTo(x(state.nodes[i][0]), y(state.nodes[i][1]));
            ctx.lineTo(x(state.nodes[j][0]), y(state.nodes[j][1]));
        }
        ctx.stroke();
    }
    state.nodes.forEach(([u,v], i) => {
        const sink = i === 50;
        const color = sink ? nodeColors.sink : control ? nodeColors.reach :
            state.failed.has(i) ? nodeColors.failed : state.reach.has(i) ? nodeColors.reach : nodeColors.lost;
        ctx.beginPath();
        ctx.arc(x(u),y(v),sink ? 10 : 5.5,0,Math.PI*2);
        ctx.fillStyle = color;
        ctx.fill();
        ctx.lineWidth = 1.5;
        ctx.strokeStyle = "#fff";
        ctx.stroke();
        ctx.lineWidth = 1;
    });
}

function drawChart(kind, condition, radius) {
    const metric = $("metric").value;
    const multiplier = metric === "fully_connected_alive" ? 100 : 1;
    const chart = $("chart"), context = $("chart-context");
    const records = p.yontemler.map(method => p.rc_m.map(rc =>
        data.summary[[method,kind,condition,metric,rc].join(":")]?.map(v => v == null ? null : v*multiplier)));
    const available = records.some(series => series.some(Boolean));
    chart.hidden = $("chart-legend").hidden = $("chart-values").closest("details").hidden = !available;
    if (!available) {
        context.textContent = "Karşılaştırma eğrileri için rastgele veya bölgesel bir arıza koşulu seçin.";
        return;
    }
    context.textContent = (kind === "random" ? `Rastgele arıza · p = ${fmt(condition)}` : `Bölgesel arıza · Rf = ${fmt(condition)} m`)
        + " · 100 yerleşim bloğu · gölge: %95 güven aralığı";
    const max = Math.max(1, ...records.flat(2).filter(Number.isFinite));
    const ceiling = metric.endsWith("_pct") || metric === "fully_connected_alive" ? 100 : Math.ceil(max/4)*4;
    const x = rc => 62+(rc-12)*41, y = v => 255-v/ceiling*220;
    let svg = "";
    for (const v of indices(5).map(i => i*ceiling/4)) {
        svg += `<path d="M62 ${y(v)}H718" stroke="#d8e3e1"/><text x="53" y="${y(v)+4}" text-anchor="end">${fmt(v)}</text>`;
    }
    for (const rc of [12,14,16,18,20,22,24,28]) svg += `<text x="${x(rc)}" y="276" text-anchor="middle">${rc}</text>`;
    svg += `<path d="M${x(radius)} 28V255" stroke="#536e78" stroke-dasharray="4 5"/>
        <text x="390" y="301" text-anchor="middle">İletişim yarıçapı (m)</text>`;
    records.forEach((series, i) => {
        const valid = series.flatMap((value,j) => value?.[0] == null ? [] : [[p.rc_m[j],value]]);
        const line = index => valid.map(([rc,value]) => `${x(rc)},${y(value[index])}`);
        svg += `<polygon points="${line(1).concat(line(2).reverse()).join(" ")}" fill="${colors[i]}" opacity=".13"/>
            <polyline points="${line(0).join(" ")}" fill="none" stroke="${colors[i]}" stroke-width="2.5"/>`;
        for (const [rc,values] of valid) svg += `<circle cx="${x(rc)}" cy="${y(values[0])}" r="3.1" fill="${colors[i]}"><title>${names[p.yontemler[i]]} · ${fmt(rc)} m · ${fmt(values[0])}</title></circle>`;
    });
    chart.innerHTML = `<g fill="#24424b" font-size="13" font-family="system-ui">${svg}</g>`;
    $("chart-legend").innerHTML = p.yontemler.map((method,i) =>
        `<span><i class="key" style="background:${colors[i]}"></i>${names[method]}</span>`).join("");
    $("chart-values").innerHTML = records.map((series,i) => {
        const values = series[p.rc_m.indexOf(radius)];
        return `<tr><td>${names[p.yontemler[i]]}</td><td>${fmt(values?.[0])}</td><td>${fmt(values?.[1])} – ${fmt(values?.[2])}</td></tr>`;
    }).join("");
}

function render() {
    const method = $("method").value, seed = $("seed").value, radius = Number($("radius").value);
    const control = !p.yontemler.includes(method);
    const kind = control ? "none" : $("kind").value;
    const noFailure = kind === "none", regional = kind === "regional";
    for (const id of ["seed-label","kind-label","radius-label"]) $(id).hidden = control;
    $("condition-label").hidden = $("trial-label").hidden = noFailure;
    $("links").disabled = control;
    $("coverage-note").textContent = control ? "Bej alan geometrik kapsamayı gösterir." :
        "Yeşil alan etkin kapsama, bej alan yalnızca geometrik kapsamadır.";
    $("condition-title").textContent = regional ? "Hasar yarıçapı" : "Arıza olasılığı";
    $("trial-title").textContent = regional ? "Hasar merkezi" : "Arıza tekrarı";
    const conditions = regional ? p.bolgesel_rf_m : p.rastgele_p;
    const axis = p.bolgesel_merkez_ekseni_m;
    const centers = axis.flatMap(x => axis.map(y => [x,y]));
    options("condition", conditions.map((v,i) => [i,regional ? `${fmt(v)} m` : `p = ${fmt(v)}`]), $("condition").value);
    options("trial", (regional ? centers : indices(p.rastgele_tekrar)).map((v,i) =>
        [i,regional ? `${i+1} · (${fmt(v[0])}, ${fmt(v[1])}) m` : `Tekrar ${i+1}`]), $("trial").value);
    const trial = Number($("trial").value), condition = Number($("condition").value);
    const key = data.cases[`${method}:${seed}`];
    const points = control ? data.control.filter(row => row.configuration === method)
        .map(row => [Number(row.x_m),Number(row.y_m)]) : data.points[key];
    const failed = noFailure ? [] : data.masks[key][`${kind}:${condition}:${trial}`];
    const state = evaluate(points, failed, radius);
    drawMap(state, control);
    const summary = control && data.controlSummary.find(row => row.configuration === method);
    const metrics = control ? [["Geometrik kapsama (%)", fmt(summary.C_area_pct)],["Kritik yarıçap (m)",fmt(summary.critical_rc_m)]] :
        Object.entries(state.metrics).map(([metric,value]) => [labels[metric],
            metric === "fully_connected_alive" ? (value ? "Evet" : "Hayır") : fmt(value)]);
    $("metrics").innerHTML = metrics.map(([label,value]) => `<div class="metric"><span>${label}</span><strong>${value}</strong></div>`).join("");
    $("scenario").textContent = control ? "Tekil kontrol konfigürasyonu · geometrik kapsama ve kritik yarıçap." :
        `${names[method]} · seed ${seed} · ${fmt(radius)} m${radius===28 ? " · temel koşul" : " · duyarlılık koşulu"} · sink’e erişen ${state.reach.size}/${50-failed.length} çalışan sensör`;
    $("failed").textContent = control ? "" : `Arızalı sensörler: ${failed.join(", ") || "—"} · Sink için kritik sensörler: ${state.critical.map(i => i+1).join(", ") || "—"}`;
    drawChart(kind, regional ? conditions[condition].toFixed(1) : conditions[condition], radius);
}

options("method", Object.entries(names), "random");
options("seed", indices(100).map(i => [i,i]), 42);
options("radius", p.rc_m.map(rc => [rc,`${fmt(rc)} m${rc===28 ? " · temel" : ""}`]), 28);
options("metric", Object.entries(labels), "delta_C_pp");
$("critical").innerHTML = data.critical.map(row => `<tr><td>${names[row.method]}</td>` +
    ["mean","std","min","max","full_count_16","full_count_20","full_count_28"].map(key => `<td>${fmt(row[key])}</td>`).join("")+"</tr>").join("");
for (const id of ["method","seed","radius","kind","condition","trial","metric","links","coverage"]) $(id).addEventListener("change",render);
render();
$("controls").disabled = false;
document.querySelectorAll("[data-simulation]").forEach(section => { section.hidden = false; });
$("startup").hidden = true;
