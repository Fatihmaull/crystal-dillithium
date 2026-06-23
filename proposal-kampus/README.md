# Template Proposal Tugas Akhir

Folder ini berisi versi draf proposal tugas akhir (TA) untuk keperluan akademis/kampus Anda. Dokumen ini disesuaikan dengan format standar proposal di Indonesia (berbahasa Indonesia dengan format Bab I, Bab II, dan Bab III).

## Struktur Folder

- `proposal.tex`: File utama dokumen LaTeX. Semua file bab di-include di sini.
- `references.bib`: Berisi entri bibliografi/referensi (BibTeX).
- `sections/`: Folder tempat menulis isi per bab agar lebih rapi:
  - `bab1_pendahuluan.tex`
  - `bab2_tinjauan_pustaka.tex`
  - `bab3_metodologi.tex`

## Cara Melakukan Kompilasi (Build)

Anda dapat melakukan build secara manual menggunakan `pdflatex` dan `bibtex`. 

Jalankan perintah berikut di PowerShell dari folder `proposal-kampus/`:

```powershell
pdflatex proposal
bibtex proposal
pdflatex proposal
pdflatex proposal
```

Hasil kompilasi akan menghasilkan berkas `proposal.pdf`.

## Tips Penulisan

1. **Ubah Halaman Cover/Judul**: Buka `proposal.tex` lalu sesuaikan judul, nama mahasiswa, NIM, nama program studi, fakultas, universitas, dan tahun pada blok `\begin{titlepage} ... \end{titlepage}`.
2. **Tambah Bab Baru**: Jika ingin menambahkan bab baru (misalnya lampiran), Anda bisa membuat file baru di dalam folder `sections/` lalu memasukkannya ke `proposal.tex` menggunakan perintah `\include{sections/nama_file}`.
3. **Sitasi**: Gunakan `\cite{kunci_sitasi}` di dalam dokumen untuk merujuk pada referensi yang ada di file `references.bib`.
