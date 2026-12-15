# Go / No-Go Record

**Release ID** {{REL-001}} · **Scope/cohort dan window** {{isi}} · **Fingerprint** {{commit/digest dan versi model/prompt/config/schema yang berlaku}} · **Status persetujuan manusia** Pending

## G4 dan kontrol wajib

| Pertanyaan | Bukti dan status |
| --- | --- |
| Apakah G4 berlaku pada fingerprint ini, dengan UAT dan review yang sesuai? | {{source commit final, digest, config perilaku, APP-ID, RUN-ID dan gap}} |
| Apakah kontrol minimum dan kontrol wajib dari semua profil yang berlaku lulus? | {{CTRL/PROF/TEST-ID, Pass/Fail/Belum terbukti}} |
| Apakah temuan, risiko residual dan pengecualian yang diperbolehkan sudah ditangani? | {{RISK/EXC-ID, keputusan, reviewer, expiry}} |
| Apakah operasi bisa menjalankan fallback, menahan rollout, dan rollback pada window ini? | {{rehearsal, kapasitas, operator, alert, stop rule}} |
| Apakah bukti promosi, scope dan otorisasi operator merujuk kandidat yang diulas? | {{job, environment, versi, window, referensi G5}} |

## Nilai dan kualitas bukti

| Input keputusan | Nilai, definisi dan rujukan |
| --- | --- |
| Baseline dan pembanding | {{OUT-ID, periode, cohort, eligible volume, kondisi saat ini atau opsi termurah yang layak}} |
| Manfaat | {{unit, adoption, gross dan net time, rework, metode, nilai kapasitas atau kas, faktor realisasi}} |
| Biaya | {{build sekali bayar, operasi berulang, review manual, token, infra, perubahan proses, exit; horizon dan satuan}} |
| Skenario | {{downside/base/upside dengan asumsi, manfaat bersih, ROI atau biaya opsi jika tujuan nonfinansial}} |
| Ambang dan keyakinan | {{ambang yang disepakati, hasil aktual, ukuran sampel, keterbatasan, status asumsi yang memengaruhi keputusan}} |

Gunakan horizon yang sama. **Manfaat bersih = manfaat terukur − total biaya. ROI = manfaat bersih ÷ total biaya** bila denominator positif. Untuk penggunaan wajib karena kepatuhan atau continuity, nilai opsi berdasarkan target nonfinansial dan biaya untuk memenuhinya. Pisahkan kapasitas yang kembali ke tim dari penghematan kas dan hindari menghitung manfaat dua kali. Angka yang belum terbukti tetap sebagai skenario. Lihat [BRD](../BRD.md) dan [Outcome Review](OUTCOME_REVIEW.md).

### Bandingkan nilai pada scope yang sama

Ukur baseline dan kandidat dengan tugas, definisi sukses, cohort dan periode yang sebanding. Catat waktu neto termasuk validasi, retry, fallback dan rework. Untuk model berbasis waktu, kalikan volume eligible × adopsi × penghematan waktu neto × nilai per unit waktu × faktor realisasi. Gunakan biaya tambahan pada horizon yang sama. Pisahkan volume permintaan dari jumlah hasil diterima. Tandai nilai sebagai terukur atau proyeksi dan simpan asumsi yang dapat mengubah keputusan.

Contoh sintetis onboarding memakai waktu manual 8 menit dan waktu bantuan 4 menit, 600 pencarian eligible/bulan, adopsi 60%, nilai Rp100.000/jam, realisasi 75% dan biaya Rp1,2 juta/bulan. Hasilnya 24 jam kapasitas, manfaat kapasitas terealisasi Rp1,8 juta, manfaat bersih Rp600 ribu dan ROI 50%. Jika bantuan memerlukan 6 menit, ROI menjadi −25%. Contoh syarat ekspansi adalah waktu ≤5 menit dan ROI ≥20% yang dibuktikan pada scope ekspansi. Rujuk [contoh dan dry run lokal](../examples/DRY_RUN_OFFLINE.md).

## Rekomendasi dan keputusan

Periksa dahulu kegagalan kontrol wajib yang terverifikasi, lalu kecukupan bukti, pemenuhan ambang nilai, dan kesiapan operasi untuk scope yang diajukan. Agent mengisi rekomendasi dan alasannya. Pemilik keputusan mencatat persetujuan G5 dengan bukti eksplisit.

Cocokkan mode, scope, environment, fingerprint, sumber dan masa berlaku dengan permintaan. Untuk rilis nyata gunakan bukti `live` yang masih berlaku. Rekaman dicabut atau diganti tidak memenuhi bukti minimum. [Kontrak bukti gate](../governance/GATE_EVIDENCE.md)

| Rekomendasi | Kondisi |
| --- | --- |
| **No-Go** | Ada kontrol wajib yang terverifikasi gagal untuk kandidat/scope ini, atau bukti nilai menunjukkan batas bisnis minimum yang berlaku untuk scope yang diajukan gagal dicapai. |
| **Hold** | Belum ada kegagalan wajib yang terverifikasi, tetapi bukti wajib masih hilang, kedaluwarsa, atau cocok dengan kandidat lain. Gunakan Hold juga bila bukti nilai belum cukup dan syarat pilot belum terpenuhi. |
| **Go untuk pilot terbatas** | Seluruh kontrol wajib untuk kandidat dan scope pilot lulus. Ada hipotesis nilai yang masih perlu diukur, cohort dan durasi terbatas, batas biaya, metrik, stop rule, fallback, operator dan tanggal review ulang. Persetujuan pilot hanya berlaku untuk scope yang diputuskan. |
| **Go untuk rollout** | Seluruh kontrol wajib lulus pada kandidat yang sama, operasi siap, dan nilai aktual atau bukti yang memadai memenuhi ambang untuk scope yang disetujui. Perluasan cohort ditinjau ulang berdasarkan bukti. |

| Rekomendasi agent dan alasan | Keputusan manusia | Scope, fingerprint, approver dan waktu | Bukti, kondisi, owner dan review ulang |
| --- | --- | --- | --- |
| {{Hold/No-Go/Go pilot/Go rollout, bukti penentu}} | {{Pending atau keputusan yang dinyatakan pemilik}} | {{isi}} | {{APP-ID, threshold, mitigasi atau tindakan}} |

Rujuk PRD@versi, Intent/Plan, MR, UAT dan APP-ID. Tandai Hold ketika bukti wajib berstatus Not run/Skipped atau fingerprint tidak cocok. Review N/A yang sah pada check yang memang tidak berlaku. Gunakan [Standar Engineering](../governance/ENGINEERING_STANDARD.md) untuk bukti yang diperlukan di tiap gate. Completion Plan atau merge MR tetap merupakan bukti progres engineering. Jika ingin memperkecil scope setelah No-Go, nilai scope baru beserta kontrol dan bukti yang berlaku. Untuk Hold atau No-Go, sebut syarat uji ulang dan siapa yang menyelesaikannya. Untuk Go, sebut scope, window, stop rule, siapa yang boleh menghentikan, dan kapan keputusan diperiksa lagi.

[Dry run suite proyek](../examples/PROJECT_EVAL_OFFLINE.md) mengumpulkan hasil teknis dan membaca packet bukti G4/G5 scoped. Gunakan rekomendasi lokal dan rujukan blocker untuk review, lalu catat keputusan manusia melalui jalur resmi.

## Hasil eksekusi

| Waktu | Operator | Fase, kandidat dan bukti | Status aktual/tindakan |
| --- | --- | --- | --- |
| {{isi}} | {{isi}} | {{deploy, smoke, canary, pause, rollback atau handover}} | {{hasil/tautan}} |

Pembaruan sesudah rilis — {{versi Changelog, jadwal Outcome Review, dan apakah diperlukan keputusan ekspansi}}.
