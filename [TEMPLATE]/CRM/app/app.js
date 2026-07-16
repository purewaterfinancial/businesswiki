/* CRM front end — reads/writes the company folder through server.py.
   The CSVs in `9. Databases` stay the source of truth; this UI is a
   synced view organized by the five pillars and their ten columns. */
"use strict";

const $ = (sel, el = document) => el.querySelector(sel);
const esc = s => String(s ?? "").replace(/[&<>"']/g,
  c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const DB_META = {
  activities:   { label: "Activities",   title: r => r.subject || r.id, sub: r => [r.type, r.date, r.status].filter(Boolean).join(" · "),
                  fields: ["date", "type", "subject", "notes", "related_contact_ids", "related_deal_id", "owner", "status"],
                  links: ["related_contact_ids", "related_deal_id"] },
  contacts:     { label: "Contacts",     title: r => r.name || r.id,    sub: r => [r.role, r.organization, r.email].filter(Boolean).join(" · "),
                  fields: ["name", "type", "email", "phone", "organization", "role", "tags", "notes"], links: [] },
  deals:        { label: "Deals",        title: r => r.name || r.id,    sub: r => [r.stage, r.value && `${r.value} ${r.currency || ""}`.trim(), r.expected_close].filter(Boolean).join(" · "),
                  fields: ["name", "stage", "value", "currency", "expected_close", "related_contact_ids", "owner", "notes"],
                  links: ["related_contact_ids"] },
  documents:    { label: "Documents",    title: r => r.title || r.id,   sub: r => [r.type, r.date, r.path].filter(Boolean).join(" · "),
                  fields: ["title", "type", "path", "date", "related_ids", "tags", "notes"], links: ["related_ids"] },
  transactions: { label: "Transactions", title: r => r._label,          sub: r => r._sub, fields: [], links: ["related_deal_id"] },
  tasks:        { label: "Tasks",        title: r => r.title || r.id,   sub: r => [r.status, r.assignee, r.due && `due ${r.due}`, r.recurrence].filter(Boolean).join(" · "),
                  fields: ["title", "status", "assignee", "due", "recurrence", "related_ids", "notes"], links: ["related_ids"] },
};
const PREFIX_DB = { ACT: "activities", CON: "contacts", DEA: "deals", DOC: "documents", TXN: "transactions", TSK: "tasks" };

let S = null;          // server state
let currentPillar = 0;

/* ————— data ————— */
async function refresh() {
  S = await (await fetch("/api/state")).json();
  const name = S.company?.identity?.name || "Company";
  $("#companyName").textContent = name;
  document.title = `${name} · CRM`;
  renderNav();
  render();
}

function entries() {  // transactions grouped into journal entries
  const groups = {};
  for (const line of S.databases.transactions) {
    (groups[line.entry_id] ||= []).push(line);
  }
  return Object.entries(groups).map(([id, lines]) => {
    const total = lines.reduce((a, l) => a + (parseFloat(l.debit) || 0), 0);
    return { id, entry_id: id, lines, pillars: lines[0].pillars, date: lines[0].date,
      related_deal_id: lines[0].related_deal_id, notes: lines[0].notes,
      _label: `${lines[0].counterparty || lines[0].category || id} — ${total} ${lines[0].currency || ""}`.trim(),
      _sub: `${lines[0].date} · ${lines.length} lines · ${lines.map(l => l.account_name).join(" / ")}` };
  });
}

function rowsFor(db) { return db === "transactions" ? entries() : S.databases[db]; }
function tagged(db, code) { return rowsFor(db).filter(r => (r.pillars || "").split(";").includes(code)); }

/* ————— company index panels: what each pillar pulls from the index ————— */
function factsFor(pi) {
  const c = S.company, id = c.identity || {}, list = v => (v || []).join(", ");
  return [
    [["What we do", id.description], ["Tagline", c.brand?.tagline], ["Website", c.contact?.website]],
    [["Brand", [c.brand?.tagline, list(c.brand?.colors)].filter(Boolean).join(" · ")], ["Domains", list(c.online?.domains)], ["Social", list(c.online?.social)], ["Email", c.contact?.email]],
    [["Address", c.contact?.address], ["Phone", c.contact?.phone], ["Tools", (c.tools?.accounts || []).length ? list(c.tools.accounts) : ""], ["Index status", c.meta?.status]],
    [["Principal", c.ownership?.principal], ["Key people", (c.people || []).filter(p => p.name).map(p => `${p.name} (${p.role || "—"})`).join(", ")]],
    [["Legal name", id.legal_name], ["Entity", [id.entity_type, id.jurisdiction].filter(Boolean).join(", ")], ["Tax ID", id.tax_id], ["Formed", id.formation_date], ["Currency", c.finance?.base_currency], ["FY end", c.finance?.fiscal_year_end], ["Basis", c.finance?.accounting_basis], ["Banks", list(c.finance?.bank_accounts)]],
  ][pi];
}

/* ————— rendering ————— */
function renderNav() {
  $("#pillarNav").innerHTML = S.pillars.map((p, i) => {
    const [a, b] = p.name.split(" + ");
    return `<button class="${i === currentPillar ? "on" : ""}" data-i="${i}">${esc(a)} + ${esc(b)}<small>${p.columns.map(c => c.code).join(" · ")}</small></button>`;
  }).join("");
  $("#pillarNav").querySelectorAll("button").forEach(b =>
    b.onclick = () => { currentPillar = +b.dataset.i; renderNav(); render(); });
}

function cardHTML(db, r) {
  const m = DB_META[db];
  const links = m.links.flatMap(f => (r[f] || "").split(";").filter(Boolean));
  const tags = (r.pillars || "").split(";").filter(Boolean);
  return `<div class="card" data-db="${db}" data-id="${esc(r.id)}">
    <b>${esc(m.title(r))}</b><span>${esc(m.sub(r))}</span>
    ${links.length || tags.length ? `<div class="chips">
      ${links.map(id => `<span class="chip" data-ref="${esc(id)}">${esc(id)}</span>`).join("")}
      ${tags.map(t => `<span class="chip tag">${esc(t)}</span>`).join("")}</div>` : ""}
  </div>`;
}

function render() {
  const p = S.pillars[currentPillar];
  const facts = factsFor(currentPillar);
  $("#view").innerHTML = `
    <section class="glass indexPanel">
      <h2>From the company index</h2>
      <dl class="facts">${facts.map(([k, v]) =>
        `<div><dt>${esc(k)}</dt><dd class="${v ? "" : "blank"}">${esc(v || "—")}</dd></div>`).join("")}</dl>
    </section>
    <div class="columns">${p.columns.map(col => {
      const groups = Object.keys(DB_META)
        .map(db => ({ db, rows: tagged(db, col.code) }))
        .filter(g => g.rows.length);
      return `<section class="glass col"><h3>${esc(col.name)}
          <span class="code">${col.code}</span>
          <span class="n">${groups.reduce((a, g) => a + g.rows.length, 0)}</span></h3>
        ${groups.length ? groups.map(g => `<div class="dbgroup"><h4>${DB_META[g.db].label}</h4>
            ${g.rows.map(r => cardHTML(g.db, r)).join("")}</div>`).join("")
          : `<div class="empty">Nothing tagged ${col.code} yet.</div>`}
      </section>`;
    }).join("")}</div>`;
  wireCards($("#view"));
}

function wireCards(root) {
  root.querySelectorAll(".card").forEach(c =>
    c.onclick = () => showRecord(c.dataset.db, c.dataset.id));
  root.querySelectorAll(".chip[data-ref]").forEach(ch =>
    ch.onclick = e => { e.stopPropagation(); openRef(ch.dataset.ref); });
}

function openRef(id) {
  const db = PREFIX_DB[id.slice(0, 3)];
  if (!db) return;
  const key = db === "transactions" ? id.replace(/-\d+$/, "") : id;
  showRecord(db, key);
}

/* ————— record modal ————— */
function findRecord(db, id) { return rowsFor(db).find(r => r.id === id); }

function backlinks(id) {
  const out = [];
  for (const db of Object.keys(DB_META)) {
    for (const r of rowsFor(db)) {
      const hay = DB_META[db].links.map(f => r[f] || "").join(";");
      if (hay.split(";").includes(id)) out.push({ db, r });
    }
  }
  return out;
}

function showRecord(db, id) {
  const r = findRecord(db, id);
  if (!r) return;
  const m = DB_META[db];
  let body;
  if (db === "transactions") {
    body = `<dl class="kv">${r.lines.map(l =>
      `<dt>${esc(l.account_number)} ${esc(l.account_name)}</dt>
       <dd>${l.debit ? `Dr ${esc(l.debit)}` : `Cr ${esc(l.credit)}`} ${esc(l.currency)}</dd>`).join("")}
      <dt>date</dt><dd>${esc(r.date)}</dd>
      ${r.notes ? `<dt>notes</dt><dd>${esc(r.notes)}</dd>` : ""}</dl>`;
  } else {
    body = `<dl class="kv">${m.fields.map(f =>
      `<dt>${esc(f.replaceAll("_", " "))}</dt><dd>${esc(r[f] || "—")}</dd>`).join("")}</dl>`;
  }
  const back = backlinks(db === "transactions" ? r.entry_id : id);
  openModal(`
    <h2>${esc(m.title(r))}</h2><div class="mono">${m.label} · ${esc(id)} · ${esc(r.pillars || "untagged")}</div>
    ${body}
    ${back.length ? `<div class="mono" style="margin-top:14px">Referenced by</div>
      ${back.map(b => cardHTML(b.db, b.r)).join("")}` : ""}
    <div class="actions">
      ${db !== "transactions" ? `<button class="btn" id="editBtn">Edit</button>` : ""}
      <button class="btn prime" id="closeBtn">Close</button>
    </div>`);
  wireCards($("#modalBody"));
  $("#closeBtn").onclick = closeModal;
  const eb = $("#editBtn");
  if (eb) eb.onclick = () => recordForm(db, r);
}

/* ————— forms ————— */
function pillarPicker(selected = "") {
  const on = selected.split(";");
  return `<div class="field"><label>Pillar columns (the glue)</label><div class="pillarPick">
    ${S.pillars.flatMap(p => p.columns).map(c =>
      `<label><input type="checkbox" name="pillars" value="${c.code}" ${on.includes(c.code) ? "checked" : ""}>${c.code} ${esc(c.name)}</label>`).join("")}
  </div></div>`;
}

function pickedPillars(form) {
  return [...form.querySelectorAll('input[name="pillars"]:checked')].map(i => i.value).join(";");
}

function recordForm(db = "contacts", existing = null) {
  const m = DB_META[db];
  openModal(`
    <h2>${existing ? "Edit" : "New"} record</h2><div class="mono">synced to 9. Databases/${db}.csv</div>
    <form id="recForm">
      ${existing ? "" : `<div class="field"><label>Database</label>
        <select id="dbPick">${Object.keys(DB_META).map(d =>
          `<option value="${d}" ${d === db ? "selected" : ""}>${DB_META[d].label}</option>`).join("")}</select></div>`}
      ${db === "transactions" ? txnFields() : m.fields.map(f =>
        `<div class="field"><label>${esc(f.replaceAll("_", " "))}</label>
         ${f === "notes" ? `<textarea name="${f}" rows="2">${esc(existing?.[f] || "")}</textarea>`
          : `<input name="${f}" value="${esc(existing?.[f] || "")}" ${f === "date" || f === "expected_close" ? 'placeholder="YYYY-MM-DD"' : ""}>`}</div>`).join("")}
      ${pillarPicker(existing?.pillars || "")}
      <div class="err" id="formErr"></div>
      <div class="actions"><button type="button" class="btn" id="cancelBtn">Cancel</button>
      <button type="submit" class="btn prime">${existing ? "Save" : "Create"}</button></div>
    </form>`);
  $("#cancelBtn").onclick = closeModal;
  const dbPick = $("#dbPick");
  if (dbPick) dbPick.onchange = () => recordForm(dbPick.value);
  if (db === "transactions") wireTxn();
  $("#recForm").onsubmit = async e => {
    e.preventDefault();
    const form = e.target, record = {};
    if (db === "transactions") {
      Object.assign(record, txnPayload(form));
    } else {
      for (const f of m.fields) record[f] = form.elements[f].value.trim();
    }
    record.pillars = pickedPillars(form);
    try {
      if (existing) await api("PUT", "/api/records", { database: db, id: existing.id, record });
      else await api("POST", "/api/records", { database: db, record });
      closeModal(); await refresh(); toast(existing ? "Saved." : "Created.");
    } catch (err) { showErr(err); }
  };
}

/* transactions: double-entry journal builder backed by the COA */
function accountOptions(sel = "") {
  return `<option value="">account…</option>` + S.chart_of_accounts
    .filter(a => a.status === "active")
    .map(a => `<option value="${a.account_number}" ${a.account_number === sel ? "selected" : ""}>${a.account_number} ${esc(a.account_name)}</option>`).join("");
}

function txnFields() {
  return `
    <div class="row2">
      <div class="field"><label>Date</label><input name="date" placeholder="YYYY-MM-DD"></div>
      <div class="field"><label>Currency</label><input name="currency" value="${esc(S.company.finance?.base_currency || "USD")}"></div>
    </div>
    <div class="row2">
      <div class="field"><label>Counterparty</label><input name="counterparty"></div>
      <div class="field"><label>Category</label><input name="category"></div>
    </div>
    <div class="field"><label>Journal lines (debits must equal credits)</label>
      <div class="lines" id="lines"></div>
      <button type="button" class="btn" id="addLine">+ line</button>
      <div class="balance" id="balance"></div></div>
    <div class="field"><label>Notes</label><input name="notes"></div>`;
}

function lineHTML() {
  return `<div class="line"><select class="acct">${accountOptions()}</select>
    <input class="dr" placeholder="debit" inputmode="decimal"><input class="cr" placeholder="credit" inputmode="decimal">
    <button type="button" class="del">×</button></div>`;
}

function wireTxn() {
  const lines = $("#lines");
  const add = () => { lines.insertAdjacentHTML("beforeend", lineHTML()); wire(); };
  const wire = () => {
    lines.querySelectorAll(".del").forEach(b => b.onclick = () => { b.parentElement.remove(); balance(); });
    lines.querySelectorAll("input").forEach(i => i.oninput = balance);
  };
  const balance = () => {
    let dr = 0, cr = 0;
    lines.querySelectorAll(".line").forEach(l => {
      dr += parseFloat($(".dr", l).value) || 0; cr += parseFloat($(".cr", l).value) || 0;
    });
    const el = $("#balance"), ok = dr > 0 && dr === cr && lines.children.length >= 2;
    el.textContent = `debits ${dr} · credits ${cr}${ok ? " · balanced" : " · not balanced"}`;
    el.className = `balance ${ok ? "ok" : "bad"}`;
  };
  $("#addLine").onclick = add;
  add(); add(); balance();
}

function txnPayload(form) {
  const lines = [...$("#lines").querySelectorAll(".line")].map(l => {
    const sel = $(".acct", l);
    return { account_number: sel.value,
      account_name: sel.selectedOptions[0]?.textContent.replace(/^\d+\s+/, "") || "",
      debit: $(".dr", l).value.trim(), credit: $(".cr", l).value.trim() };
  }).filter(l => l.account_number);
  return { date: form.elements.date.value.trim(), currency: form.elements.currency.value.trim(),
    counterparty: form.elements.counterparty.value.trim(), category: form.elements.category.value.trim(),
    notes: form.elements.notes.value.trim(), related_deal_id: "", lines };
}

/* upload into 7. Documents */
function uploadForm() {
  openModal(`
    <h2>Upload document</h2><div class="mono">file → 7. Documents · row → documents.csv</div>
    <form id="upForm">
      <div class="field"><label>File</label><input type="file" name="file" required></div>
      <div class="row2">
        <div class="field"><label>Title</label><input name="title"></div>
        <div class="field"><label>Type</label><input name="type" placeholder="contract, invoice, …"></div>
      </div>
      <div class="field"><label>Related ids</label><input name="related_ids" placeholder="CON-0001;DEA-0002"></div>
      <div class="field"><label>Notes</label><input name="notes"></div>
      ${pillarPicker()}
      <div class="err" id="formErr"></div>
      <div class="actions"><button type="button" class="btn" id="cancelBtn">Cancel</button>
      <button type="submit" class="btn prime">Upload</button></div>
    </form>`);
  $("#cancelBtn").onclick = closeModal;
  $("#upForm").onsubmit = async e => {
    e.preventDefault();
    const form = e.target, file = form.elements.file.files[0];
    if (!file) return;
    const b64 = await new Promise((res, rej) => {
      const rd = new FileReader();
      rd.onload = () => res(rd.result.split(",")[1]); rd.onerror = rej;
      rd.readAsDataURL(file);
    });
    try {
      const out = await api("POST", "/api/upload", {
        filename: file.name, content_base64: b64,
        title: form.elements.title.value.trim(), type: form.elements.type.value.trim(),
        related_ids: form.elements.related_ids.value.trim(), tags: "",
        notes: form.elements.notes.value.trim(), pillars: pickedPillars(form),
      });
      closeModal(); await refresh(); toast(`Saved to ${out.path}`);
    } catch (err) { showErr(err); }
  };
}

/* ————— search ————— */
$("#search").addEventListener("input", e => {
  const q = e.target.value.trim().toLowerCase();
  if (!q) return render();
  const hits = [];
  for (const db of Object.keys(DB_META)) {
    for (const r of rowsFor(db)) {
      const hay = (db === "transactions"
        ? [r._label, r._sub, r.notes, r.pillars]
        : Object.values(r)).join(" ").toLowerCase();
      if (hay.includes(q)) hits.push({ db, r });
    }
  }
  $("#view").innerHTML = `<section class="glass results">
    ${hits.length ? hits.map(h => cardHTML(h.db, h.r)).join("") : `<div class="empty">No matches.</div>`}
  </section>`;
  wireCards($("#view"));
});

/* ————— plumbing ————— */
async function api(method, url, body) {
  const res = await fetch(url, { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const out = await res.json();
  if (!out.ok) throw new Error(out.error || "request failed");
  return out;
}
function openModal(html) { $("#modalBody").innerHTML = html; $("#modal").showModal(); }
function closeModal() { $("#modal").close(); }
function showErr(err) { const el = $("#formErr"); if (el) { el.style.display = "block"; el.textContent = err.message; } }
function toast(msg) {
  const t = $("#toast"); t.textContent = msg; t.hidden = false;
  clearTimeout(t._h); t._h = setTimeout(() => t.hidden = true, 2600);
}
$("#addFab").onclick = () => recordForm();
$("#uploadFab").onclick = uploadForm;
$("#modal").addEventListener("click", e => { if (e.target === $("#modal")) closeModal(); });

/* PWA install + service worker */
let deferredPrompt = null;
window.addEventListener("beforeinstallprompt", e => {
  e.preventDefault(); deferredPrompt = e; $("#installBtn").hidden = false;
});
$("#installBtn").onclick = async () => {
  if (!deferredPrompt) return;
  deferredPrompt.prompt(); await deferredPrompt.userChoice;
  deferredPrompt = null; $("#installBtn").hidden = true;
};
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");

refresh().catch(() => {
  $("#view").innerHTML = `<section class="glass indexPanel"><h2>Offline</h2>
    <p style="font-size:14px;color:var(--ink-dim)">The CRM server isn't reachable. Start it with
    <code>python3 CRM/server.py</code> in the company folder.</p></section>`;
});
