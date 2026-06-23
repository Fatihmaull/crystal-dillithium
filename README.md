# Post-Quantum Cryptography Paper & Campus Proposal Workspace

Repositori ini disusun ke dalam dua kategori utama untuk memisahkan naskah publikasi ilmiah (paper utama) dengan usulan tugas akhir untuk pihak akademis kampus (proposal-kampus).

## Struktur Repositori

```
post-quantum-paper/
├── paper-utama/       # Naskah paper akademis, kode eksperimen, dan script pendukung
└── proposal-kampus/   # Draf proposal tugas akhir berbahasa Indonesia untuk kebutuhan kampus
```

---

## 1. [Paper Utama (paper-utama)](paper-utama/)

Berisi manuskrip ilmiah, eksperimen, dan kode simulasi untuk verifikasi CRYSTALS-Dilithium di platform Solana.

### Menjalankan Eksperimen & Simulasi
Masuk ke direktori `paper-utama` terlebih dahulu:
```powershell
cd paper-utama
.\scripts\run_all.ps1
```
Output:
- `experiments/results/*.csv` — Data hasil benchmark komputasi
- `paper/figures/*.pdf` — Hasil grafik visualisasi data

### Melakukan Kompilasi Paper (LaTeX)
Untuk mengompilasi naskah paper utama (`main.pdf`, `main_journal.pdf`, dsb):
```powershell
cd paper-utama
.\scripts\build_paper.ps1
```
*Catatan: Memerlukan MiKTeX atau TeX Live terinstal di sistem Anda.*

---

## 2. [Proposal Tugas Akhir (proposal-kampus)](proposal-kampus/)

Berisi draf proposal tugas akhir (dalam Bahasa Indonesia) sebagai prasyarat sidang proposal di kampus.

### Melakukan Kompilasi Proposal
Masuk ke direktori `proposal-kampus` terlebih dahulu:
```powershell
cd proposal-kampus
pdflatex proposal
bibtex proposal
pdflatex proposal
pdflatex proposal
```
Perintah di atas akan menghasilkan berkas `proposal.pdf` yang berisi Bab I, II, dan III.

---

## Lisensi
Artifact penelitian akademis untuk penggunaan edukasi dan riset. Hak cipta algoritma dikembalikan pada pihak pengembang masing-masing (NIST PQC, liboqs/pqcrypto-dilithium, ed25519-dalek).
