# Contributing

1. Ambil task yang sudah diberi owner di [Tasklist](docs/build/TASKLIST.md). Baca requirement, [project setup](docs/design/PROJECT_SETUP.md), dan skill yang berlaku. Untuk Context Circuit, mulai dari permintaan eksekusi pada Plan yang sudah dipresentasikan.
2. Sepakati task dan cakupan file dengan Lead. Gunakan branch atau worktree per task. Untuk schema, lockfile, pipeline, manifest dan file bersama, pakai satu editor dan urutan merge yang disepakati.
3. Implementasikan perubahan kecil. Jalankan checks di README sesuai komponen. Jika scope bertabrakan, hentikan edit pada file tersebut sampai ownership atau urutan merge disetujui.
4. Di PR, tulis TASK/REQ/RISK-ID, ringkasan perilaku yang berubah, file bersama yang tersentuh, bukti test, risiko rollout, dan status dokumen terkait.
5. Minta review silang Lead ↔ Engineer. Panggil reviewer domain untuk perubahan kontrol. Perbarui [Tasklist](docs/build/TASKLIST.md), [Decision](docs/build/DECISION.md), [Changelog](docs/build/CHANGELOG.md), serta [Traceability](docs/governance/TRACEABILITY.md) sesuai dampak.

Untuk proyek Go dengan Sidal, ubah DDL/query sumber lalu regenerasi dengan pin repo. Review drift dan bukti test. File generated mengikuti output generator.

Untuk perubahan perilaku, sertakan rujukan test yang menunjukkan red, green dan regresi setelah refactor bila sesuai. Periksa secret pada perubahan dan tautkan hasil check yang cocok untuk artefak. Reviewer mencatat check wajib yang gagal atau belum berjalan. Lihat [Standar Engineering](docs/governance/ENGINEERING_STANDARD.md).

## Definition of Done

- Acceptance criteria terverifikasi dengan bukti. Test fiturnya dapat diulang dan proses fallback teruji pada perubahan yang relevan.
- Review dan CI lulus. Temuan yang masih terbuka masuk backlog dan risk register dengan owner serta keputusan yang berlaku.
- Dokumentasi, konfigurasi, schema dan versi model/prompt yang terdampak akurat. Versi dan bukti dapat ditelusuri ke kandidat rilis.
- Merge, perubahan eksternal dan deploy diproses lewat jalur persetujuan yang ditetapkan untuk repo dan lingkungan terkait.
