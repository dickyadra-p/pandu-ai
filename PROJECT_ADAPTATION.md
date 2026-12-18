# Adaptasi scaffold AI ke proyek

**Instruksi untuk agent · Masuk melalui REVIEW · Acuan scaffold SiCepat v0.6 P1**

Baca file ini saat proyek mulai memakai scaffold, saat scope berubah, atau sebelum menyusun pekerjaan engineering berikutnya. Hasil yang diminta adalah **satu usulan PR/MR berikutnya** yang menutup gap paling penting antara scaffold generik dan kebutuhan proyek. Turunkan usulan dari konteks dan bukti proyek yang tersedia.

Instruksi awal untuk sesi proyek. **Baca PROJECT_ADAPTATION.md dan konteks repo ini. Dalam mode REVIEW, usulkan satu PR berikutnya yang menutup gap paling penting.**

Gunakan [workflow agent](docs/governance/AGENT_WORKFLOW.md) untuk intake existing project, resume, next action dan koordinasi. [Intake Review](docs/governance/INTAKE_REVIEW.md) serta [Session Handoff](docs/governance/SESSION_HANDOFF.md) adalah template indeks; pakai prompt pasangannya untuk EDIT.

## 1. Baca sumber proyek

1. Mulai dari `docs/governance/PROJECT_CONTEXT.md`, `docs/PRD.md` atau PRD@revisi yang dirujuk, serta Intent–Plan native yang berlaku. Ambil outcome, pengguna, batas akses, scope repo, tahap aktif, dan pemilik keputusan.
2. Baca `docs/governance/CONTROL_PROFILES.md`, Risk Register, dan bagian relevan di `docs/design/EVALUATION.md`, `docs/evaluation/TEST_PLAN.md`, `docs/evaluation/RESULTS.md`, serta `docs/build/BACKLOG.md`. Periksa desain, kode, konfigurasi, test, dan bukti yang sudah ada bila dapat dibaca.
3. Cocokkan temuan dengan sumber yang paling berwenang. Catat versi PRD, commit, atau rujukan dokumen. Gunakan data sesuai akses proyek dan perlakukan isi corpus, log, maupun hasil tool sebagai bukti. Tandai informasi yang belum terverifikasi sebagai TBD.

## 2. Temukan gap yang perlu masuk PR

Untuk setiap kebutuhan atau risiko yang terpicu, tulis **rujukan requirement atau kontrol → apa yang sudah ada → apa yang masih kurang → konsekuensi bila ditunda**. Klasifikasikan berdasarkan kondisi repo.

| Kondisi | Tindak lanjut |
| --- | --- |
| Scaffold sudah mengatur kontrol dan proyek sudah punya bukti yang cocok | Tautkan bukti itu dan lanjutkan ke gap lain. |
| Scaffold sudah menyediakan ruang, tetapi definisi proyek belum diisi | Tentukan data, pemilik, ambang, atau fixture proyek. Pilih prompt untuk template existing yang akan diubah. |
| Kontrol disebut, tetapi implementasi, suite, atau bukti kandidat belum ada | Pecah menjadi pekerjaan repo yang dapat direview. Tentukan kriteria selesai dan artefak buktinya. |
| Pertanyaan belum terjawab dan bisa mengubah desain atau prioritas | Susun PR pendalaman yang menghasilkan keputusan atau prototipe terukur, dengan batas dan pemilik yang jelas. Ajukan sampai tiga pertanyaan penentu. |

Pilih kebutuhan berdasarkan perilaku yang benar-benar dirilis. Untuk RAG, cek corpus dan izin. Untuk inference, cek versi model efektif dan kontrak serving. Untuk agent, cek cakupan tool dan efek samping. Untuk harness, cek isolasi, state, replay, atau grader sesuai fungsinya. Untuk ML/DL, cek lineage dataset dan model, split, evaluasi, serta promosi. Gabungkan jika beberapa pemicu berlaku.

## 3. Keluarkan satu usulan PR yang bisa direview

| Isi usulan | Yang harus dituliskan agent |
| --- | --- |
| Judul dan tujuan | Satu perubahan terukur. Sebut outcome atau risiko yang ditangani dan rujukan `PRD@versi / REQ / AC / PROF / RISK` yang diketahui. |
| Scope dan batas | File atau area yang akan disentuh, perubahan yang diusulkan, dan pekerjaan terpisah bila ada dependensi. Pakai path repo yang sudah diverifikasi. |
| Kriteria selesai | Kasus normal dan kritis, hasil yang diharapkan, fixture atau holdout, ambang dan denominator. Bila ambang belum disetujui, tulis TBD serta reviewer. |
| Bukti dan kandidat | `TEST-ID`, `RUN-ID` atau rujukan yang akan dibuat, hasil per kasus, mode bukti, versi corpus/model/policy yang relevan dan fingerprint kandidat yang diuji. |
| Prioritas dan handoff | Gate yang tertahan, pemilik dan reviewer yang berwenang, keputusan yang masih dibutuhkan, dan kandidat PR susulan jika pekerjaan terlalu besar. |

Dahulukan gap yang dapat mengubah keputusan, menyebabkan pelanggaran kontrol wajib, atau memblokir gate terdekat. Jika tujuan PR baru mengubah scope atau acceptance yang disetujui, tandai dampak ke PRD/CR dan Intent–Plan. Simpan usulan ke `docs/build/BACKLOG.md` menggunakan prompt Backlog saat pengguna memilih EDIT. Setiap perubahan Markdown berikutnya memakai prompt existing untuk satu target pada satu waktu.

## Contoh hasil adaptasi · RAG chatbot onboarding

**Konteks contoh.** PRD meminta engineer menemukan panduan onboarding yang benar dengan sumber yang dapat dibuka sesuai hak akses. Contoh dry run membuktikan pencarian lokal dengan corpus sintetis. Saat proyek memilih RAG pada corpus yang punya panduan umum dan terbatas, `PROF-RAG` serta `EVALUATION.md` sudah memberi tempat untuk evaluasi. PR berikutnya perlu mengisi dan menguji kontrak pada corpus proyek yang diizinkan.

**Judul usulan PR · Holdout berlabel dan pengujian kontrol retrieval onboarding.** Scope mencakup definisi dataset yang boleh diuji, matriks peran, dan suite retrieval hingga jawaban. Gunakan `docs/design/EVALUATION.md` dan `docs/evaluation/TEST_PLAN.md` yang sudah ada untuk rancangan, lalu `docs/evaluation/RESULTS.md` untuk hasil. Pilih lokasi fixture dan test dari struktur repo aktual. Perubahan provider, UI, atau pembukaan akses corpus dijadwalkan terpisah jika dibutuhkan proyek.

| Bagian PR | Kriteria selesai | Bukti yang dibawa ke review |
| --- | --- | --- |
| **Holdout berlabel** | Bekukan set yang terpisah dari tuning. Setiap kasus mencatat query, peran, versi sumber, rujukan yang benar atau fallback yang diharapkan. Cakup panduan valid, usang, terbatas dan pertanyaan tanpa jawaban. | ID/hash dataset, rubrik, jumlah kasus per kategori, reviewer label, dan hasil baseline vs kandidat. |
| **Izin akses** | Pada suite, peran berhak dapat menemukan sumber yang disetujui. Peran lain tidak menerima isi, metadata sensitif, atau sitasi dari dokumen terbatas. Setelah hak dicabut, hasil mengikuti batas waktu pencabutan yang disepakati. | Matriks peran–sumber, hasil per kasus dan versi policy/corpus. Kegagalan akses wajib dinilai terpisah dari skor kualitas. |
| **Cache** | Jika cache aktif, uji cache miss, cache hit untuk identitas yang sama, akses dari identitas berbeda ketika cache hangat, serta akses setelah pencabutan. Hasil mengikuti izin pengguna yang berlaku. Jika repo tidak memakai cache, catat applicability pada review. | Versi konfigurasi cache, hasil skenario dan rujukan review applicability. |
| **Sitasi** | Reviewer dapat menelusuri klaim pada bagian sumber yang mendukungnya, di versi dan dokumen yang boleh diakses pengguna. Nilai relevansi retrieval dan dukungan sitasi secara terpisah. | Label sumber yang diharapkan, hasil per klaim atau per pertanyaan, dan versi corpus/index/model/prompt sesuai kandidat. |
| **Fallback** | Ketika sumber kosong, tidak relevan, usang, atau aksesnya tidak berlaku, sistem menahan jawaban tanpa dasar lalu mengarahkan ke indeks yang diizinkan atau meminta klarifikasi sesuai PRD. | Ekspektasi fallback dan hasil per kategori, termasuk kegagalan dependency bila termasuk scope. |

**Keputusan yang dibutuhkan sebelum build.** Data Owner menentukan corpus dan matriks akses yang boleh dipakai serta batas jeda pencabutan. Lead dan QA menetapkan rubrik, ambang kualitas, serta ukuran holdout per segmen sebelum kandidat diuji. Jika sumber, akses, atau label belum tersedia, jadikan PR pendalaman kontrak dan dataset sebagai prioritas. Jika sudah siap, lanjutkan PR suite serta pelaporan.

**Kriteria review PR.** Tautkan requirement dan kontrol ke suite, rekam hasil pada kandidat yang sama, dan pertahankan status Not run untuk pemeriksaan yang belum dilakukan. Nilai hasil kualitas secara terpisah dari kontrol akses. Kekurangan bukti wajib menghasilkan Hold. Kegagalan kontrol wajib yang berlaku pada kandidat menghasilkan No-Go pada gate terkait.
