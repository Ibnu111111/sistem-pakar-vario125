/**
 * Sistem Pakar Diagnosis Honda Vario 125 eSP (PGM-FI)
 * Frontend Application Script
 */

// State Aplikasi
let appState = {
  kb: null,
  selectedSymptoms: {}, // { "G01": 0.8, ... }
  inputMode: 'pakar', // 'pakar' atau 'cepat'
  lastResult: null
};

// Skala CF standar
const CF_OPTIONS = [
  { label: 'Tidak Ada (0.0)', value: 0.0 },
  { label: 'Mungkin (0.4)', value: 0.4 },
  { label: 'Cukup Yakin (0.6)', value: 0.6 },
  { label: 'Hampir Pasti (0.8)', value: 0.8 },
  { label: 'Pasti (1.0)', value: 1.0 }
];

// Inisialisasi
document.addEventListener('DOMContentLoaded', async () => {
  setupTabs();
  await loadKnowledgeBase();
  renderSymptoms();
  renderScenarios();
  renderKnowledgeBaseTables();
  setupEventListeners();
});

// Setup Tab Navigasi
function setupTabs() {
  const tabs = document.querySelectorAll('.tab-btn');
  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const targetId = tab.dataset.tab;
      switchTab(targetId);
    });
  });
}

function switchTab(tabId) {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.tab === tabId);
  });
  document.querySelectorAll('.tab-content').forEach(content => {
    content.classList.toggle('active', content.id === `tab-${tabId}`);
  });
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Muat Basis Pengetahuan dari Server atau Fallback Lokal
async function loadKnowledgeBase() {
  try {
    const res = await fetch('/api/kb');
    if (res.ok) {
      appState.kb = await res.json();
      console.log('Basis pengetahuan dimuat dari server API');
    } else {
      throw new Error('Gagal memuat dari API');
    }
  } catch (err) {
    console.warn('Menggunakan basis pengetahuan offline terbenam (window.EMBEDDED_KB)', err);
    if (window.EMBEDDED_KB) {
      appState.kb = {
        meta: window.EMBEDDED_KB._meta || {},
        sumber: window.EMBEDDED_KB.sumber || {},
        gejala: window.EMBEDDED_KB.gejala || [],
        fakta_antara: window.EMBEDDED_KB.fakta_antara || [],
        kesimpulan: window.EMBEDDED_KB.kesimpulan || [],
        aturan: window.EMBEDDED_KB.aturan || []
      };
    }
  }
}

// Render Gejala di Formulir Konsultasi
function renderSymptoms(filterText = '') {
  const container = document.getElementById('symptoms-container');
  if (!container || !appState.kb) return;

  const filterLower = filterText.toLowerCase();
  const symptoms = appState.kb.gejala.filter(g => 
    g.nama.toLowerCase().includes(filterLower) || g.kode.toLowerCase().includes(filterLower)
  );

  if (symptoms.length === 0) {
    container.innerHTML = `
      <div style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--text-muted);">
        <p>Tidak ada gejala yang cocok dengan kata kunci "<strong>${filterText}</strong>".</p>
      </div>`;
    return;
  }

  container.innerHTML = symptoms.map(g => {
    const cfVal = appState.selectedSymptoms[g.kode] || 0.0;
    const isSelected = cfVal > 0.0;

    return `
      <div class="symptom-card ${isSelected ? 'selected' : ''}" id="card-${g.kode}">
        <div class="symptom-header">
          <span class="symptom-code">${g.kode}</span>
          <label class="symptom-title" for="chk-${g.kode}" onclick="handleSymptomToggle('${g.kode}')">
            ${g.nama}
          </label>
        </div>
        
        <div class="symptom-footer">
          ${appState.inputMode === 'pakar' ? `
            <div class="cf-pill-group">
              ${CF_OPTIONS.map(opt => `
                <button type="button" 
                  class="cf-pill ${Math.abs(cfVal - opt.value) < 0.01 ? 'active' : ''}" 
                  onclick="setSymptomCF('${g.kode}', ${opt.value})">
                  ${opt.value === 0.0 ? 'Tidak' : opt.value.toFixed(1)}
                </button>
              `).join('')}
            </div>
            <div style="font-size: 0.72rem; color: var(--text-muted); margin-top: 4px; text-align: right;">
              Keyakinan: <strong>${getCFLabel(cfVal)}</strong>
            </div>
          ` : `
            <label style="display: flex; align-items: center; gap: 8px; cursor: pointer; font-size: 0.85rem; font-weight: 600;">
              <input type="checkbox" id="chk-${g.kode}" 
                ${isSelected ? 'checked' : ''} 
                onchange="handleCheckboxChange('${g.kode}', this.checked)"
                style="width: 18px; height: 18px; accent-color: var(--primary);">
              ${isSelected ? '<span style="color: var(--primary);">Dialami (CF 0.8)</span>' : '<span style="color: var(--text-muted);">Tidak dialami</span>'}
            </label>
          `}
        </div>
      </div>
    `;
  }).join('');

  updateSelectionSummary();
}

// Label Nilai CF
function getCFLabel(val) {
  if (val >= 1.0) return 'Pasti (1.0)';
  if (val >= 0.8) return 'Hampir Pasti (0.8)';
  if (val >= 0.6) return 'Cukup Yakin (0.6)';
  if (val >= 0.4) return 'Mungkin (0.4)';
  return 'Tidak Ada / Netral (0.0)';
}

// Handler Pilihan Gejala
function setSymptomCF(kode, cfValue) {
  if (cfValue > 0.0) {
    appState.selectedSymptoms[kode] = cfValue;
  } else {
    delete appState.selectedSymptoms[kode];
  }
  renderSymptoms(document.getElementById('search-symptoms')?.value || '');
}

function handleSymptomToggle(kode) {
  if (appState.inputMode === 'cepat') {
    const current = appState.selectedSymptoms[kode] || 0.0;
    if (current > 0.0) {
      delete appState.selectedSymptoms[kode];
    } else {
      appState.selectedSymptoms[kode] = 0.8;
    }
    renderSymptoms(document.getElementById('search-symptoms')?.value || '');
  }
}

function handleCheckboxChange(kode, isChecked) {
  if (isChecked) {
    appState.selectedSymptoms[kode] = 0.8;
  } else {
    delete appState.selectedSymptoms[kode];
  }
  renderSymptoms(document.getElementById('search-symptoms')?.value || '');
}

// Update Ringkasan Gejala Terpilih
function updateSelectionSummary() {
  const count = Object.keys(appState.selectedSymptoms).length;
  const countEl = document.getElementById('selected-count');
  if (countEl) {
    countEl.textContent = `${count} Gejala Terpilih`;
  }
  const btnDiagnose = document.getElementById('btn-diagnose');
  if (btnDiagnose) {
    btnDiagnose.disabled = count === 0;
    btnDiagnose.style.opacity = count === 0 ? '0.5' : '1.0';
  }
}

// Render Tombol Skenario Cepat
function renderScenarios() {
  const scenarios = {
    'Skenario A': {
      label: 'Skenario A: Masalah Injektor',
      desc: 'Brebet, tarikan berat, boros bensin, asap hitam',
      gejala: { 'G03': 0.8, 'G04': 0.8, 'G06': 0.8, 'G08': 0.6 }
    },
    'Skenario B': {
      label: 'Skenario B: Masalah Sensor/ECM',
      desc: 'Lampu MIL menyala, langsam tidak stabil, brebet',
      gejala: { 'G09': 1.0, 'G05': 0.8, 'G03': 0.6, 'G06': 0.6, 'G08': 0.6 }
    },
    'Skenario C': {
      label: 'Skenario C: Masalah Aki/Kelistrikan',
      desc: 'Sulit distarter, lampu redup, dinamo starter lemah',
      gejala: { 'G01': 0.8, 'G12': 0.8, 'G15': 0.6 }
    },
    'Skenario D': {
      label: 'Skenario D: Masalah Pendingin/Overheat',
      desc: 'Indikator suhu menyala/panas berlebih, tarikan gas berat',
      gejala: { 'G13': 0.8, 'G04': 0.8 }
    },
    'Skenario E': {
      label: 'Skenario E: Pompa Bensin/Fuel Pump',
      desc: 'Dengung dari tangki bensin, sulit distarter',
      gejala: { 'G11': 0.8, 'G01': 0.8 }
    }
  };

  const container = document.getElementById('scenario-buttons-container');
  if (!container) return;

  container.innerHTML = Object.entries(scenarios).map(([key, sc]) => `
    <button type="button" class="scenario-btn" onclick="applyScenario(${JSON.stringify(sc.gejala).replace(/"/g, '&quot;')}, '${sc.label}')" title="${sc.desc}">
      ${sc.label}
    </button>
  `).join('');

  // Juga render di tab skenario pengujian
  const testList = document.getElementById('scenarios-test-list');
  if (testList) {
    testList.innerHTML = Object.entries(scenarios).map(([key, sc]) => `
      <div class="card" style="margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
          <h4 style="font-size: 1.05rem; font-weight: 700; color: var(--secondary);">${sc.label}</h4>
          <button class="btn btn-primary" style="padding: 6px 14px; font-size: 0.85rem;" 
            onclick="applyScenarioAndDiagnose(${JSON.stringify(sc.gejala).replace(/"/g, '&quot;')})">
            Uji Skenario Ini &raquo;
          </button>
        </div>
        <p style="color: var(--text-muted); font-size: 0.9rem; margin-bottom: 10px;">${sc.desc}</p>
        <div style="display: flex; gap: 8px; flex-wrap: wrap;">
          ${Object.entries(sc.gejala).map(([code, cf]) => `
            <span class="badge" style="background: #e2e8f0; color: #1e293b;">${code} (CF: ${cf})</span>
          `).join('')}
        </div>
      </div>
    `).join('');
  }
}

// Terapkan Skenario
function applyScenario(symptomsObj, label) {
  appState.selectedSymptoms = { ...symptomsObj };
  renderSymptoms(document.getElementById('search-symptoms')?.value || '');
  const searchEl = document.getElementById('search-symptoms');
  if (searchEl) searchEl.value = '';
}

function applyScenarioAndDiagnose(symptomsObj) {
  appState.selectedSymptoms = { ...symptomsObj };
  renderSymptoms();
  executeDiagnosis();
}

// Reset Pilihan
function resetSymptoms() {
  appState.selectedSymptoms = {};
  const searchEl = document.getElementById('search-symptoms');
  if (searchEl) searchEl.value = '';
  renderSymptoms();
}

// Setup Event Listeners
function setupEventListeners() {
  // Pencarian
  const searchInput = document.getElementById('search-symptoms');
  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      renderSymptoms(e.target.value);
    });
  }

  // Toggle Mode Input (Pakar / Cepat)
  const btnModePakar = document.getElementById('mode-pakar');
  const btnModeCepat = document.getElementById('mode-cepat');
  if (btnModePakar && btnModeCepat) {
    btnModePakar.addEventListener('click', () => {
      appState.inputMode = 'pakar';
      btnModePakar.classList.add('active');
      btnModeCepat.classList.remove('active');
      renderSymptoms(searchInput?.value || '');
    });
    btnModeCepat.addEventListener('click', () => {
      appState.inputMode = 'cepat';
      btnModeCepat.classList.add('active');
      btnModePakar.classList.remove('active');
      renderSymptoms(searchInput?.value || '');
    });
  }

  // Tombol Reset
  const btnReset = document.getElementById('btn-reset');
  if (btnReset) {
    btnReset.addEventListener('click', resetSymptoms);
  }

  // Tombol Mulai Diagnosa
  const btnDiagnose = document.getElementById('btn-diagnose');
  if (btnDiagnose) {
    btnDiagnose.addEventListener('click', executeDiagnosis);
  }

  // Tombol Cetak
  const btnPrint = document.getElementById('btn-print');
  if (btnPrint) {
    btnPrint.addEventListener('click', () => {
      window.print();
    });
  }
}

// Eksekusi Diagnosis (via API atau Mesin Inferensi Klien)
async function executeDiagnosis() {
  if (Object.keys(appState.selectedSymptoms).length === 0) {
    alert('Silakan pilih minimal satu gejala terlebih dahulu.');
    return;
  }

  let result = null;

  // Coba panggil REST API backend
  try {
    const res = await fetch('/api/diagnose', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ symptoms: appState.selectedSymptoms })
    });
    if (res.ok) {
      result = await res.json();
    } else {
      throw new Error('API server returned error');
    }
  } catch (err) {
    console.warn('Gagal memanggil API server, menjalankan mesin inferensi lokal (fallback):', err);
    result = runLocalInference(appState.kb, appState.selectedSymptoms);
  }

  appState.lastResult = result;
  renderDiagnosisResults(result);
  switchTab('hasil');
}

// Mesin Inferensi Forward Chaining + CF Lokal (Fallback jika offline/standalone)
function runLocalInference(kb, inputCF) {
  const fakta = {};
  for (const [k, v] of Object.entries(inputCF)) {
    if (v > 0) fakta[k] = parseFloat(v);
  }

  const aturan = kb.aturan || [];
  const jejak = [];
  const aktif = {};
  let berubah = true;
  let iterasi = 0;
  const riwayatIterasi = [];

  while (berubah) {
    berubah = false;
    iterasi++;
    const perTarget = {};
    const aturanTerpicuIterasi = [];

    for (const r of aturan) {
      const allPremisMet = r.jika.every(p => fakta[p] !== undefined && fakta[p] > 0);
      if (allPremisMet) {
        const cfPremis = Math.min(...r.jika.map(p => fakta[p]));
        const cfR = cfPremis * (r.cf_pakar || 0.0);
        if (!perTarget[r.maka]) perTarget[r.maka] = [];
        perTarget[r.maka].push({ id: r.id, cf: cfR, premis: r.jika, cfPremis });
        aktif[r.id] = { id: r.id, cfR, cfPremis, premis: r.jika, maka: r.maka };
        aturanTerpicuIterasi.push(r.id);
      }
    }

    const kombinasiLangkah = {};
    for (const [target, daftar] of Object.entries(perTarget)) {
      let gab = 0.0;
      const langkah = [];
      daftar.forEach((item, idx) => {
        const cf = item.cf;
        if (idx === 0) {
          gab = cf;
          langkah.push({ tahap: 1, aturan: item.id, cf_input: cf, cf_gabung: gab, rumus: `CF_awal = ${cf.toFixed(4)}` });
        } else {
          const cfLama = gab;
          gab = cfLama + cf * (1.0 - cfLama);
          langkah.push({
            tahap: idx + 1, aturan: item.id, cf_input: cf, cf_sebelum: cfLama, cf_gabung: gab,
            rumus: `${cfLama.toFixed(4)} + ${cf.toFixed(4)} x (1 - ${cfLama.toFixed(4)}) = ${gab.toFixed(4)}`
          });
        }
      });
      kombinasiLangkah[target] = langkah;

      if (Math.abs((fakta[target] || 0.0) - gab) > 1e-12) {
        fakta[target] = gab;
        berubah = true;
      }
    }

    riwayatIterasi.push({ iterasi, aturan_terpicu: aturanTerpicuIterasi, kombinasi: kombinasiLangkah });
  }

  for (const [rid, info] of Object.entries(aktif)) {
    const r = aturan.find(x => x.id === rid);
    if (r) {
      jejak.push({
        id: rid,
        jika: r.jika,
        jika_nama: r.jika.map(p => getItemName(p, kb)),
        maka: r.maka,
        maka_nama: getItemName(r.maka, kb),
        cf_pakar: r.cf_pakar,
        cf_premis: parseFloat(info.cfPremis.toFixed(4)),
        cf_hasil: parseFloat(info.cfR.toFixed(4)),
        dasar: r.dasar || '',
        status: r.status || ''
      });
    }
  }

  // Kesimpulan
  const kesimpulanMap = {};
  (kb.kesimpulan || []).forEach(k => kesimpulanMap[k.kode] = k);

  const hasilKesimpulan = [];
  for (const [kCode, kObj] of Object.entries(kesimpulanMap)) {
    const cfVal = fakta[kCode] || 0.0;
    if (cfVal > 0.0) {
      const pct = parseFloat((cfVal * 100.0).toFixed(2));
      const { label, badge } = getConfidenceBadge(cfVal);
      const aturanPendukung = jejak.filter(j => j.maka === kCode);
      hasilKesimpulan.push({
        kode: kCode,
        nama: kObj.nama,
        cf: parseFloat(cfVal.toFixed(4)),
        persentase: pct,
        label_keyakinan: label,
        badge_keyakinan: badge,
        saran: kObj.saran || '',
        komponen_katalog: kObj.komponen_katalog || '',
        aturan_pendukung: aturanPendukung
      });
    }
  }
  hasilKesimpulan.sort((a, b) => b.cf - a.cf);

  // Fakta Antara
  const faktaAntaraMap = {};
  (kb.fakta_antara || []).forEach(f => faktaAntaraMap[f.kode] = f);

  const hasilFaktaAntara = [];
  for (const [fCode, fObj] of Object.entries(faktaAntaraMap)) {
    const cfVal = fakta[fCode] || 0.0;
    if (cfVal > 0.0) {
      const aturanPendukung = jejak.filter(j => j.maka === fCode);
      hasilFaktaAntara.push({
        kode: fCode,
        nama: fObj.nama,
        cf: parseFloat(cfVal.toFixed(4)),
        persentase: parseFloat((cfVal * 100.0).toFixed(2)),
        aturan_pendukung: aturanPendukung
      });
    }
  }
  hasilFaktaAntara.sort((a, b) => b.cf - a.cf);

  const gejalaTerpilih = [];
  const gejalaMap = {};
  (kb.gejala || []).forEach(g => gejalaMap[g.kode] = g);
  for (const [gCode, cfVal] of Object.entries(inputCF)) {
    if (cfVal > 0 && gejalaMap[gCode]) {
      gejalaTerpilih.push({
        kode: gCode,
        nama: gejalaMap[gCode].nama,
        cf_pengguna: cfVal
      });
    }
  }

  return {
    kesimpulan: hasilKesimpulan,
    diagnosa_utama: hasilKesimpulan.length > 0 ? hasilKesimpulan[0] : null,
    fakta_antara: hasilFaktaAntara,
    jejak_aturan: jejak,
    gejala_terpilih: gejalaTerpilih,
    riwayat_iterasi: riwayatIterasi,
    total_iterasi: iterasi,
    sukses: hasilKesimpulan.length > 0
  };
}

function getItemName(code, kb) {
  if (code.startsWith('G')) {
    const g = (kb.gejala || []).find(x => x.kode === code);
    return g ? `[${code}] ${g.nama}` : code;
  }
  if (code.startsWith('F')) {
    const f = (kb.fakta_antara || []).find(x => x.kode === code);
    return f ? `[${code}] ${f.nama}` : code;
  }
  if (code.startsWith('K')) {
    const k = (kb.kesimpulan || []).find(x => x.kode === code);
    return k ? `[${code}] ${k.nama}` : code;
  }
  return code;
}

function getConfidenceBadge(cf) {
  const pct = cf * 100.0;
  if (pct >= 80.0) return { label: 'Sangat Yakin', badge: 'success' };
  if (pct >= 60.0) return { label: 'Yakin', badge: 'primary' };
  if (pct >= 40.0) return { label: 'Cukup Yakin', badge: 'warning' };
  if (pct >= 20.0) return { label: 'Sedikit Yakin', badge: 'secondary' };
  return { label: 'Kemungkinan Rendah', badge: 'danger' };
}

// Render Hasil Diagnosis ke Tampilan
function renderDiagnosisResults(result) {
  const container = document.getElementById('results-content');
  if (!container) return;

  if (!result || !result.sukses || !result.diagnosa_utama) {
    container.innerHTML = `
      <div class="card" style="text-align: center; padding: 48px 24px;">
        <h3 style="font-size: 1.3rem; font-weight: 700; color: var(--secondary); margin-bottom: 8px;">
          Tidak Ditemukan Kesimpulan yang Cocok
        </h3>
        <p style="color: var(--text-muted); max-width: 560px; margin: 0 auto 24px; line-height: 1.6;">
          Kombinasi gejala yang Anda masukkan belum memicu satupun aturan diagnosis dalam basis pengetahuan.
          Cobalah untuk meninjau kembali gejala yang dirasakan pada motor Anda.
        </p>
        <button class="btn btn-primary" onclick="switchTab('konsultasi')">
          &laquo; Kembali ke Konsultasi
        </button>
      </div>
    `;
    return;
  }

  const utama = result.diagnosa_utama;
  // Status asal-usul aturan pendukung (diambil dari data aturan, bukan teks tetap)
  const jumlahUsulan = utama.aturan_pendukung.filter((a) => a.status === 'usulan_perlu_verifikasi').length;
  const statusAturanPendukung = jumlahUsulan === 0
    ? 'seluruh aturan pendukung memiliki sumber'
    : `${jumlahUsulan} dari ${utama.aturan_pendukung.length} aturan pendukung masih usulan (belum diverifikasi pakar)`;
  const alternatif = result.kesimpulan.slice(1);

  const dateStr = new Date().toLocaleDateString('id-ID', {
    weekday: 'long', year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit'
  });

  container.innerHTML = `
    <!-- Laporan Header Cetak (Hanya tampil saat print) -->
    <div class="print-header" style="display: none; border-bottom: 2px solid #000; padding-bottom: 12px; margin-bottom: 20px;">
      <h2 style="font-size: 18pt; font-weight: bold; margin: 0;">LEMBAR LAPORAN DIAGNOSIS SISTEM PAKAR</h2>
      <p style="font-size: 11pt; margin: 2px 0 0;">Honda Vario 125 eSP PGM-FI (Model K60) | Metode Forward Chaining & Certainty Factor</p>
      <div style="margin-top: 10px; font-size: 10pt;">
        <div><strong>Waktu Diagnosis:</strong> ${dateStr}</div>
      </div>
    </div>

    <!-- Hero Card Diagnosa Utama -->
    <div class="result-hero">
      <div class="hero-header">
        <div>
          <div class="hero-title-prefix">HASIL DIAGNOSA UTAMA (${utama.kode})</div>
          <div class="hero-diagnosis-name">${utama.nama}</div>
        </div>
        <div>
          <div class="hero-cf-badge">${utama.persentase}%</div>
          <div class="hero-cf-label">Tingkat Keyakinan: <strong>${utama.label_keyakinan}</strong></div>
        </div>
      </div>

      <div class="progress-bar-container">
        <div class="progress-bar-fill" style="width: ${Math.min(100, Math.max(5, utama.persentase))}%;"></div>
      </div>

      <div style="display: flex; gap: 12px; font-size: 0.82rem; color: #cbd5e1; flex-wrap: wrap;">
        <span>CF Akhir: <strong>${utama.cf.toFixed(4)}</strong></span>
        <span>|</span>
        <span>Aturan Pendukung: <strong>${utama.aturan_pendukung.length} Aturan</strong></span>
        <span>|</span>
        <span>Status Aturan: ${statusAturanPendukung}</span>
      </div>
    </div>

    <!-- Detail Saran & Suku Cadang -->
    <div class="detail-grid">
      <div class="info-box highlight">
        <h4>Rekomendasi Solusi & Penanganan</h4>
        <p>${utama.saran || 'Lakukan pemeriksaan lebih lanjut pada bengkel resmi AHASS sesuai prosedur manual servis.'}</p>
      </div>

      <div class="info-box">
        <h4>Komponen Suku Cadang Terkait (Katalog Honda)</h4>
        <p style="margin-bottom: 6px;">Berdasarkan katalog suku cadang Honda Vario 125 eSP K60:</p>
        <div class="part-tag">${utama.komponen_katalog || 'Komponen terintegrasi atau kabel instalasi kelistrikan (periksa manual).'}</div>
      </div>
    </div>

    <!-- Diagnosa Alternatif / Kemungkinan Lain -->
    ${alternatif.length > 0 ? `
      <div class="card">
        <h3 class="card-title">Kemungkinan Kerusakan Lainnya (${alternatif.length} Terdeteksi)</h3>
        <p style="color: var(--text-muted); font-size: 0.88rem; margin-bottom: 16px;">
          Berdasarkan gejala yang dialami, sistem juga menemukan beberapa indikasi kerusakan lain dengan persentase kepastian berikut:
        </p>
        <div style="display: flex; flex-direction: column; gap: 12px;">
          ${alternatif.map(alt => `
            <div style="border: 1px solid var(--border); border-radius: 8px; padding: 14px; background: #fafafa;">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <div style="font-weight: 700; color: var(--secondary); font-size: 0.95rem;">
                  <span class="badge" style="background: var(--secondary); color: white; margin-right: 6px;">${alt.kode}</span>
                  ${alt.nama}
                </div>
                <div style="font-weight: 800; font-size: 1.1rem; color: var(--secondary);">
                  ${alt.persentase}% <span style="font-size: 0.75rem; font-weight: normal; color: var(--text-muted);">(${alt.label_keyakinan})</span>
                </div>
              </div>
              <div class="progress-bar-container" style="height: 6px; margin: 4px 0 10px; background: #e2e8f0;">
                <div class="progress-bar-fill" style="width: ${alt.persentase}%;"></div>
              </div>
              <div style="font-size: 0.82rem; color: #475569;">
                <strong>Saran:</strong> ${alt.saran}
              </div>
            </div>
          `).join('')}
        </div>
      </div>
    ` : ''}

    <!-- Gejala Terpilih Pengguna -->
    <div class="card">
      <h3 class="card-title">Gejala yang Dinyatakan Pengguna (${result.gejala_terpilih.length} Gejala)</h3>
      <table class="data-table">
        <thead>
          <tr>
            <th style="width: 80px;">Kode</th>
            <th>Nama Gejala</th>
            <th style="width: 140px;">Nilai CF Pengguna</th>
            <th style="width: 140px;">Tingkat Keyakinan</th>
          </tr>
        </thead>
        <tbody>
          ${result.gejala_terpilih.map(g => `
            <tr>
              <td><strong>${g.kode}</strong></td>
              <td>${g.nama}</td>
              <td><code>${g.cf_pengguna.toFixed(2)}</code></td>
              <td><span class="badge" style="background: #e2e8f0; color: #1e293b;">${getCFLabel(g.cf_pengguna)}</span></td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>

    <!-- Explanation Facility (Transparansi Sistem Pakar) -->
    <div class="card">
      <h3 class="card-title">Transparansi Sistem Pakar (Explanation Facility)</h3>
      <p style="color: var(--text-muted); font-size: 0.88rem; margin-bottom: 16px;">
        Berikut adalah penjabaran langkah demi langkah proses penalaran (Forward Chaining) dan perhitungan Certainty Factor hingga menghasilkan kesimpulan:
      </p>

      <!-- Accordion 1: Fakta Antara -->
      <div class="accordion open" onclick="toggleAccordion(this)">
        <div class="accordion-header">
          <span>1. Fakta Perantara yang Berhasil Disimpulkan (${result.fakta_antara.length} Fakta)</span>
          <span class="acc-icon">+/-</span>
        </div>
        <div class="accordion-body">
          ${result.fakta_antara.length > 0 ? `
            <table class="data-table">
              <thead>
                <tr>
                  <th style="width: 80px;">Kode</th>
                  <th>Nama Fakta Perantara</th>
                  <th style="width: 120px;">CF Terbentuk</th>
                  <th>Aturan Pemicu</th>
                </tr>
              </thead>
              <tbody>
                ${result.fakta_antara.map(f => `
                  <tr>
                    <td><strong>${f.kode}</strong></td>
                    <td>${f.nama}</td>
                    <td><code>${f.cf.toFixed(4)} (${f.persentase}%)</code></td>
                    <td>${f.aturan_pendukung.map(a => `<span class="badge" style="background: #f1f5f9; color: #334155; margin-right: 4px;">${a.id}</span>`).join('')}</td>
                  </tr>
                `).join('')}
              </tbody>
            </table>
          ` : '<p style="color: var(--text-muted);">Tidak ada fakta antara yang terbentuk.</p>'}
        </div>
      </div>

      <!-- Accordion 2: Jejak Aturan Aktif -->
      <div class="accordion open" onclick="toggleAccordion(this)">
        <div class="accordion-header">
          <span>2. Jejak Aturan yang Terpicu (${result.jejak_aturan.length} Aturan Aktif)</span>
          <span class="acc-icon">+/-</span>
        </div>
        <div class="accordion-body">
          <table class="data-table">
            <thead>
              <tr>
                <th style="width: 70px;">ID</th>
                <th>Premis (JIKA)</th>
                <th style="width: 100px;">CF Premis</th>
                <th style="width: 90px;">CF Pakar</th>
                <th style="width: 90px;">CF Hasil</th>
                <th>Target (MAKA)</th>
              </tr>
            </thead>
            <tbody>
              ${result.jejak_aturan.map(r => `
                <tr>
                  <td><strong>${r.id}</strong></td>
                  <td>
                    <div style="font-size: 0.8rem; color: #475569;">
                      ${r.jika.map(p => `<code>${p}</code>`).join(' <strong>AND</strong> ')}
                    </div>
                  </td>
                  <td><code>${r.cf_premis.toFixed(4)}</code></td>
                  <td><code>${r.cf_pakar.toFixed(2)}</code></td>
                  <td><strong style="color: var(--primary);">${r.cf_hasil.toFixed(4)}</strong></td>
                  <td><span class="badge" style="background: #e2e8f0; color: #1e293b;">${r.maka}</span> ${r.maka_nama}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>

      <!-- Accordion 3: Perhitungan Matematis Kombinasi CF -->
      <div class="accordion" onclick="toggleAccordion(this)">
        <div class="accordion-header">
          <span>3. Rincian Matematis Kombinasi Certainty Factor per Target</span>
          <span class="acc-icon">+/-</span>
        </div>
        <div class="accordion-body">
          <div style="font-size: 0.85rem; line-height: 1.6; color: #334155;">
            <p style="margin-bottom: 8px;">
              <strong>Rumus Kombinasi:</strong><br>
              <code>CF_gabungan = CF1 + CF2 x (1 - CF1)</code> untuk aturan yang mengarah pada kesimpulan yang sama.
            </p>
            ${(result.riwayat_iterasi || []).map(iter => `
              <div style="background: #f8fafc; border: 1px solid var(--border); border-radius: 8px; padding: 12px; margin-bottom: 10px;">
                <h5 style="font-weight: 700; color: var(--secondary); margin-bottom: 6px;">Iterasi Penalaran ke-${iter.iterasi}</h5>
                <ul style="padding-left: 18px; margin: 0;">
                  ${Object.entries(iter.kombinasi || {}).map(([target, langkahs]) => `
                    <li style="margin-bottom: 4px;">
                      Target <strong>${target}</strong>:
                      ${langkahs.map(l => `Tahap ${l.tahap} (${l.aturan}): <code>${l.rumus}</code>`).join(' &rarr; ')}
                    </li>
                  `).join('')}
                </ul>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    </div>

    <!-- Tombol Aksi di Bawah Hasil -->
    <div style="display: flex; gap: 12px; justify-content: flex-end; margin-top: 24px;" class="no-print">
      <button class="btn btn-outline" onclick="switchTab('konsultasi')">
        &laquo; Ubah Gejala
      </button>
      <button class="btn btn-primary" id="btn-print-result" onclick="window.print()">
        Cetak Lembar Hasil (PDF)
      </button>
    </div>
  `;
}

// Toggle Accordion
function toggleAccordion(element) {
  element.classList.toggle('open');
}

// Render Tabel Basis Pengetahuan
function renderKnowledgeBaseTables() {
  if (!appState.kb) return;

  // 1. Gejala
  const tblGejala = document.getElementById('kb-gejala-body');
  if (tblGejala) {
    tblGejala.innerHTML = appState.kb.gejala.map(g => `
      <tr>
        <td><strong>${g.kode}</strong></td>
        <td>${g.nama}</td>
        <td><small style="color: var(--text-muted);">${g.dasar || '-'}</small></td>
      </tr>
    `).join('');
  }

  // 2. Fakta Antara
  const tblAntara = document.getElementById('kb-antara-body');
  if (tblAntara) {
    tblAntara.innerHTML = appState.kb.fakta_antara.map(f => `
      <tr>
        <td><strong>${f.kode}</strong></td>
        <td>${f.nama}</td>
      </tr>
    `).join('');
  }

  // 3. Kesimpulan
  const tblKesimpulan = document.getElementById('kb-kesimpulan-body');
  if (tblKesimpulan) {
    tblKesimpulan.innerHTML = appState.kb.kesimpulan.map(k => `
      <tr>
        <td><strong>${k.kode}</strong></td>
        <td><strong>${k.nama}</strong></td>
        <td style="font-size: 0.85rem;">${k.saran}</td>
        <td style="font-size: 0.8rem; font-family: monospace;">${k.komponen_katalog || '-'}</td>
      </tr>
    `).join('');
  }

  // 4. Aturan
  const tblAturan = document.getElementById('kb-aturan-body');
  if (tblAturan) {
    tblAturan.innerHTML = appState.kb.aturan.map(r => `
      <tr>
        <td><strong>${r.id}</strong></td>
        <td><code>${r.jika.join(' AND ')}</code></td>
        <td><span class="badge" style="background: #e2e8f0; color: #1e293b;">${r.maka}</span></td>
        <td><code>${r.cf_pakar.toFixed(2)}</code></td>
        <td><small style="color: var(--text-muted);">${r.dasar || '-'}</small></td>
      </tr>
    `).join('');
  }
}
