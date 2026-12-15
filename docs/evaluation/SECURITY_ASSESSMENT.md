# Security Assessment & Pentest Coordination

**Kandidat/revisi** {{isi}} · **Tier risiko** {{isi}} · **Owner Security** {{isi}} · **Data/Privacy reviewer** {{isi}}

## Review dan otorisasi

| Item | Isi |
| --- | --- |
| Applicability | {{scope, permukaan aplikasi/AI/tool, kontrol ASVS/GenAI yang relevan}} |
| Cakupan dan lingkungan | {{versi, service, endpoint yang disetujui, staging, batas dan pemilik aset}} |
| Keputusan pentest | {{required sesuai kebijakan/tier atau N/A dengan alasan dan persetujuan Security}} |
| Pentest yang dikelola Security | {{reviewer/penyedia sah, otorisasi tertulis, scope, window, batas, kontak dan keamanan bukti}} |
| Evaluasi proteksi AI | {{fixture sintetis terkurasi dan asersi terhadap kontrol input/output, akses, fallback dan human approval}} |
| Bantuan AI defensif | {{opsional, model yang disetujui bila dibutuhkan untuk review konfigurasi atau triase temuan teredaksi, verifikasi manusia}} |

Kontrol data yang diperiksa meliputi pemisahan identitas/tenant, secret management, retensi, akses tooling, redaksi, serta kontrak dan konfigurasi pemrosesan provider. Kandidat model alternatif untuk triase, termasuk keluarga DeepSeek jika diajukan, dicatat sebagai keputusan tooling terpisah dengan versi, asal artefak, isolasi, ketentuan data, dan persetujuan Security/Privacy. Otorisasi pentest berlaku untuk personel yang ditunjuk. Prompt fase ini menyiapkan review defensif, validasi kontrol yang sudah disetujui, dan pencatatan temuan.

## Kandidat repo GitHub untuk kontrol defensif

| Kandidat | Peran dalam pipeline |
| --- | --- |
| [Semgrep](https://github.com/semgrep/semgrep) | Analisis statis kode aplikasi dan aturan review |
| [OSV-Scanner](https://github.com/google/osv-scanner) | Pemeriksaan kerentanan dependensi/lockfile yang didukung |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | Pemeriksaan secret pada source dan riwayat yang diizinkan |
| [Trivy](https://github.com/aquasecurity/trivy) | Pemeriksaan image, SBOM dan salah konfigurasi Kubernetes/IaC yang didukung |

Pilih sesuai cakupan, versi yang disetujui, pemeliharaan, lisensi, cakupan bahasa, dan kebijakan data runner. Catat rule/config version, false positive dan bukti validasi. [OWASP ASVS](https://asvs.owasp.org/), [OWASP GenAI Security Project](https://genai.owasp.org/llm-top-10/)

| Finding ID | Kontrol dan dampak | Severity dan evidence teredaksi | Mitigasi/TASK dan owner | Hasil retest dan keputusan |
| --- | --- | --- | --- | --- |
| {{SEC-001}} | {{RISK/TEST-ID}} | {{severity dan referensi terbatas}} | {{isi}} | {{RUN-ID, status dan reviewer}} |
