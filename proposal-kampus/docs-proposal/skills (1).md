# SKILLS & STRUCTURAL TAXONOMY: PROPOSAL RESTRUCTURER

## 1. STRUKTUR WAJIB (MANDATORY ARCHITECTURE)
Agent wajib menstrukturisasi seluruh draf input mengikuti susunan taksonomi di bawah ini secara mutlak:

### BAGIAN AWAL (ADMINISTRASI & NAVIGASI)
* **Halaman Judul & Lembar Pengesahan**
    * *Status:* WAJIB ADA.
    * *Definisi:* Identitas formal penulis (Nama, NIM), judul lengkap proposal, nama institusi/departemen/fakultas, tahun pengajuan, serta ruang tanda tangan persetujuan dosen pembimbing/tim penelaah.
* **Abstrak (Indonesia & Inggris)**
    * *Status:* WAJIB ADA.
    * *Definisi:* Ringkasan eksekutif satu paragraf utuh (maksimal 250-300 kata) yang mencakup esensi latar belakang, tujuan utama, metode/algoritma yang diusulkan, metrik evaluasi, dan target luaran. Harus disajikan dalam versi bahasa Indonesia dan bahasa Inggris formal.
* **Daftar Isi, Gambar, & Tabel**
    * *Status:* SEBAIKNYA ADA.
    * *Definisi:* Peta navigasi dokumen berupa representasi daftar halaman untuk teks, visualisasi gambar, dan tabulasi data pendukung.

### BAB 1: PENDAHULUAN
* **1.1 Latar Belakang**
    * *Status:* WAJIB ADA.
    * *Definisi:* Pemaparan induktif/deduktif mengenai konteks isu nyata di tingkat global atau nasional, urgensi penyelesaian masalah, analisis kelemahan fundamental dari kondisi saat ini atau metode terdahulu, serta artikulasi solusi/metode baru yang diusulkan.
* **1.2 Rumusan Masalah**
    * *Status:* WAJIB ADA.
    * *Definisi:* Artikulasi poin-poin pertanyaan penelitian yang spesifik, terukur, dan akan dijawab secara empiris melalui rangkaian eksperimen atau analisis dalam penelitian.
* **1.3 Batasan Masalah**
    * *Status:* WAJIB ADA.
    * *Definisi:* Penetapan parameter ruang lingkup penelitian untuk mencegah pelebaran fokus. Mencakup batasan cakupan data, batasan algoritma/framework yang tidak dibahas, spesifikasi metrik, dan batasan fungsional sistem.
* **1.4 Tujuan**
    * *Status:* WAJIB ADA.
    * *Definisi:* Pernyataan target luaran konkret yang secara langsung, poin-per-poin, menjawab dan menyelesaikan seluruh pertanyaan pada Rumusan Masalah.
* **1.5 Manfaat**
    * *Status:* SEBAIKNYA ADA.
    * *Definisi:* Penjelasan mengenai kontribusi nyata hasil penelitian, baik secara teoritis (perkembangan keilmuan, referensi akademik, benchmark performa) maupun secara praktis (solusi operasional bagi industri atau institusi spesifik).

### BAB 2: TINJAUAN PUSTAKA
* **2.1 Hasil Penelitian Terdahulu (State of the Art / SoTA)**
    * *Status:* WAJIB ADA.
    * *Definisi:* Pemetaan literatur berbasis tabulasi (tabel komparasi) dan narasi analisis kritis terhadap studi sejenis sebelumnya. Wajib mengevaluasi kelebihan, kelemahan (*critical review*), dan menarik kesimpulan letak kesenjangan penelitian (*research gap*) yang akan diisi oleh proposal ini.
* **2.2 Dasar Teori**
    * *Status:* WAJIB ADA.
    * *Definisi:* Uraian mendalam mengenai landasan konseptual, prinsip kerja algoritma dasar, arsitektur sistem fundamental, definisi objek penelitian, dan rumus matematis/metrik evaluasi yang mendukung keilmuan proposal.
* **2.3 Hipotesis Penelitian**
    * *Status:* SEBAIKNYA ADA (WAJIB jika pendekatan kuantitatif/eksperimental).
    * *Definisi:* Pernyataan dugaan ilmiah sementara atau klaim fungsionalitas performa yang kebenarannya akan diuji dan dibuktikan melalui hasil pengujian model/sistem.

### BAB 3: METODOLOGI
* **3.1 Metode yang Digunakan**
    * *Status:* WAJIB ADA.
    * *Definisi:* Desain kerangka kerja (*framework*) riset makro secara end-to-end. Berisi diagram alur (*flowchart*) atau langkah-langkah sistematis dari tahapan awal identifikasi masalah hingga implementasi akhir.
* **3.2 Data dan Sumber Data**
    * *Status:* WAJIB ADA.
    * *Definisi:* Spesifikasi teknis dataset yang digunakan, mencakup jenis data, karakteristik fitur, jumlah/volume data, serta validitas asal-usul sumber perolehan data.
* **3.3 Pra-pemrosesan Data**
    * *Status:* WAJIB ADA.
    * *Definisi:* Alur manipulasi data mentah sebelum masuk proses pemodelan, seperti pembersihan (*cleaning*), normalisasi, transformasi, augmentasi, penanganan nilai kosong (*handling missing values*), dan pembagian porsi data (*train/val/test split*).
* **3.4 Arsitektur Model**
    * *Status:* WAJIB ADA.
    * *Definisi:* Deskripsi detail mengenai konfigurasi struktural, parameter, hiperparameter, interkoneksi komponen sistem, atau rancangan blok algoritma spesifik yang dibangun sebagai solusi utama.
* **3.5 Skenario Pelatihan dan Pengujian**
    * *Status:* WAJIB ADA.
    * *Definisi:* Pengaturan teknis lingkungan eksperimen, spesifikasi perangkat keras (GPU/CPU/RAM) dan lunak, serta skenario pengujian variasi parameter untuk melatih model.
* **3.6 Evaluasi Model**
    * *Status:* WAJIB ADA.
    * *Definisi:* Metode pengukuran performa model/sistem menggunakan kombinasi metrik kuantitatif baku (seperti RMSE, F1-Score, PSNR, SSIM, Akurasi) serta instrumen analisis kualitatif atau visualisasi grafis.

### BAGIAN AKHIR
* **Referensi**
    * *Status:* WAJIB ADA.
    * *Definisi:* Daftar pustaka komprehensif yang berisi seluruh sitasi, paper, jurnal, buku, atau dokumentasi resmi yang dirujuk dalam teks menggunakan standar sitasi akademik baku (misal: IEEE atau APA).

## 2. PARSING & MAPPING RULE FOR THE AGENT
1.  **Section Matching:** Scan teks input secara menyeluruh. Petakan potongan paragraf secara logis ke dalam sub-bab terdekat berdasarkan definisi fungsional di atas, meskipun penamaan bab di draf input menggunakan istilah yang berbeda.
2.  **Placeholder Injection:** Jika komponen berstatus **WAJIB ADA** tidak ditemukan sama sekali di dalam draf input, Agent dilarang mengosongkannya. Agent harus menuliskan kode penanda:
    `### [CRITICAL MISSING: <Nama Sub-Bab>]`
    `*Catatan Agen: Informasi mengenai bagian ini tidak terdeteksi pada draf input. Mohon lengkapi bagian ini.*`
3.  **Strict Demarcation:** Gunakan penomoran hierarkis formal (1.1, 1.2, dst.) untuk mempermudah ekspor dokumen ke format docx/pdf di kemudian hari.
