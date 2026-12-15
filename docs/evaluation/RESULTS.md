# Evaluation Results

| Kandidat dan konteks | Nilai |
| --- | --- |
| Build, image, config dan schema | {{commit final, digest, provenance, environment, versi konfig/migrasi}} |
| AI dan fixture | {{model/prompt/guardrail/tool/dataset/eval version}} |
| Mode, baseline dan rubrik | {{synthetic/live, baseline ID/versi, segmen, holdout/hash, oracle dan rubrik}} |
| Reviewer dan window | {{peran, waktu dan zona}} |
| Referensi | {{link CI, UAT, dashboard, sanitized run report, scope/reviewer}} |

| Run ID | TEST-ID / R-ID | Target versi G2 | Nilai aktual dan sampel | Status | Bukti, keterbatasan, finding/retest |
| --- | --- | --- | --- | --- | --- |
| {{RUN-001}} | {{isi}} | {{threshold/acceptance}} | {{hasil atau kosong sebelum run}} | Not run | {{isi}} |

Status `Pass`, `Fail`, `Blocked`, `Not run`, `Skipped`, dan `N/A` dengan alasan dan reviewer. Untuk setiap check wajib, Not run atau Skipped berarti bukti belum tersedia. Catat job yang dipakai, test yang dijalankan, fingerprint dan reviewer. N/A hanya berlaku setelah review applicability. Simpan riwayat rerun. Catat pengaruh gap staging/prod terhadap kesimpulan dan bedakan bukti load test dari uji kontrol AI.

Hubungkan setiap hasil ke REQ/AC/TC, Plan/MR dan evidence yang dapat dibaca reviewer. Simpan video staging, screenshot atau data yang memuat identitas di lokasi terbatas. Bukti dari fingerprint berbeda perlu verifikasi ulang sebelum dipakai pada G4.

Di [Risk Register](../governance/RISK_REGISTER.md) kaitkan hasil dengan CTRL/PROF-ID. Laporkan jumlah kasus dan denominator untuk temuan kritis per segmen, keterbatasan bukti, serta data biaya atau penghematan bersih yang diukur. G4 hanya mengulas kandidat yang cocok dengan fingerprint hasil uji.

Rujuk [Standar Engineering](../governance/ENGINEERING_STANDARD.md). Catat retest pada fingerprint yang akan dipromosikan setelah perbaikan blocker.

Simpan observasi readiness dan hasil smoke fungsional sebagai bukti terpisah. Untuk rollback, tautkan bukti A awal, kegagalan B dan hasil A pulih. Rujuk ID bukti, mode dan target pada [kontrak bukti gate](../governance/GATE_EVIDENCE.md).

## Hasil evaluasi per profil

| PROF-ID / TEST-ID | Segmen, sampel dan trial | Baseline / ambang / aktual | Kasus kritis dan hasil | Status, keterbatasan dan bukti |
| --- | --- | --- | --- | --- |
| {{profil yang dipicu}} | {{n/N, segmentasi dan jumlah trial}} | {{termasuk delta terhadap baseline}} | {{jumlah dan dampak}} | {{RUN-ID, reviewer, gap, retest}} |

## Ringkasan untuk G4

- Coverage requirement, audit, dan test wajib — {{isi dan tautkan traceability}}
- Penerimaan user/UAT dan hasil model — {{isi}}
- Kapasitas dan batas yang diketahui — {{isi}}
- Findings yang belum selesai dan status risiko — {{isi}}
- Rekomendasi teknis — {{Ready/Blocked, dengan alasan dan bukti}}
- Persetujuan manusia setelah review — {{APP-ID}}
