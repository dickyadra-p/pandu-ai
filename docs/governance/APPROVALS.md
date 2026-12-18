# Approval Log

Mulai dengan status `Pending`. Rekam satu entri per approver dan satu ringkasan per gate. Simpan revision dokumen atau kandidat yang ditinjau, keputusan yang bisa diverifikasi, dan waktu dengan zona. Persetujuan harus merujuk ke evidence yang masih berlaku. Jika kandidat atau syarat berubah material, tandai keputusan lama `Superseded` dan buat entri baru.

| Gate | Kandidat atau revisi | Status | Ringkasan keputusan dan Approval ID |
| --- | --- | --- | --- |
| G1 · Discovery | {{commit/revisi}} | Pending | {{isi}} |
| G2 · Design | {{commit/revisi}} | Pending | {{isi}} |
| G3 · Build | {{commit/digest}} | Pending | {{isi}} |
| G4 · Evaluation | {{commit/digest}} | Pending | {{isi}} |
| G5 · Deploy | {{commit/digest}} | Pending | {{isi}} |

| Approval ID | Gate dan revision | Approver dan peran | Keputusan dan waktu | Bukti persetujuan dan evidence review | Kondisi, due date, follow-up |
| --- | --- | --- | --- | --- | --- |
| {{APP-001}} | {{isi}} | {{isi}} | {{Pending/Approved/Blocked/Superseded}} | {{MR/tiket/referensi yang sah}} | {{isi}} |

| ID bukti | Mode dan target | Waktu berlaku | State dan rujukan resmi |
| --- | --- | --- | --- |
| {{ID check atau keputusan}} | {{synthetic/live, project, environment, scope, revisi/fingerprint}} | {{observed_at, expires_at dengan zona}} | {{current/revoked/superseded, actor, reviewer, source_ref}} |

Gunakan [kontrak bukti gate](GATE_EVIDENCE.md) untuk record per check dan keputusan. Catat picu pencabutan atau penggantian pada histori dan gunakan snapshot yang masih berlaku saat review. Approval pada scope atau fingerprint yang berubah material perlu dikonfirmasi kembali.

Untuk G1, tautkan PRD ID dan versi, Doc/Registry serta bukti sign-off bisnis/IT. Catat approval Intent dan permintaan planning/execute sebagai keputusan tersendiri di Context Circuit, lalu referensikan keputusan yang terkait. Untuk G3–G5 simpan fingerprint yang ditinjau, termasuk commit/digest serta config, model, prompt, dataset evaluasi atau guardrail sesuai applicability.

Di G5, catat hasil keputusan manusia, scope pilot atau rollout, window, fingerprint, syarat dan bukti yang mendasarinya. Rekomendasi agent disimpan di [Go/No-Go](../deploy/GO_NO_GO.md). Pilot dan ekspansi mempunyai keputusan serta scope masing-masing.

Pada G3 tautkan reviewer dan CI/build dari commit final. Pada G4 simpan RUN, audit/retest, dan UAT untuk fingerprint yang sama. Pada G5 catat scope, fingerprint dan otorisasi operator, serta tautkan bukti pelaksanaan ketika tersedia. [Standar Engineering](ENGINEERING_STANDARD.md).

Kelola persetujuan khusus operasi seperti validasi beban produksi di [Release Plan](../deploy/RELEASE_PLAN.md) dan [Capacity Plan](../evaluation/CAPACITY_PLAN.md), dengan referensi persetujuan dan batas yang sama. Aturan per gate ada di [Workflow](WORKFLOW.md).

Gunakan [kontrak verifikasi approval](APPROVAL_VERIFICATION.md) untuk memeriksa sumber, wewenang, target, masa berlaku dan status terkini. Agent mengusulkan; pemegang mandat memutuskan.
