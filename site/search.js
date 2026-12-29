/* Plain search over guide.json. It only ever shows records that exist; there is no text generation here. */
(() => {
  const norm = s => (s || "").toLocaleLowerCase("tr").replace(/ı/g, "i").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ς/g, "σ");
  const KIND = { ote: /otel|hotel|ξενοδοχ/, res: /restoran|restaurant|εστιατορ|yemek/, tav: /taverna|meyhane|tavern|ταβερν/, kaf: /kafe|cafe|coffee|kahve|καφε/, pla: /plaj|beach|παραλ/, vet: /veteriner|\bvet\b|κτηνιατρ/, bar: /\bbar|μπαρ/, gez: /muze|museum|kale|castle|μουσει|καστρ/ };
  const PLACE = { gir: /girne|kyrenia|κερυν/, lef: /lefkosa|nicosia|λευκωσ/, mag: /magusa|famagusta|αμμοχωστ/, isk: /iskele|trikomo|τρικωμ|karpaz/, guz: /guzelyurt|morphou|μορφ/, lim: /limasol|limassol|λεμεσ/, lar: /larnaka|larnaca|λαρνακ/, baf: /\bbaf|paphos|παφο/, nap: /ayia napa|agia napa|αγια ναπα|protaras|πρωταρα/, tro: /trodos|troodos|τροοδ/ };
  const PET = /evcil|\bpet|kopek|\bdog|σκυλ|κατοικιδ/, WC = /tekerlekli|engelli|wheelchair|αμαξιδ|αναπηρ/;
  const first = (m, q) => Object.keys(m).find(k => m[k].test(q));
  function search(rows, text) {
    const q = norm(text), kind = first(KIND, q), place = first(PLACE, q), pet = PET.test(q), wc = WC.test(q);
    const known = kind || place || pet || wc;
    let out = rows.filter(r => (!kind || r[1] === kind) && (!place || r[7] === place) && (!pet || r[8]) && (!wc || r[9]));
    if (!known) { const w = q.trim(); out = w.length < 3 ? [] : rows.filter(r => norm(r.slice(4, 7).join(" ")).includes(w)); }
    return out.slice(0, 8);
  }
  if (typeof module !== "undefined") { module.exports = { search }; return; }
  let rows; const box = document.getElementById("r");
  document.getElementById("f").addEventListener("submit", async ev => {
    ev.preventDefault();
    try { rows ||= await (await fetch("../guide.json")).json(); } catch { rows = null; }
    const hit = rows ? search(rows, document.getElementById("q").value) : [];
    box.replaceChildren(...(hit.length ? hit.map(r => {
      const p = document.createElement("p"), a = document.createElement("a");
      a.textContent = r[{ tr: 4, en: 5, el: 6 }[W.l]] || r[4]; a.href = r[10] || `https://www.openstreetmap.org/${{ n: "node", w: "way", r: "relation" }[r[0][0]]}/${r[0].slice(1)}`; p.append(a); return p;
    }) : [Object.assign(document.createElement("p"), { textContent: W.none })]));
  });
})();
