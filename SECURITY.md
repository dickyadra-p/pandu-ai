# Security Policy

**Security owner dan kanal privat** {{isi sesuai kanal SiCepat yang disetujui}}  
**Kontak incident/on-call dan waktu tanggap** {{isi atau tautkan kebijakan internal}}  
**Komponen/versi yang didukung** {{isi}}  

Laporkan temuan melalui kanal privat dengan ringkasan, lingkungan, versi, komponen, dampak semampunya, waktu, dan tautan bukti teredaksi. Simpan bukti sensitif pada lokasi terbatas. Untuk dugaan insiden, aktifkan [Runbook](docs/deploy/RUNBOOK.md) dan hubungi on-call serta Security/Privacy sesuai dampak.

## Kontrol akses dan data

- Gunakan identitas layanan terpisah per lingkungan dan akses minimum. Kelola credential lewat mekanisme secret management resmi.
- Simpan fixture sintetis/tersanitasi. Saring data pribadi dan secret dari payload provider, log, artefak CI, dan output agent sesuai kontrol yang disetujui.
- Gunakan tool allowlist, validasi struktur output, batas biaya, dan review/approval manusia sesuai risiko. Catat tindakan atau penolakan yang relevan.
- Dokumentasikan baseline dan perubahan kontrol di [Risk Register](docs/governance/RISK_REGISTER.md) dan [Security Assessment](docs/evaluation/SECURITY_ASSESSMENT.md).

Gunakan rujukan yang dapat diverifikasi untuk persetujuan data, juga untuk temuan audit, retest, kandidat dan pemilik mitigasi. Terapkan kebijakan akses yang sama pada artefak QA staging.

Sebelum perubahan menyentuh akses atau jalur aksi, rujuk trust boundary, kontrol yang diubah, reviewer, dan test defensif dalam [Standar Engineering](docs/governance/ENGINEERING_STANDARD.md). Petakan temuan yang sudah dikonfirmasi, masih perlu validasi, atau sudah diperbaiki ke bukti teredaksi dan hasil retest.

## Review dan pentest

Security menetapkan applicability, pemilik, scope, environment, jendela, aturan pelaksanaan, pengelolaan bukti, dan penandatangan hasil. Pentest jika diperlukan dipimpin personel yang ditunjuk dan memiliki otorisasi tertulis. Agent membantu review kode atau konfigurasi yang diberikan, triase temuan teredaksi, dan rencana verifikasi mitigasi. Referensi tools CI defensif ada di [Security Assessment](docs/evaluation/SECURITY_ASSESSMENT.md).
