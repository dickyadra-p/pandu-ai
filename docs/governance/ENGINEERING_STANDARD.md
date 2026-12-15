# Standar engineering dari PR sampai rilis

Gunakan standar ini bersama [kontrol minimum dan profil](CONTROL_PROFILES.md). Pilih tool dan suite yang cocok untuk artefak proyek. Tautkan setiap check yang wajib ke requirement atau kontrol, kandidat, hasil, dan reviewer. PRD resmi tetap melalui SOP-PM-001. Intent dan Plan tetap mengikuti [Context Circuit](INTEGRATION.md).

## Security-focused engineering

- **Rancang untuk batas kepercayaan.** Identifikasi pengguna/tenant, data, akses provider, model, retrieval, workflow/tool, penyimpanan dan tujuan log. Tentukan siapa yang boleh membaca, menyetujui, atau memicu efek samping. Review kegagalan yang bisa merugikan pengguna, bocor ke domain lain atau membuat pemulihan sulit.
- **Terapkan kontrol di tempat tindakan terjadi.** Service atau worker memvalidasi identitas, hak akses, scope dan versi yang disetujui sebelum menulis atau memanggil tool. Perlakukan input, dokumen, dan output model sebagai data yang perlu divalidasi. Untuk aktivitas yang bisa diulang, tentukan idempotensi, batas ulang, timeout dan fallback.
- **Batasi akses build dan runtime.** Pisahkan identitas build, staging, dan production. Runner MR memakai izin minimum tanpa credential produksi. Catat boundary tenant, redaksi, retensi, provenance dan versi komponen yang memengaruhi perilaku. Simpan payload sensitif di lokasi yang diotorisasi.
- **Buat perubahan yang bisa diverifikasi.** Ikuti code guidelines repo, kontrak modul, dan sumber generated code. Gunakan migrasi kompatibel bila berlaku dan catat langkah pemulihan schema/data. Selaraskan Plan, test dan dokumentasi ketika perilaku berubah. [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) · [OWASP ASVS](https://asvs.owasp.org/) · [OWASP GenAI Security Project](https://genai.owasp.org/llm-top-10/)

## TDD dan evaluasi AI

1. **Red** — Turunkan acceptance criterion dan failure path ke test. Tunjukkan assertion gagal karena perilaku belum terpenuhi. Untuk bug atau temuan terkonfirmasi, buat uji regresi yang menguji invariant kontrol dengan fixture dummy. Simpan rujukan run atau test pada MR.
2. **Green** — Terapkan perubahan minimum sampai test lulus. Uji jalur normal dan penolakan untuk kontrol yang relevan. Untuk efek samping, periksa perubahan state yang terjadi dan yang harus tetap kosong.
3. **Refactor** — Rapikan implementasi tanpa mengubah kontrak. Jalankan ulang unit test dan contract test. Gunakan integration test pada boundary yang berubah. Pastikan penggunaan mock tidak menggantikan uji database, queue, broker, atau provider yang diwajibkan oleh profil.
4. **Evaluasi AI** — Bekukan rubrik, threshold, dataset, sample dan definisi kasus kritis sebelum menilai kandidat. Pisahkan fixture untuk test deterministik dari holdout penilaian kualitas. Catat kasus gagal per segmen, denominator, kepercayaan yang dapat ditarik dari sampel, dan fallback.

Contoh **AC-012.1** untuk agent draf internal. Tanpa persetujuan pada versi draf yang berlaku, service menolak penyimpanan dan jumlah item antrean tetap nol. Persetujuan yang valid menghasilkan satu draf. Dua retry dengan identitas aksi yang sama menghasilkan satu draf. Gunakan identitas dan payload sintetis untuk test lokal.

## Pemeriksaan wajib dan pemeriksaan sesuai profil

| Cakupan | Check | Bukti yang disimpan |
| --- | --- | --- |
| Setiap perubahan | Review rekan dan traceability ke PRD/acceptance serta Intent/Plan. Jalankan validasi perubahan, regresi perilaku yang terdampak, dan pemeriksaan secret pada perubahan. Gunakan format/lint, type/syntax/compile serta test otomatis yang sesuai jenis artefak | MR, reviewer, commit, daftar check, hasil, skip dan temuan |
| Artefak runtime dan dependensi | Uji build, lockfile/dependency dan scanning defensif yang dipicu jenis perubahan. Promosikan artefak immutable. Simpan inventaris dependensi, misalnya SBOM bila relevan, dan provenance yang dipersyaratkan | Job build, commit, digest, tool/versi, hasil scan serta rujukan inventaris |
| PROF-DATA | Schema/kontrak, lineage, kualitas/freshness, isolation pada akses, idempotensi rerun dan split atau drift bila melatih model | Versi sumber, query/test, cakupan, hasil negatif dan owner |
| PROF-GEN | Output schema, regresi prompt, rubric/holdout, kasus kritis, fallback dan biaya per hasil | Dataset/prompt/model version, denominator, skor per segmen dan error kritis |
| PROF-RAG | Hak akses sumber sampai retrieval/output, isolasi cache dan tenant, versi indeks, sitasi, dan penghapusan bila berlaku | Test keberhasilan dan penolakan dengan identitas sintetis, serta regression run |
| PROF-ACTION | Authorization di jalur tulis, approval pada versi yang berlaku, input validation, retry/idempotensi, audit event dan stop | Unit/contract plus integration sesuai risiko, bukti perubahan state dan rehearsal pause/fallback |
| PROF-SENSITIVE | Data minimization, log redaction, review penyedia dan izin data, retensi, serta reviewer domain | Keputusan pemilik data/Security, redacted checks, konfigurasi yang dinilai dan bukti persetujuan |
| PROF-EXPOSURE | QA dan UAT sesuai persona, aksesibilitas bila ada UI, kapasitas, canary serta recovery | Hasil per cohort, dashboard, batas operasi dan rehearsal |
| Sidal, Siboy atau Simona | Review DDL/SQL, regenerasi dengan CLI terpin, diff generated code di CI, serta checks boundary dan event Simona jika relevan | Job review/generate, versi tool, hasil diff, suite dan skip yang terkait |

Tahap G2 menetapkan mana yang wajib sebelum merge dan mana yang wajib sebelum rilis. Jika profil berlaku, pemeriksaannya jatuh tempo pada gate terkait. N/A membutuhkan alasan dan review. **Not run** atau **Skipped** menandakan belum ada bukti, meski job lain lulus. Scanner tidak menggantikan review terhadap kredensial, otorisasi, privasi atau efek samping.

## Audit defensif dan penutupan temuan

Isi daftar cakupan untuk boundary yang diperiksa, metode, hasil, gap, dan reviewer. Catat kandidat, bukti teredaksi, pengguna/asset terdampak, kontrol yang seharusnya berlaku dan mitigasi. Bedakan **temuan keamanan**, **bug**, dan **gap kontrol atau bukti**. Gunakan status **Needs validation**, **Confirmed**, **Rejected** atau **Resolved** dengan alasan. Gunakan source/config review dan test kontrol pada fixture yang diizinkan. Untuk temuan terkonfirmasi, sertakan fix, test regresi dan retest pada kandidat yang dipromosikan.

Contoh. UI mengecek approval, tetapi source review menemukan jalur workflow yang memakai pemeriksaan berbeda. Catat Needs validation. Jika fixture mengonfirmasi draf tercatat tanpa approval yang valid, klasifikasikan sebagai kegagalan kontrol wajib untuk kandidat itu. Setelah service memakai pemeriksaan yang sama, verifikasi test regresi dan retest sebelum Resolve. Koordinasi pentest tetap mengikuti otorisasi Security. [Audit](../evaluation/AUDIT.md) · [Security Assessment](../evaluation/SECURITY_ASSESSMENT.md)

## CI/CD dan bukti tiap gate

| Tahap | Jalur dan syarat lanjut | Bukti yang diperiksa |
| --- | --- | --- |
| G1 · Scope | PM menautkan PRD resmi, owner, batas data/aksi, outcome dan profil awal | PRD@revisi, baseline, keputusan scope, rujukan persetujuan bisnis/IT yang berlaku |
| G2 · Design | Tinjau Plan yang telah dipresentasikan, threat model, kriteria test dan checks sesuai profil. Permintaan execute tetap mengikuti alur native | Intent/Plan ID, aliran data, kontrol ke TEST-ID, ambang dan reviewer |
| G3 · PR, merge dan build kandidat | Check wajib MR dan review rekan untuk source yang ditinjau. Build kandidat dari commit final pada jalur build berizin dan simpan identitas artefak | MR, commit final, URL job, hasil TDD/regresi dan scan yang berlaku, reviewer, digest, versi komponen |
| G4 · Staging | Gunakan kandidat dari G3. Jalankan checks release yang disepakati, eval, audit/retest, UAT, kapasitas dan recovery sesuai profil | Fingerprint kandidat, dataset/revisi, G2 threshold, RUN-ID, audit termasuk gap, UAT dan persetujuan G4 |
| G5 · Promosi | Periksa kecocokan fingerprint G4, eligibility scope, bukti nilai, dan readiness operasional. Release owner menjalankan promosi yang diotorisasi. Canary atau pilot tunduk pada batas yang disetujui | Keputusan manusia, scope/window, release job, digest aktual, approval, penanggung jawab stop, fallback dan bukti rehearsal |

Secara praktis, simpan **commit final, identitas artefak/digest, versi konfigurasi perilaku, model/prompt/tool/indeks/schema bila berlaku, lingkungan, check ID, status, rujukan job/artefak, tanggal dan reviewer**. Untuk evaluasi, tambah versi dataset/rubrik dan denominator. Nilai konfigurasi per lingkungan yang memang berbeda didokumentasikan dengan dampaknya. Perubahan material yang membuat kandidat berbeda dari yang dinilai menahan promosi untuk validasi ulang.

Gunakan [matriks bukti per transisi](GATE_EVIDENCE.md) untuk memeriksa kandidat dan approval. Pada job staging atau promosi, cocokkan target aktual serta kondisi awal, jalankan readiness dan smoke fungsional secara terpisah, lalu simpan bukti dalam boundary operasi yang sama. [Referensi CI/CD dan rollback](../examples/ci/CI_CD.md)

Di GitLab, jalankan check MR pada scope perubahan dan periksa commit gabungan atau commit final sebelum membangun kandidat. Pisahkan runner dan izin per tahap. Pakai kontrol environment produksi sesuai kemampuan instalasi organisasi. Promosikan digest yang diuji. Hanya operator yang berwenang memutuskan tindakan deploy, menghentikan canary dan menjalankan rollback. [GitLab MR pipelines](https://docs.gitlab.com/ci/pipelines/merge_request_pipelines/) · [GitLab Deployment approvals](https://docs.gitlab.com/ci/environments/deployment_approvals/) · [SLSA Build Provenance](https://slsa.dev/spec/v1.2/build-provenance)

Gunakan **No-Go** bila kontrol wajib terverifikasi gagal pada kandidat dan scope yang diajukan. Bukti wajib yang hilang, dilewati, usang atau milik kandidat lain menghasilkan **Hold**. Ketidakpastian manfaat dapat dinilai dengan pilot terbatas setelah kontrol dan syarat operasi pilot terpenuhi. Rekomendasi agent tetap terpisah dari persetujuan manusia di [Go/No-Go](../deploy/GO_NO_GO.md).
