# Release Audit

**Kandidat** {{commit/digest}} · **Reviewer** {{isi}} · **Tanggal** {{isi}}

| Area | Cakupan inspeksi | Referensi |
| --- | --- | --- |
| Security & Privacy | Kontrol, akses, data provider, log, secret, supply chain, findings dan retest | [Security Assessment](SECURITY_ASSESSMENT.md) |
| Fitur & AI | Acceptance PRD, kebutuhan operasional, fallback, biaya, ketepatan dan batas AI | [Test Plan](TEST_PLAN.md), [Evaluation Design](../design/EVALUATION.md) |
| UI/UX | Design System, aksesibilitas/responsif, failure states, validasi UAT, label/override AI | [UI/UX Plan](../design/UI_UX_PLAN.md) |
| Architectural debt | Coupling, boundary kabur, siklus dependensi, perbedaan implementasi vs desain, scaling/rollback | [Architecture](../ARCHITECTURE.md) |
| Documentation debt | Langkah README tidak jalan, kontrak API/ERD berbeda, prompt dan config tanpa versi, owner atau tautan bukti hilang | [Project Setup](../design/PROJECT_SETUP.md) |
| Technical debt | Spaghetti control flow, dead code, duplikasi, kompleksitas, query boros, silent errors, absennya guardrail/backpressure dan test penting | [Code Guidelines](../design/PROJECT_SETUP.md) |

## Cakupan dan temuan

| Unit atau CTRL/PROF-ID | Boundary, kandidat dan metode | Status coverage | Bukti, gap dan reviewer |
| --- | --- | --- | --- |
| {{kontrol atau area fitur/debt}} | {{commit/digest, path/config dan pemeriksaan defensif}} | {{diperiksa, needs validation atau N/A ditinjau}} | {{referensi teredaksi, scope atau keterbatasan}} |

| Finding ID dan jenis | Scope, subjek atau data terdampak | Rujukan dan status | Dampak dan blocker | Owner, perbaikan dan tenggat | Retest dan reviewer |
| --- | --- | --- | --- | --- | --- |
| {{AUD-001, keamanan/bug/gap kontrol}} | {{boundary serta data, pengguna atau aksi}} | {{source/config/evidence, Needs validation/Confirmed/Rejected/Resolved}} | {{severity, kontrol wajib dan akibat}} | {{TASK/EXC dan rencana}} | {{TEST/RUN, id fingerprint dan review}} |

Butuh bukti yang sah untuk mengonfirmasi dampak. Gunakan source/config review dan asersi kontrol dengan fixture yang diizinkan. Tautkan penutupan ke fix dan hasil retest pada kandidat rilis. Catat bagian yang belum ditinjau sebagai gap coverage. Rujuk [Standar Engineering](../governance/ENGINEERING_STANDARD.md).

Kaitkan temuan material ke [Risk Register](../governance/RISK_REGISTER.md) dan kandidat yang terdampak. Definisikan blocker sesuai gate dan threshold. Catat alasan dan persetujuan penundaan lewat workflow yang berlaku.
