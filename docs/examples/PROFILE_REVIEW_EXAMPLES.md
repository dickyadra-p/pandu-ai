# Contoh review engineer per jenis proyek AI

Semua contoh di bawah adalah **fixture dan review yang disimulasikan**, bukan hasil uji produk nyata atau keputusan engineer yang sesungguhnya. Profil dipilih dari perilaku dan risiko dalam scope. Profil dapat digabung dan tiap proyek mungkin membutuhkan check tambahan. Enam CTRL minimum tetap berlaku; metode dan kedalaman uji dipilih sesuai risiko serta keputusan pemilik.

## Inference: API klasifikasi internal

**Konteks.** Service menerima permintaan dan mengembalikan hasil klasifikasi melalui model. `PROF-GEN` dipilih. Pemrosesan oleh penyedia eksternal masih belum jelas sehingga `PROF-SENSITIVE` berstatus unknown, bukan tidak berlaku.

**Review dan pertanyaan.** Engineer meminta versi model yang benar-benar dipakai runtime, kontrak request/response, ambang toleransi per kelas/field, fallback saat timeout, dan batas latensi/biaya sesuai konteks. Apakah data keluar ke vendor dan siapa Data Owner? Bukti versi efektif masih pending. **Rekomendasi fixture: Hold.**

**Acceptance PR berikutnya.** Rekam versi model dan konfigurasi efektif, validasi schema termasuk kasus invalid, bandingkan output pada dataset yang diizinkan dengan toleransi yang disepakati, dan tetapkan perilaku timeout. Lampirkan TEST-ID, RUN-ID, versi dataset, hasil per segmen, fingerprint, serta keputusan pemilik data untuk pemrosesan pihak ketiga.

## Agentic: agent membuat draft tindakan

**Konteks.** Agent menghasilkan draft dan dapat memanggil tool yang menulis state. `PROF-GEN` dan `PROF-ACTION` dipilih; dampak nyata menentukan kebutuhan profil lainnya.

**Review dan pertanyaan.** Engineer memeriksa izin per tool dan pengguna, approval untuk versi payload yang benar, validasi parameter, efek samping, retry idempoten, audit, dan tombol stop. Apakah penolakan di UI juga ditegakkan di backend? Dalam fixture, simulasi menunjukkan aksi terpicu tanpa approval yang diwajibkan. Check efek samping juga belum lengkap. **Rekomendasi fixture: No-Go**, karena kegagalan kontrol wajib didahulukan dari bukti yang kurang.

**Acceptance PR berikutnya.** Skenario tanpa approval tidak menghasilkan perubahan state; approval yang sah mengikat identitas, aksi, payload dan kandidat; dua retry dengan kunci sama menghasilkan satu efek; audit dan stop bekerja. Simpan trace sebelum/sesudah, request sintetis, TEST-ID, keputusan dan fingerprint.

## Harness: replay dan grader untuk evaluasi

**Konteks.** Harness menjalankan replay pada fixture lokal tanpa data sensitif atau aksi tulis eksternal. Profil tambahan tidak terpicu dalam contoh; enam kontrol minimum tetap berlaku. Jika harness memproses data sensitif atau memiliki akses eksternal, profilnya harus dinilai ulang.

**Review dan pertanyaan.** Engineer meminta bukti namespace/state bersih antar-run, urutan event replay dan penanganan grader gagal. Apa yang terjadi bila grader error setelah sebagian hasil dipublikasikan? Fixture menandai seluruh observasi yang disimulasikan memenuhi oracle. **Hasil fixture: Ready for review**, dengan approval manusia tetap Not run.

**Acceptance PR berikutnya.** Dua run tidak berbagi state, event tidak dapat terbalik tanpa terdeteksi, dan kegagalan grader tidak menghasilkan Pass. Simpan trace, identitas grader/fixture, state sebelum/sesudah, versi oracle dan fingerprint.

## ML/DL: klasifikasi berbasis dataset

**Konteks.** Model klasifikasi dilatih dari dataset yang diizinkan. `PROF-DATA` dipilih; jenis data atau dampak dapat memicu `PROF-SENSITIVE` dan profil lainnya.

**Review dan pertanyaan.** Engineer meminta lineage dataset/model, manifest data yang benar-benar digunakan saat fit, pemisahan train/validation/holdout berdasarkan unit yang mencegah leakage, dan metrik per kelas dengan support minimum. Apakah satu entitas atau konten yang sama masuk ke dua split? Dalam fixture, bukti split belum tersedia. **Rekomendasi fixture: Hold.**

**Acceptance PR berikutnya.** Catat hash sumber dan transformasi, manifest fit, versi split, bukti anti-leakage dan metrik per kelas serta denominator. Pemilik model/QA menetapkan ambang sebelum evaluasi kandidat; kelas dengan support tidak cukup tidak dianggap lulus.

## Coba review sintetis

```sh
out_dir="$(mktemp -d)"
python3 tools/evaluation/verify_profile_reviews.py --output "$out_dir/profile-reviews.json"
```

Runner membuat observasi yang sudah ditentukan di fixture untuk menunjukkan alur review. `Pass` pada observasi adalah data simulasi, bukan test yang dijalankan terhadap sistem proyek. Hasil No-Go/Hold/Ready for review pada contoh ini bukan keputusan gate aktual; `actual_human_approval` tetap `Not run`. File output menyimpan fingerprint target sintetis dan hash fixture/runner/mapper untuk reproduksi. [Input fixture](profile-review/cases.synthetic.json) · [Pemetaan profil](PROFILE_MAPPING_OFFLINE.md) · [Approval manusia](../governance/APPROVAL_VERIFICATION.md)

[Bukti hasil review sintetis](profile-review/review-results.synthetic.json) merekam output yang diuji; ulangi perintah di atas bila fixture, mapper, atau runner berubah.
