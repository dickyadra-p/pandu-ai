# Release Plan

**Rilis** {{REL-001}} · **Target** {{cluster AWS/Kubernetes dan waktu dengan zona}} · **Release owner/on-call** {{isi}}

| Artefak dan ketergantungan | Versi atau referensi |
| --- | --- |
| Kandidat yang lulus G4 | {{source commit final, image digest, revisi manifest, config perilaku, approval, report dan build provenance}} |
| Identitas target dan lock | {{environment, cluster/AWS account, namespace, workload, identitas operator, window, lock yang dipakai bersama deploy/rollback}} |
| Konfigurasi AI dan operasional | {{model/prompt/guardrail, workflow n8n, secret refs, runtime quota, feature flag}} |
| Skema, data dan backup | {{migration version, preflight, backup dan restore tervalidasi}} |
| Canary/traffic cohorts dan kanal komunikasi | {{segmen awal, batas trafik dan waktu hold, pengguna terdampak, siapa berkomunikasi}} |
| Kapasitas, biaya dan production validation | {{APP-ID/waktu/abort dari Capacity Plan atau N/A}} |
| Scope pilot, hipotesis dan syarat ekspansi | {{scope/window, stop rule, fallback, owner keputusan dan tanggal review outcome}} |

## Urutan eksekusi yang diisi operator

| Tahap | Owner | Tindakan dan verifikasi | Syarat lanjut dan bukti |
| --- | --- | --- | --- |
| Preflight | {{isi}} | {{G4/gate, provenance, state/fingerprint aktif dan target efektif, flag, izin, backup dan health dependensi}} | {{ID bukti, masa berlaku, hasil verifikasi ulang di bawah lock}} |
| Migrasi dan deploy minimum | {{isi}} | {{urutan yang kompatibel, staging dry run, job idempotency}} | {{isi}} |
| Pilot/canary | {{isi}} | {{smoke, sampling kualitas sumber, error, latency, biaya, akses, validasi prod yang disetujui}} | {{batas dan durasi, pembanding dan owner}} |
| Perluas rollout | {{isi}} | {{persentase/waktu per tahap, monitor cohort dan dampak}} | {{bukti outcome/quality, scope ekspansi dan APP-ID baru}} |
| Handover | {{isi}} | {{tiket/release notes, on-call, Outcome Review}} | {{bukti keadaan aktual}} |

## Bukti promosi

| Job promosi dan target | Fingerprint yang diotorisasi | Fingerprint aktual dan status | Scope/window, operator dan APP-ID |
| --- | --- | --- | --- |
| {{job, environment dan cohort}} | {{digest, versi perilaku, referensi G4/G5}} | {{hasil deploy, verifikasi dan status}} | {{operator dan keputusan eksplisit}} |

Runner MR, build, staging dan promosi memiliki scope akses sesuai tahapnya. Verifikasi artefak dari commit final sebelum staging dan cek kecocokan saat promosi. Rujuk [Standar Engineering](../governance/ENGINEERING_STANDARD.md).

## Pause, rollback, dan recovery

- Pemicu — {{cek batas produksi dan stop criteria sesuai metrik, termasuk efek yang tidak sah atau kualitas kritis}}
- Siapa berwenang — {{on-call/Infra, Security jika insiden, PIC bisnis}}
- Tindakan — {{matikan flag dan hentikan traffic/queue, cara memilih kandidat sebelumnya, fallback manusia, penanganan perubahan data yang sudah terjadi}}
- Restore — {{jika perlu, proses backup/restore, verifikasi integritas dan pertimbangan irreversible migration}}
- Rehearsal — {{lingkungan, tanggal, operator, waktu pulih/hasil, gap}}
- Kembali normal — {{kriteria health dan data, persetujuan melanjutkan, komunikasi dan evidence}}

| Langkah rehearsal | Fingerprint, waktu dan hasil aktual |
| --- | --- |
| A awal sehat | {{commit/digest, manifest/config/state, readiness dan smoke}} |
| B aktif dan kegagalan terdeteksi | {{fingerprint B, readiness, smoke, waktu deteksi, job dan scope}} |
| A kembali aktif dan diverifikasi | {{fingerprint aktual vs A, readiness dan smoke ulang, integritas state, recovery time vs ambang, operator dan job}} |

Pegang lock target hingga verifikasi sesudah mutasi selesai. Jika revisi aktif berubah dari baseline yang diotorisasi, hentikan job dan minta review ulang. Rollback yang gagal memicu fallback/escalation sesuai runbook. [Referensi GitLab dan rollback](../examples/ci/CI_CD.md)

Promosikan kandidat yang ditinjau berdasarkan image digest atau identitas artefak immutable yang setara. Jika produksi memakai fingerprint material berbeda, tahan promosi untuk meninjau ulang bukti dan approval.

Catat jalur pipeline resmi, proteksi lingkungan, dan pemegang akses. Tautkan keputusan [Go/No-Go](GO_NO_GO.md) serta prosedur harian dalam [Runbook](RUNBOOK.md).
