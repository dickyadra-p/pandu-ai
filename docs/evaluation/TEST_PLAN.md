# Evaluation Test Plan

**Owner/reviewer** {{isi}} · **Kandidat** {{commit/image/model/prompt/config/dataset revision}} · **Staging** {{referensi dan gap dari prod}}

| Area | Verifikasi yang direncanakan | Dasar penerimaan |
| --- | --- | --- |
| Checks lokal dan CI | Syntax/compile, format, type check, linter, unit tests per bahasa, build dan artifact reproducibility | {{commands di repo, CI dan R-ID}} |
| Integrasi dan regresi | DB/migration, S3, Redis, Snowflake/n8n/model bila dipakai, API contract, E2E, timeout/retry/fallback | {{TEST-ID dan penerimaan}} |
| Model dan agent | Metrik per tugas, abstain/handoff, kualitas sumber/format, test validasi ACL/control dari data sintetis, failure dependency, biaya | [Evaluation Design](../design/EVALUATION.md) |
| Performance dan stress | Baseline, p50/p95/p99, throughput, error/drop, queue, saturasi, cost, kapasitas/failover | [Capacity Plan](CAPACITY_PLAN.md) |
| Security dan privasi | Code/config review, scanning defensif, validasi kontrol, laporan pentest dari Security jika diwajibkan | [Security Assessment](SECURITY_ASSESSMENT.md) |
| QA UI/UX dan UAT | Alur bisnis, state loading/empty/error/success, izin, akurasi status AI, responsif, keyboard/fokus/kontras, Design System dan feedback | [UI/UX Plan](../design/UI_UX_PLAN.md) dan acceptance PRD |
| Audit dan recovery | Security, fitur, UI/UX, architecture, documentation dan technical debt. Rehearsal rollback, backup/restore bila berlaku | [Audit](AUDIT.md), [Release Plan](../deploy/RELEASE_PLAN.md) |

| Test ID | Requirement/risiko | Env, versi dan fixture | Langkah atau suite referensi | Expected / ambang | Owner & blocking |
| --- | --- | --- | --- | --- | --- |
| {{TEST-001}} | {{R-ID, RISK-ID}} | {{isi}} | {{test/function/journey}} | {{threshold dari G2}} | {{isi}} |

## Matriks check, tahap dan bukti

| CTRL/PROF-ID serta REQ/AC | Check atau TEST-ID | Jenis dan gate | Kriteria dan lingkungan | Owner/reviewer serta rujukan hasil |
| --- | --- | --- | --- | --- |
| {{kontrol minimum atau profil yang dipicu}} | {{test, scan, audit atau UAT}} | {{wajib sebelum merge/wajib sebelum G4/N/A ditinjau}} | {{ambang G2, fixture/holdout dan environment}} | {{run/log/APP atau Pending}} |

Untuk perubahan deterministik, rekam test red yang gagal karena perilaku belum ada, green pada perubahan minimum dan regresi setelah refactor. Gunakan fixture dummy untuk jalur izin, penolakan, retry dan state. Untuk kualitas AI, pisahkan fixture deterministik dari holdout berversi dan catat kasus kritis per segmen. Lihat [Standar Engineering](../governance/ENGINEERING_STANDARD.md).

Turunkan minimal satu check dan satu kasus kegagalan yang relevan untuk tiap profil aktif dari [rancangan evaluasi](../design/EVALUATION.md). Catat pembanding, versi fixture atau holdout, ambang per segmen, kasus kritis, oracle, jumlah trial dan aturan retest pada rekaman TEST-ID.

Tautkan TEST-ID ke REQ/AC/TC resmi dan Plan yang mengubah perilaku. Jika ada React/UI, rujuk Gezit DLS dan review UX. Saat rekaman UAT diperlukan, gunakan hasil staging dari `sicepat-qa:qa-video-uat` atau bukti equivalent yang disetujui. Untuk Sidal/Simona, uji drift generator dan boundary serta event yang relevan.

Turunkan pemeriksaan wajib dari [kontrol minimum dan profil](../governance/CONTROL_PROFILES.md) serta Risk Register. Sertakan penolakan akses, kegagalan, dan fallback yang relevan. Rekam kriteria lulus dan sample sebelum menjalankan kandidat.

Untuk area N/A, catat alasan dan reviewer. Siapkan bukti keluaran yang teredaksi. Catat hasil gagal, blocked, serta rerun dengan kandidat/versi masing-masing di [Results](RESULTS.md).
