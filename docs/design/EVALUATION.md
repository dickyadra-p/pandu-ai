# Evaluation Design

**Reviewer** {{Lead, Business Owner, QA, reviewer domain}} · **Versi kontrak evaluasi** {{isi}} · **Sumber** [PRD](../PRD.md)

## Data, metode dan rubrik

- Sumber data dan persetujuan — {{dataset/ref, versi/hash, klasifikasi, akses, sanitasi, retensi, izin pemakaian dengan model}}
- Cakupan — {{N, distribusi normal/edge/error per segmen, kasus out-of-scope, kriteria inklusi/eksklusi}}
- Referensi benar dan reproducibility — {{labeler/reviewer, rubrik, adjudikasi, seed dan config bila relevan, pemisahan data tuning vs evaluasi}}
- Metode pembanding — {{baseline manual/deterministik/model lama, sampling dan confidence bila relevan, penilaian manusia untuk kasus ambigu atau berisiko}}
- Biaya/manfaat — {{biaya build dan ongoing, biaya per hasil yang diterima, volume/adopsi, waktu hemat, rupiah manfaat bersih dan sensitivitas. Catat rumus. Contoh biaya per hasil diterima = biaya operasi ÷ jumlah hasil diterima. Manfaat bersih periode = manfaat terukur − biaya operasi periode − alokasi biaya pengembangan yang disepakati}}

Turunkan checks dari [kontrol minimum dan profil](../governance/CONTROL_PROFILES.md). Catat ambang yang memblokir pilot atau rollout dan pembanding biaya/manfaat sebelum kandidat dilihat. Pisahkan ketidakpastian nilai dari kegagalan kontrol yang sudah terverifikasi.

## Rancangan evaluasi per profil

Pilih seluruh profil yang dipicu dan simpan alasan applicability. Gunakan fixture deterministik untuk kontrak dan state. Untuk kualitas AI, pilih holdout berlabel yang terpisah dari tuning. Jalankan baseline dan kandidat pada kasus serta rubrik yang setara. Bekukan ambang absolut, toleransi regresi, denominator, ukuran sampel per segmen dan kasus kritis sebelum hasil dilihat. Untuk perilaku yang bervariasi, tetapkan jumlah trial dan laporkan keberhasilan awal serta konsistensi.

| Profil | Contoh check dan pembanding | Kasus kritis dan bukti |
| --- | --- | --- |
| PROF-DATA | Rekonsiliasi volume dan agregat terhadap sumber. Uji freshness, input terlambat dan rerun batch | Nol duplikasi atau selisih kritis sesuai aturan. Simpan snapshot, split waktu/entitas bila relevan, lineage dan hasil rerun |
| PROF-GEN | Bandingkan kualitas baseline/kandidat dengan rubrik berversi pada holdout. Gunakan precision/recall, akurasi field atau penilaian klaim sesuai output | Uji kasus ambigu, abstain dan fallback. Kasus dengan dampak tinggi punya ambang sendiri. Simpan n/N, versi model/prompt, rubrik dan hasil reviewer |
| PROF-RAG | Ukur sumber yang mendukung, fallback dan recall@K jika label dokumen tersedia. Uji akses lintas peran, cache dan pencabutan izin yang relevan | Nol hasil dari sumber terlarang pada suite yang disepakati. Simpan versi corpus/indeks, role matrix dan hasil yang teredaksi |
| PROF-ACTION | Verifikasi state akhir, konfirmasi sesuai versi, retry idempoten, handoff, audit trail dan stop | Untuk fixture, permintaan tanpa izin menghasilkan nol perubahan dan retry sah menghasilkan satu perubahan. Simpan state sebelum/sesudah dan audit event |
| PROF-SENSITIVE | Uji dengan data sintetis yang identik bentuknya. Periksa redaksi payload, log, ekspor, akses serta retensi | Nol field terlarang pada jalur yang diperiksa. Simpan bukti tanpa PII serta review Data Owner dan Security/Privacy yang berlaku |
| PROF-EXPOSURE | UAT per persona/cohort dan alur gagal. Uji aksesibilitas jika ada UI, p95/tingkat error pada beban yang disetujui, dan pemulihan | Tetapkan batas kritis per cohort. Simpan versi build, hasil UAT, load profile, stop rule dan rehearsal sesuai scope |

Jika memakai LLM judge, kalibrasikan terhadap penilaian manusia, catat versi dan agreement, lalu review disagreement serta kasus kritis. Simpan biaya total dan biaya per hasil diterima termasuk retry dan review. Jika nol hasil diterima, biaya per hasil berstatus tidak terdefinisi. Catat apa yang diuji oleh fixture dan apa yang perlu diukur pada kandidat.

Untuk `PROF-RAG`, gunakan [kontrak suite offline](../examples/RAG_EVAL_OFFLINE.md). Catat versi suite dan capture, adapter, fingerprint kandidat, acuan segmen serta reviewer applicability pada rancangan ini. Cocokkan bukti `RUN-ID` dengan [Results](../evaluation/RESULTS.md).

Untuk inference, rujuk [suite inference offline](../examples/INFERENCE_EVAL_OFFLINE.md). Catat versi model efektif, schema request/response, golden output, toleransi, serta cara adapter mengamati hasil runtime. Tautkan ke acceptance dan fingerprint yang sama.

Untuk `PROF-ACTION`, rujuk [suite agentic offline](../examples/AGENTIC_EVAL_OFFLINE.md). Sepakati batas dispatch, otoritas approval dan binding aksi, perubahan state yang diizinkan, serta aturan receipt/commit saat retry. Pastikan adapter merekam jurnal write dan state dalam scope yang sama.

Untuk harness, rujuk [suite harness offline](../examples/HARNESS_EVAL_OFFLINE.md). Catat batas state per run, marker dan provenance snapshot, tape replay berlabel, serta aturan status dan publikasi jika grader gagal.

Untuk klasifikasi ML/DL, rujuk [suite ML/DL offline](../examples/ML_DL_EVAL_OFFLINE.md). Catat hubungan dataset–split–training–checkpoint, daftar input fit aktual, manifest label holdout, support minimum dan ambang tiap kelas.

Kunci suite yang diwajibkan, fingerprint komponen, dan versi file kasus untuk [dry run suite proyek](../examples/PROJECT_EVAL_OFFLINE.md). Rujuk report gabungan pada [Results](../evaluation/RESULTS.md).

## Target penerimaan rilis

| Metric ID dan R-ID | Definisi, unit dan segmentasi | Baseline data/versi | Ambang pass/fail dan minimum sampel | Pengukuran, owner, blocking |
| --- | --- | --- | --- | --- |
| {{MET-ID/R-ID}} | {{rumus, denominator, kondisi sampling}} | {{nilai atau TBD beralasan}} | {{ambang yang harus ditetapkan pada G2}} | {{TEST-ID/metode}} |

Pilih metrik sesuai use case. Contoh klasifikasi memakai precision/recall dan biaya false negative. Ekstraksi memakai field accuracy dan schema validity. Jawaban dokumen memakai grounded correctness, dukungan sumber, dan abstention. Agent memakai task success, kualitas handoff dan tingkat aksi di luar izin. Operasi bisa memakai p95/p99 latency end-to-end, waktu token pertama bila streaming, error/timeout rate, cost per accepted output, quota, dan fallback rate. Uji segmen utama, kesalahan yang berdampak besar, privasi, dan kesalahan sistem yang dapat teramati.

## Outcome bisnis dan dampak

{{Pertahankan definisi baseline dan outcome dari BRD. Sepakati periode ukur, pembanding, adopsi, faktor pembaur, dan cara menghitung manfaat bersih. Turunkan eksekusi pemantauan ke Outcome Review.}}

Review threshold sebelum melihat hasil kandidat. Ubah lewat keputusan terdokumentasi dan review ulang. Gunakan ambang yang disetujui di [Test Plan](../evaluation/TEST_PLAN.md) dan rekam nilai aktual di [Results](../evaluation/RESULTS.md).
