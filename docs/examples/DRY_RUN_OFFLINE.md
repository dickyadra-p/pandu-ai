# Dry run offline scaffold v0.6

Gunakan contoh [PRD sintetis onboarding](ONBOARDING_PRD.md) untuk latihan G1–G5. Runner membuat repo Git dan workspace Context Circuit baru di lokasi output. Scaffold menyediakan corpus sintetis, kode Go, dan definisi job lokal. Siapkan template minimum Context Circuit sebagai input terpisah.

## Prasyarat lokal

- macOS atau Linux, Python 3.9+, Git, dan Go `1.26.10`. Siapkan C compiler/toolchain yang mendukung `go test -race` pada platform yang dipakai.
- Context Circuit CLI `2.6.0-sicepat.1` sudah dipasang di version store installer SiCepat, biasanya di `~/.local/bin/.context-circuit-versions`. Gunakan `--context-bin-dir` untuk lokasi lain.
- Siapkan `Fixture-Context-Circuit-2.6.0-sicepat.1.zip` dari paket rilis pendamping. Jika memakai ZIP final v0.6 P1 arsip, ekstrak entri `scaffold-ai-governance-sicepat/tools/onboarding/context-template.zip` ke lokasi di luar repo scaffold. Runner memvalidasi arsip dengan pin SHA-256 sebelum membuat workspace fixture.
- Ikuti prasyarat instalasi internal sebelum mulai offline. Run ini menggunakan cache Go baru, mematikan proxy dan unduhan toolchain, memakai Git lokal, serta tidak memerlukan Ruby, Docker, akses provider, token, atau paket Python tambahan.

## Jalankan

```sh
python3 tools/dry_run.py --context-template /lokasi/Fixture-Context-Circuit-2.6.0-sicepat.1.zip
```

Jika versi Go atau Context Circuit tersimpan di lokasi khusus, jalankan perintah yang sama dengan `--go /lokasi/bin/go` dan `--context-bin-dir /lokasi/bin`. `--output ./bukti-dry-run` menyimpan bukti pada direktori baru yang dipilih. Default memakai direktori sementara dan menampilkan path bukti. Gunakan direktori baru untuk setiap replay.

## Checklist hasil

| Tahap | Hasil yang harus sama di mesin lain | Bukti |
| --- | --- | --- |
| G1 · PRD | Checklist SOP dipetakan. Field belum terbukti, field salah dan bukti sintetis untuk gate live mendapat verdict yang sesuai | `G1-preflight.json`, log `policy-G1-*` |
| G2 · Intent–Plan | Intent dan Plan native tertaut. Approval Intent tanpa permintaan planning memberi Hold. Plan tanpa permintaan execute memberi Hold | `G2-intent.md`, `G2-plan.md`, `G2-workspace-check.json`, `policy-G2-*` |
| G3 · Build | Empat subtest gagal pada stub dan lulus pada kandidat. Format, vet, race dan build lulus. Rekam dua digest berbeda | `G3-TDD-red.json`, log job dan manifest A/B |
| G4 · Eval dan pemulihan | A lulus. B tetap ready tetapi gagal smoke. A dipulihkan dengan fingerprint yang sama serta acceptance ulang 20/20, 5/5 fallback dan satu uji penolakan akses | `G4-summary.json`, log smoke dan rollback, `G4-profile-exercises.json` |
| G5 · Keputusan | Bukti A untuk B memberi Hold. Kegagalan wajib B memberi No-Go. Sampel baseline dan ROI menghasilkan verdict pilot/rollout/hold/no-go sesuai skenario | `G5-decision.json`, `G5-baseline-roi.json`, `policy-G5-*` |

Bandingkan verdict, denominator, dan kecocokan fingerprint A sebelum serta sesudah rollback dalam tiap run. Commit, digest dan durasi dapat berbeda antar-mesin atau antar-run. Lampirkan `summary.json`, `timeline.json` serta log yang relevan saat review. Exit nonzero menandakan run perlu diperiksa.

Bukti G4 meliputi eksekusi retrieval sederhana dan simulasi evaluasi lima profil lain dari snapshot. GitLab dapat memakai referensi [CI/CD v0.6](ci/CI_CD.md) saat adopsi. Job dalam latihan menjalankan skrip lokal dan mengganti manifest aktif lokal. Seluruh rekaman keputusan dalam latihan adalah sintetis. Waktu rollback lokal memberi bukti pemulihan fixture.

Pin revisi dan checksum fixture tersedia di `tools/onboarding/context-template.revision` dan `tools/onboarding/context-template.sha256`. Bukti G2 mencatat kedua nilai tersebut. [Commit rujukan Context Circuit](https://gitlab.sicepat.tech/platform/context-circuit/-/tree/ca5887b63737f1bb90da984bb4872d68a06108a3)
