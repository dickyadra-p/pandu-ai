# Runbook Operasi AI

**Service owner dan on-call** {{isi}} · **Eskalasi** {{Infra, Business, Security/Privacy}} · **Dashboard dan alert** {{tautan aman}}

| Sinyal | Ambang dan window | Penyelidikan awal dan mitigasi | Owner/jalur eskalasi |
| --- | --- | --- | --- |
| Latency, error, queue, saturasi dan dependency | {{SLO, p95/p99, error/timeout, backlog}} | {{cek dashboard, pause, fallback atau rollback}} | {{isi}} |
| Kualitas, drift, adopsi, koreksi dan fallback | {{sampling dan batas per segmen}} | {{triase, audit hasil teredaksi, freeze versi}} | {{isi}} |
| Biaya dan quota | {{batas biaya per unit/harian, RPM/TPM}} | {{rate limiting, batasi cohort, fallback yang disetujui}} | {{isi}} |
| Akses, side effect, dan privasi | {{kejadian/alert dan tingkat dampak}} | {{deny/disable, preserve bukti terproteksi, eskalasi sesuai kebijakan}} | {{isi}} |

## Saat insiden

{{Siapa menerima dan mengklasifikasi alert, siapa boleh menonaktifkan aksi/fitur, fallback untuk pengguna, bukti minimal, jalur komunikasi/Privacy, konfirmasi pulih, dan postmortem. Gunakan langkah rollback yang direhearsal.}}

Untuk rollback, operator mencatat pemicu dan waktu deteksi, memeriksa target efektif dan fingerprint aktif di bawah lock bersama, lalu memilih baseline yang terotorisasi. Gunakan strategi recovery yang disepakati jika ada perubahan state. Tutup recovery setelah fingerprint, readiness, smoke, dan integritas data yang berlaku diperiksa. Catat waktu pulih, dampak tersisa dan keputusan melanjutkan. Jika verifikasi gagal, jalankan fallback dan eskalasi. [Release Plan](RELEASE_PLAN.md) · [Referensi CI/CD dan rollback](../examples/ci/CI_CD.md)

## Perawatan

{{Jadwalkan review akses, biaya, quota, kualitas data, model/prompt, versi provider dan dependency, secret rotation serta backup/restore. Untuk penghentian, tetapkan owner, komunikasi, pembekuan aksi, penghapusan sesuai retensi, pencabutan akses, arsip audit, dan penutupan inventaris.}}
