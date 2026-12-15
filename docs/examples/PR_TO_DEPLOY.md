# Contoh sintetis dari PR sampai canary

Aplikasi contoh menyarankan balasan dari dokumen yang boleh dibaca petugas. Efek samping fitur dibatasi pada penyimpanan draf internal setelah persetujuan petugas. Angka, ID, hasil, dan keputusan di bawah merupakan simulasi.

1. **G1 · Scope** — PM menautkan PRD resmi simulasi `PRD-SIM-2026-001@1.0`. `AC-012.1` menetapkan persetujuan untuk versi draf yang ditulis. Business Owner memilih pembanding alur manual.
2. **G2 · Design** — Plan native menautkan Intent yang disetujui, scope, dan tes otorisasi. Profil yang dipicu mencakup PROF-GEN, PROF-RAG, PROF-ACTION, PROF-SENSITIVE dan PROF-EXPOSURE. Lead menetapkan test gagal untuk draf tanpa persetujuan, persetujuan versi lama, dan retry tindakan yang sama, serta jalur fallback. Untuk holdout kualitas, target sintetis adalah ≥95 dari 100 hasil yang didukung sumber dan nol kasus kritis pada suite yang disepakati.
3. **G3 · PR dan build** — Test baru red pada implementasi awal. Perubahan minimal membuat test izin, penolakan dan idempotensi lulus. Setelah refactor, reviewer mengecek regresi, scan defensif, serta schema dan generated-code drift apabila Go/Sidal dipakai. CI membangun kandidat A dari commit final dan menyimpan digest serta versi konfigurasi perilaku.
4. **G4 · Staging dan audit** — Audit awal menandai jalur approval worker sebagai Needs validation. Test menunjukkan perilaku yang melanggar kontrol wajib. Kandidat A mendapat No-Go. Perbaikan dan uji regresi pada kandidat B ditautkan ke finding. Pada B, coverage audit, validasi akses, suite kualitas, UAT dan rehearsal yang berlaku sudah diperiksa untuk fingerprint B. Jika integration test wajib belum berjalan, rekomendasinya Hold. Bukti B tidak dipakai untuk kandidat lain.
5. **G5 · Promosi dan operasi** — Pemilik keputusan menyetujui **Go untuk pilot** kandidat B pada 10 petugas selama dua hari, dengan anggaran dan jalur pause. Operator mempromosikan digest B. Jika satu aksi tanpa izin terkonfirmasi, stop penulisan draf, pertahankan bukti, dan kembali ke alur manual. Ekspansi dinilai ulang menggunakan hasil pilot dan bukti kandidat yang berlaku.

Rantai bukti contoh `REQ-012 / AC-012.1 → Intent / Plan → MR → commit final / digest B → TEST/RUN dan audit retest → APP G4 dan G5 → job promosi / penilaian outcome`.

Rujuk [Standar Engineering](../governance/ENGINEERING_STANDARD.md), [Test Plan](../evaluation/TEST_PLAN.md), [Audit](../evaluation/AUDIT.md), [Results](../evaluation/RESULTS.md) dan [Go/No-Go](../deploy/GO_NO_GO.md).
