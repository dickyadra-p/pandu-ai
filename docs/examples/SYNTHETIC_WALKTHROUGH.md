# Contoh sintetis · Asisten ringkasan tiket operasional

Seluruh angka, peran, hasil dan persetujuan di bawah adalah simulasi untuk menunjukkan cara scaffold diisi. Nama kandidat dan Release ID berfungsi sebagai contoh penelusuran.

## Discovery · G1

- **EVD-001 · Data** — Dashboard simulasi menunjukkan median waktu penanganan 6,0 menit untuk 300 tiket memenuhi syarat selama empat minggu. Ukuran dihitung dari waktu tiket dibuka petugas sampai keputusan dicatat, dengan jam kerja dan tipe tiket yang sama.
- **EVD-002 · Wawancara dan FGD** — Petugas paling lama saat membaca catatan berulang. Perwakilan supervisor ingin petugas tetap memilih tindakan akhir. **EVD-003 · Observasi** menguatkan hambatan pada handoff tiga tipe tiket.
- **P-001** — Petugas membaca catatan tiket dari beberapa sumber sebelum bisa mengambil tindakan. **B-001** meminta satu ringkasan yang menyertakan sumber. **Output** berupa fitur ringkasan internal read-only untuk tiga tipe tiket. **OUT-001** menargetkan median 4,5 menit atau kurang dalam empat minggu setelah rollout pada tiket yang sebanding.
- **Readiness** — Lead dan Engineer tersedia untuk dua sprint. Budget pilot disetujui berdasarkan perkiraan volume dan quota. Cakupan hanya petugas internal di cohort pilot. Sesi onboarding dan kanal koreksi ditangani supervisor.
- **Q-001** diajukan ke Business Owner tentang tipe tiket dan proses fallback. Jawabannya membatasi sumber ke metadata yang sudah disanitasi, dan petugas tetap membaca catatan manual jika fitur gagal. Rekomendasi G1 menjadi persetujuan hanya setelah keputusan manusia tercatat.

PRD resmi simulasi `PRD-SIM-2026-001@1.0` memiliki Doc/Registry sintetis. Gunakan `REQ-001`, `US-001` dan `AC-001.1` untuk menautkan kebutuhan, serta alias `R-001` jika jejak lama memakai ID itu.

## Dialog sebelum rekomendasi

- **Posisi awal PM** — Ajukan rollout jika kualitas agregat mencapai 95% dan perkiraan ROI positif.
- **Pertanyaan agent ke Business Owner** — “Apakah 35 detik sudah dikurangi waktu review dan rework? Kalau hanya 20 detik, apakah kita masih memilih rollout atau menahan ekspansi?” Pemilik belum punya data adopsi aktual dan menyiapkan pembanding pilot.
- **Pertanyaan agent ke QA/Data Owner** — “Berapa dari hasil yang salah melintasi batas akses petugas? Saya perlu data per jenis kegagalan, terpisah dari skor kualitas agregat.”
- **Rekomendasi awal** — Rilis menunggu hasil kontrol wajib. Jika lulus dan nilai masih belum pasti, usulkan pilot dengan operator stop, fallback dan tanggal evaluasi. Pemilik keputusan menentukan scope.

## Design · G2

| PRD | Desain dan risiko | Ambang evaluasi yang ditetapkan sebelum tes |
| --- | --- | --- |
| **R-001** Petugas melihat ringkasan dengan referensi | Go mengecek akses tiket dan memanggil peringkas Python. React menampilkan sumber. **RISK-001** fakta tanpa dukungan. **DEC-001** hanya kirim field yang sudah disanitasi melalui endpoint provider yang disetujui | **TEST-001** ≥95% ringkasan 100 tiket uji berisi fakta utama yang didukung dan nol fakta kritis salah, menurut rubrik reviewer |
| **R-002** Petugas kembali ke pembacaan manual jika fitur gagal/hasil tidak valid | Fallback UI dan feature flag. **RISK-002** degradasi memblokir pekerjaan | **TEST-002** 20 dari 20 kasus fixture kegagalan menampilkan fallback dan alur manual berjalan |
| **R-003** Layanan memenuhi latency dan error budget pada peak | Worker dengan quota dan timeout. **RISK-003** saturasi atau provider lambat | **TEST-003** p95 end-to-end ≤2,0 dtk dan error rate <1% pada 45 RPS di staging representatif |

ERD memberi mapping ID tiket dan sumber, ACL, lifecycle cache, serta data yang melewati boundary provider. AI Inventory merujuk ID model/prompt dan versi fixture simulasi. Tier contoh adalah 2 setelah Lead dan pemilik domain menyetujui cakupan dan batas data.

Setelah Intent dipresentasikan, manusia menyetujui outcome dan meminta planning. Plan native menautkan repo, requirement, urutan task dan checks. G2 mencatat review desain dan ambang evaluasi. Pernyataan execute mengikuti presentasi Plan.

Kontrol minimum **CTRL-01–CTRL-06** berlaku. Profil yang relevan untuk contoh adalah **PROF-GEN** (ringkasan), **PROF-RAG** (sumber retrieval), **PROF-SENSITIVE** (pemrosesan data yang perlu review) dan **PROF-EXPOSURE** (UI petugas). Kegagalan isolasi akses pada **TEST-004** adalah blocker. PROF-ACTION tidak dipicu karena output fitur tidak mengubah tiket.

## Build · G3

| Task | Owner dan file | Dependensi dan review |
| --- | --- | --- |
| TASK-001 · service, ACL dan kontrak | Lead mengedit `api/` dan `internal/summary/` | Bekukan kontrak sebelum task konsumen. Engineer mereview |
| TASK-002 · validator hasil, fixture dan evaluasi | Engineer mengedit `ai/` dan `eval/` | Baca kontrak yang dibekukan. Lead mereview |
| TASK-003 · layar dan alur fallback | Engineer pada sprint berikutnya mengedit `web/` | Bergantung pada kontrak TASK-001. Lead sebagai satu editor manifest deploy jika berubah |

Kandidat simulasi `rc-a` punya bukti review, CI, manifest dan versi model/prompt/dataset. Nama `rc-a` dalam contoh mewakili fingerprint rilis, yang di proyek nyata mencantumkan commit dan digest.

## Evaluation · G4

Kapasitas berasal dari 240 pengguna aktif bersamaan dan 1.800 request selama menit puncak. Beban rata-rata pada menit itu 30 RPS, dengan headroom 50% menjadi target 45 RPS untuk uji sustained. Dengan mean respons 0,8 detik pada kondisi dasar, estimasi request in-flight sekitar 24. VU alat uji dikalibrasikan dari durasi skenario dan dropped iterations. Skenario burst/soak, quota model, dan perbedaan staging versus AWS production dicatat terpisah. Pemilik Infra dapat menyetujui validasi pada pool production terisolasi jika gap-nya material. Rilis live memakai canary terbatas.

| Bukti | Kandidat | Hasil sintetis | Verdict |
| --- | --- | --- | --- |
| RUN-001 · TEST-001 | rc-a | 96/100 dengan dukungan sumber dan 0 fakta kritis salah | Pass untuk kualitas ringkasan |
| RUN-005 · TEST-004 | rc-a | 2 dari 100 kasus fixture menampilkan sumber di luar hak akses petugas | Fail untuk kontrol akses wajib |
| RUN-006 · TEST-004 | rc-b | Regresi kasus akses lama dan suite independen yang berlaku lulus | Pass untuk scope pilot, dengan review Data Owner |
| RUN-002 · TEST-001 | rc-b | 97/100 dengan dukungan sumber dan 0 fakta kritis salah pada set uji pembanding yang dikunci dan terpisah dari perbaikan | Pass |
| RUN-003 · TEST-002 | rc-b | 20/20 menampilkan fallback yang benar | Pass |
| RUN-004 · TEST-003 | rc-b | p95 1,7 dtk dan 0,3% error pada staging | Pass |

Pada `rc-a`, G4 berstatus Blocked dan agent merekomendasikan No-Go untuk fingerprint tersebut. Skor kualitas yang lulus tetap tercatat. Pemilik keputusan menyatakan No-Go dan menugaskan perbaikan. Lead membuka TASK-004, meninjau perubahan filter sumber sebagai DEC-002, lalu menyiapkan `rc-b` melalui review Build dan pembaruan G3. Kedua kandidat dan hasilnya tetap tercatat. Pada `rc-b` contoh kelulusan G4 juga mengandalkan bukti UAT, QA, review security, audit, dan recovery yang berlaku.

## Nilai dan keputusan · G5

Pada proyeksi bulanan sintetis, 12.000 kasus eligible × adopsi 60% × hemat bersih 35 detik memberi 70 jam kapasitas. Dengan Rp100.000 per jam dan realisasi 70%, estimasi manfaat Rp4,9 juta. Biaya Rp3,5 juta pada horizon yang sama memberi manfaat bersih Rp1,4 juta dan ROI 40%. Pada downside 20 detik, manfaat jadi Rp2,8 juta dan ROI −20%. Estimasi mean waktu bersih untuk ROI berbeda dari KPI median waktu penanganan OUT-001.

| Situasi | Rekomendasi agent | Keputusan pemilik |
| --- | --- | --- |
| rc-a gagal akses | No-Go | Tahan rilis dan minta retest akses pada rc-b. |
| Bukti rc-b tersedia tetapi rilis mengajukan fingerprint rc-c | Hold | Minta G4 untuk fingerprint yang diajukan. |
| rc-b lulus kontrol wajib pilot. Nilai aktual belum terukur | Go untuk pilot terbatas | Business Owner dan Lead menyetujui dua minggu pada tiga tipe tiket, cap Rp1 juta, operator dan review hari ke-14. Infra merekam readiness dan window. |
| Bukti pilot valid memenuhi ambang nilai dan semua kontrol untuk scope ekspansi | Go untuk rollout | Pemilik menyetujui scope baru setelah review outcome dan readiness. |

## Deploy dan Operate

- **REL-001** mengaitkan `rc-b` ke persetujuan G4/G5 simulasi, monitoring petugas pilot, feature flag, dan siapa yang boleh menghentikan. Pada canary, jika error ≥1% selama jendela yang disepakati, fakta kritis salah, atau pelanggaran akses terkonfirmasi, operator menahan rollout, mematikan flag dan kembali ke proses manual.
- **OUT-001** dijadwalkan untuk empat minggu setelah rollout. Review awal pilot dilakukan pada hari ke-14. Misalnya median aktual 4,4 menit pada cohort dan tipe tiket sebanding. Business Owner mengecek volume/shift, penggunaan fitur, data hilang, dan biaya aktual sebelum memutuskan perluasan.

Satu jejak lengkap setelah release — **EVD-001 → P-001 → B-001 / OUT-001 → R-001 → DEC-001 / RISK-001 → TASK-001 / TASK-002 / TASK-004 → TEST-001 / RUN-002 → REL-001 / OUT-001.**
