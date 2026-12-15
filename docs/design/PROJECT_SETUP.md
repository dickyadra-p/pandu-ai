# Project Setup dan Code Guidelines

**Owner** {{isi}} · **Status** {{Draft/In Review}}

## Struktur repo dan bootstrap

{{Catat struktur nyata dan template dari aset resmi. Tulis pohon repo yang dipilih, modul, file konfigurasi, lokasi CI, test, ownership, dan referensi aset. Dedikasikan README untuk langkah yang betul-betul bisa dijalankan.}}

| Target | Keputusan/versi | Cara verifikasi dan owner |
| --- | --- | --- |
| Go/Python/React | {{versi SDK/runtime, package manager, lockfile}} | {{perintah/CI}} |
| Pustaka dan scaffold resmi | {{referensi dan versi, rujuk Project Context}} | {{konfirmasi owner}} |
| Configuration dan data lokal | {{env keys, pengelolaan secret, fixture sintetis}} | {{setup/repro}} |
| CI dan review | {{format, syntax/type, lint, unit/integration/e2e, eval smoke, scans}} | {{checks wajib dan owner}} |
| Artefak dan environments | {{build reproducible, image digest, local/staging/prod, feature flags, secret per env}} | {{ref deployment/pipeline}} |

## CI/CD dan lingkungan verifikasi

| Tahap | Check, izin dan bukti yang dipilih |
| --- | --- |
| MR | {{required checks, jenis artefak, repo rules, reviewer, runner tanpa akses produksi, hasil traceability dan test}} |
| Build kandidat | {{pipeline commit final, toolchain, lockfile, image/artefak digest, provenance dan penyimpanan laporan}} |
| Staging | {{job dengan kandidat yang sama, integration/eval/audit/UAT, aturan data uji, reviewer dan rujukan G4}} |
| Promosi | {{scope dan window, operator, protected environment sesuai instalasi, validasi fingerprint, bukti G5 dan rollback}} |

Rujuk [Standar Engineering](../governance/ENGINEERING_STANDARD.md) dan petakan check ke [Test Plan](../evaluation/TEST_PLAN.md). Bedakan check wajib, tambahan sesuai profil dan N/A yang disetujui. Terapkan akses minimum pada runner dan identitas deployment.

## Profil Go jika dipilih

- **Siboy** untuk satu bounded context. Periksa root query dan migrasi yang berlaku, CLI pin serta `go.mod`.
- **Simona** untuk beberapa bounded context dalam satu deployable. Catat pin template dan CLI Siboy terpisah. Di setiap modul, rujuk `sidal.yaml`, DDL/SQL sumber, dan batas komunikasi antar-modul melalui event.
- **Sidal** untuk review dan code generation. Gunakan input SQL/DDL dan versi generator repo tersebut. Catat versi `mockgen` sesuai modul mock dan setup repo bila ada directive generator. Verifikasi drift pada checkout bersih serta bukti tahap compile/test.
- **Silib** mengikuti modul serta versi di `go.mod` dan digunakan sesuai kebutuhan observability, storage, cache atau event.

Kedua starter Go yang ditelaah membawa adapter MariaDB/MySQL. Pilihan PostgreSQL atau MongoDB perlu bukti adapter dan integration checks tersendiri.

## Do's dan don'ts

| Praktik yang digunakan | Pola yang harus direview atau diperbaiki |
| --- | --- |
| Batas domain dan kontrak antarmodul eksplisit, reuse library resmi | Fungsi bercabang dalam, spaghetti control flow, siklus dependensi, duplikasi policy |
| Penamaan sesuai domain, fungsi fokus, test terhadap error path dan retry | Dead code, abstraksi tanpa pemanggil, exception yang menelan error, retry tanpa batas |
| Go menangani context/error, Python dengan typing/lint sesuai repo, React dengan komponen Design System | Hard-coded credential, endpoint atau prompt policy tersebar, bypass lint tanpa alasan |
| Catat versi model/prompt/config, gunakan fixture dan logging teredaksi | PII, credential, dan isi prompt/output produksi mentah pada log/fixture |
| Validasi input, kontrak output, dan permission sebelum efek samping | Output LLM langsung memanggil tools atau mengubah data tanpa kontrol yang ditetapkan |
| Migrasi yang kompatibel, jobs idempoten, timeout eksplisit | Ketergantungan pada urutan deploy yang tidak diuji, dead feature flags dan rollback yang rapuh |

{{Sepakati aturan lint, pengecualian, dan bukti yang diharapkan di review. Turunkan check debt ke [Audit](../evaluation/AUDIT.md). Salin langkah onboarding terverifikasi ke [README](../../README.md).}}
