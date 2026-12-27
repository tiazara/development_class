const T = "#257DE0", M = "#B6D5F8", S = "#7DB3F0";
const HURUF = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const e = (s) => String(s).replace(/[&<>"']/g, (c) => HURUF[c]);
const persen = (v, n) => {
  const p = n ? (100 * v) / n : 0;
  return p > 0 && p < 1 ? "<1%" : p > 99 && p < 100 ? ">99%" : Math.floor(p + 0.5) + "%";
};
const maks = (d) => Math.max(0, ...d.map((x) => x[1]));

const gaya = (k, nama, v) => {
  if (k.pilih) return { warna: k.pilih === nama ? T : M, pudar: k.pilih !== nama };
  const atas = k.puncak ? k.puncak.includes(nama) : v === maks(k.data);
  return { warna: atas ? T : M, pudar: false };
};
const klik = (k, nama, v) =>
  `data-dim="${k.dim}" data-n="${e(nama)}" aria-pressed="${k.pilih === nama}" title="${e(nama)}: ${v} orang. Klik untuk memfilter"`;

const batang = (k, total) => {
  const m = maks(k.data);
  return k.data.map(([a, v]) => {
    const g = gaya(k, a, v);
    return `<button class="b ${g.pudar ? "pudar" : ""}" style="--w:${k.lebar}px" ${klik(k, a, v)}><span>${e(a)}</span><div>` +
      `<i style="width:calc((100% - 76px)*${v / m});background:${g.warna}"></i><em><b>${v}</b> (${e(persen(v, total))})</em></div></button>`;
  }).join("");
};
const gulir = (k, isi) => `<div class="gulir" data-gulir="${k.dim}">${isi}</div>`;

const gambar = {
  batang: (k) => k.gulir
    ? (k.data.length > 6 ? `<div class="kecil awal">${k.data.length} ${e(k.gulir)}, geser ke bawah</div>` : "") + gulir(k, batang(k, k.total))
    : (k.catatan ? `<div class="kecil awal">${e(k.catatan)}</div>` : "") + `<div>${batang(k, k.total)}</div>`,

  kolom: (k) => {
    const m = maks(k.data);
    return `<div class="kol" style="--g:6px">` + k.data.map(([a, v]) => {
      const g = gaya(k, a, v);
      return `<button class="${g.pudar ? "pudar" : ""}" ${klik(k, a, v)}><div class="p"><b>${v}</b>` +
        (k.persen ? `<small>${e(persen(v, k.total))}</small>` : "") +
        `<i style="height:${(v / m) * (k.persen ? 66 : 82)}%;background:${g.warna}"></i></div><div class="x">${e(a)}</div></button>`;
    }).join("") + "</div>";
  },

  garis: (k) => {
    const m = maks(k.data), n = k.data.length, tunggal = k.data.filter((x) => x[1] === m).length === 1;
    const x = (i) => (100 * (i + 0.5)) / n, y = (v) => 100 - (82 * v) / m;
    const titik = k.data.map(([, v], i) => `${x(i).toFixed(2)},${y(v).toFixed(2)}`).join(" ");
    return `<div class="garis"><div class="pita5" style="width:${500 / n}%"></div>` +
      `<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon points="${x(0)},100 ${titik} ${x(n - 1)},100" fill="${T}" opacity=".1"/>` +
      `<polyline points="${titik}" fill="none" stroke="${T}" stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>` +
      `<div class="kol" style="--g:0px">` + k.data.map(([a, v], i) => {
        const tampil = k.pilih ? k.pilih === a : v === m && tunggal;
        return `<button class="${tampil ? "tampil" : ""}" ${klik(k, a, v)}><div class="p"><u style="bottom:${(82 * v) / m}%"><b>${v}</b></u></div>` +
          `<div class="x">${k.tanda.includes(a) ? e(a) : ""}</div></button>`;
      }).join("") + `</div></div><div class="leg kc"><span><i style="background:#DCE9F9"></i>Lima hari terakhir, 16–20 Juli</span></div>`;
  },

  donat: (k) => {
    const c = 2 * Math.PI * 40, celah = k.data.length > 1 ? 1.5 : 0;
    const utama = k.data.find((x) => x[0] === k.pilih) || k.data[0];
    let mulai = 0;
    const warna = (a) => (k.data[0][0] === a) === (!k.pilih || k.pilih === k.data[0][0]) ? T : M;
    const busur = k.data.map(([a, v]) => {
      const p = (c * v) / k.total;
      const s = `<circle cx="55" cy="55" r="40" stroke="${warna(a)}" stroke-dasharray="${Math.max(p - celah, 0)} ${c}" stroke-dashoffset="${-mulai}" data-dim="jk" data-n="${e(a)}"/>`;
      mulai += p;
      return s;
    }).join("");
    return `<div class="donat"><svg viewBox="0 0 110 110" aria-hidden="true"><g fill="none" stroke-width="20" transform="rotate(-90 55 55)">${busur}</g>` +
      `<text x="55" y="57" text-anchor="middle" font-size="17" font-weight="600" fill="#0A3C71">${e(persen(utama[1], k.total))}</text>` +
      `<text x="55" y="68" text-anchor="middle" font-size="8.5" fill="#51647D">${e(utama[0])}</text></svg>` +
      `<div class="leg">` + k.data.map(([a, v]) => `<button ${klik(k, a, v)}><i style="background:${warna(a)}"></i>${e(a)}: <b>${v}</b> (${e(persen(v, k.total))})</button>`).join("") + "</div></div>";
  },

  asal: (k) => {
    const luar = k.total - k.ugm;
    const pilihLuar = k.pilih && k.pilih !== "UGM";
    const bagian = [["UGM", k.ugm, T], ["Luar UGM", luar, M]].filter((x) => x[1]);
    const redup = (a) => (k.pilih && (a === "UGM") === !!pilihLuar ? "pudar" : "");
    const rinci = { ...k, pilih: pilihLuar && k.pilih !== "Luar UGM" ? k.pilih : null };
    return `<div class="pita">` + bagian.map(([a, v, w]) => `<button class="${redup(a)}" style="flex:${v};background:${w}" aria-label="${a}: ${v} orang" ${klik(k, a, v)}></button>`).join("") +
      `</div><div class="leg">` + bagian.map(([a, v, w]) => `<button class="${redup(a)}" ${klik(k, a, v)}><i style="background:${w}"></i>${a}: ${v}</button>`).join("") + "</div>" +
      (luar ? `<div class="kecil">Rincian luar UGM${k.data.length > 3 ? ", geser ke bawah" : ""}</div>` + gulir(k, batang({ ...rinci, lebar: k.lebar }, luar)) : "");
  },
};

const kartu = (k, id) =>
  `<section class="k"><div class="kh"><h2>${e(k.judul)}</h2><button class="t" data-temuan="${id}" aria-label="Temuan: ${e(k.judul)}">Temuan</button></div>` +
  `<div class="isi">${k.total ? gambar[k.jenis](k) : '<div class="kosong">Tidak ada data untuk pilihan ini</div>'}</div></section>`;

export default function (component) {
  const { data, parentElement, setTriggerValue } = component;
  const papan = parentElement.querySelector(".papan");
  const kotak = parentElement.querySelector("dialog");

  const posisi = {};
  papan.querySelectorAll("[data-gulir]").forEach((g) => (posisi[g.dataset.gulir] = g.scrollTop));
  const aktif = parentElement.activeElement;
  const fokus = aktif && aktif.dataset && aktif.dataset.n ? [aktif.dataset.dim, aktif.dataset.n] : null;

  papan.innerHTML =
    `<div class="kpi">${data.kpi.map(([b, s]) => `<div><b>${e(b)}</b><span>${e(s)}</span></div>`).join("")}</div>` +
    data.baris.map((r, i) => `<div class="r" style="--kolom:${r.kolom}">${r.kartu.map((k, j) => kartu(k, `${i}-${j}`)).join("")}</div>`).join("");

  papan.querySelectorAll("[data-gulir]").forEach((g) => (g.scrollTop = posisi[g.dataset.gulir] || 0));
  if (fokus) {
    const sama = [...papan.querySelectorAll("button[data-n]")].find((b) => b.dataset.dim === fokus[0] && b.dataset.n === fokus[1]);
    if (sama) sama.focus({ preventScroll: true });
  }

  papan.onclick = (ev) => {
    const t = ev.target.closest("[data-temuan]");
    if (t) {
      const [i, j] = t.dataset.temuan.split("-");
      const k = data.baris[i].kartu[j];
      kotak.querySelector("h3").textContent = k.inti;
      kotak.querySelector("p").textContent = k.temuan;
      kotak.showModal();
      return;
    }
    const b = ev.target.closest("[data-n]");
    if (b) setTriggerValue("klik", { dim: b.dataset.dim, nilai: b.dataset.n });
  };
  kotak.onclick = (ev) => { if (ev.target === kotak || ev.target.closest("button")) kotak.close(); };
}
