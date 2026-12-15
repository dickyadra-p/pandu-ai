# Referensi CI/CD dan pemulihan

[Contoh YAML GitLab](gitlab-ci.example.yml) menyediakan job tersembunyi yang dapat diperluas oleh repo proyek. Tim proyek menyiapkan adapter, runner, protection rules, dan binding environment sebelum mengaktifkan job. Cocokkan versi dan kemampuan instalasi GitLab saat adopsi. [GitLab manual jobs](https://docs.gitlab.com/ci/jobs/job_control/) · [GitLab resource groups](https://docs.gitlab.com/ci/resource_groups/)

| Jalur | Perilaku yang harus disediakan adapter |
| --- | --- |
| MR · `verify_project` | Jalankan checks dan review sesuai scope MR. Runner MR memakai akses minimum. Simpan hasil dan identitas revision yang ditinjau |
| Evaluasi profil · `.scaffold_evaluate_profiles` | Jalankan runner suite yang terkunci pada manifest proyek. Simpan laporan status G4 dan rekomendasi Go/No-Go bersama bukti per suite |
| Commit final · `build_immutable` | Review dan check ulang pada commit final jika belum dicakup. Build sekali di runner berizin. Simpan commit, digest OCI atau identitas immutable setara, provenance, manifest dan versi config. Promosi menggunakan manifest resmi beserta identitas artefak itu |
| Staging · `release_adapter stage` | Resolusi target dan identitas operator dari sumber tepercaya. Validasi bukti `stage`. Di bawah lock, cocokkan kandidat dan status target terkini, lalu apply melalui satu jalur yang disetujui. Verifikasi digest aktif, readiness dan smoke sebelum menutup job. Simpan hasil G4 dengan fingerprint yang diamati |
| Promosi · `release_adapter promote` | Validasi `promote`, approval target/window, dan pemetaan bukti G4 ke target yang diajukan. Jalankan keputusan pemilik dalam scope yang tercatat. Simpan target dan fingerprint aktual |
| Pemulihan · `release_adapter rollback` | Validasi `rollback` untuk baseline yang dipilih dan insiden atau rehearsal terkait. Job dapat dipicu terpisah dari job kandidat gagal. Di bawah lock yang sama, pastikan state aktif masih sesuai insiden, lalu pulihkan dan verifikasi baseline |

## Job evaluasi profil offline

Aktifkan job tersembunyi `.scaffold_evaluate_profiles` dari `.gitlab-ci.yml` proyek. Runner job membutuhkan Python 3.9+ dan manifest serta capture yang sudah tersedia lokal di checkout atau artifact job sebelumnya.

```yaml
include:
  - local: /docs/examples/ci/gitlab-ci.example.yml

evaluate_profiles:
  extends: .scaffold_evaluate_profiles
  variables:
    SCAFFOLD_EVAL_PROJECT: ci/evaluation/project.json
```

Isi `SCAFFOLD_EVAL_PROJECT` dengan manifest yang disepakati pada scope proyek. Kunci fingerprint kandidat dan pilihan suite sesuai [kontrak evaluasi profil](../PROJECT_EVAL_OFFLINE.md). Jika capture dipasok job sebelumnya, definisikan dependensi dan pengambilan artifact sesuai pipeline proyek. Job berhenti jika path manifest belum diberikan.

| Exit job | Arti |
| --- | --- |
| 0 · Pass CI | Runner menghasilkan rekomendasi Go pada fixture yang lengkap. Persetujuan rilis tetap melalui alur pemilik keputusan. |
| 2 · Hold | Bukti wajib belum lengkap, tidak cocok, atau target belum dapat divalidasi. |
| 3 · No-Go | Bukti yang cocok dengan target menunjukkan kontrol atau nilai yang diwajibkan gagal. |

Hold dan No-Go menghasilkan status job gagal dengan `allow_failure: false`. `artifacts: when: always` menyimpan `REVIEW.md`, `review.json`, target gabungan, dan `reports/` pada `out/profile-evaluation/$CI_JOB_ID/` saat file tersedia. Contoh menyimpan artifact 14 hari. Sanitisasi isi report sesuai kebijakan proyek. Salinan capture mentah, file input gate, dan manifest replay berada di luar daftar upload.

Untuk mengulang uji lokal atas script yang persis dibaca dari YAML, siapkan Python dan Ruby dengan Psych. Verifier mengeksekusi shell job pada checkout sementara dan membuat arsip lokal dari daftar path artifact.

```sh
python3 tools/evaluation/verify_gitlab_job_local.py --output ./bukti-job-lokal
```

Arsip lokal memuat tiga verdict dan hash file. Pada fixture onboarding, job evaluasi diverifikasi di runner instance GitLab dan ketiga artifact berhasil diunggah. Lihat [hasil runner resmi dan arsip](official-runner/Hasil-Uji-Runner-GitLab-Resmi-Profile-Eval-301867.md) serta [checklist adopsi](../../governance/PROJECT_ADOPTION_CHECKLIST.md).

Job contoh meneruskan exit rekomendasi. Dalam mode `offline-replay`, bukti teknis tersedia untuk review proyek dan otorisasi gate memakai jalur live. Tempatkan job replay pada jalur review yang sesuai ketika bukti live masih tertahan.

### Binding dan serialisasi operasi

- Kaitkan identitas akun atau cluster, namespace, workload, environment, operator dan window pada target yang disetujui. Baca ulang target efektif sebelum mutasi. Sumber binding dan approval ada pada konfigurasi yang diproteksi atau sistem resmi. Nilai bebas dari pengguna job hanya dapat dipakai sebagai permintaan yang diverifikasi.
- Gunakan satu lock per target efektif untuk deploy dan rollback. Tahan lock hingga pemeriksaan sesudah mutasi selesai. GitLab `resource_group` dipakai untuk job dalam proyek yang sama. Bila pipeline, operator lain atau GitOps juga bisa mengubah workload, gunakan satu jalur mutasi atau penguncian bersama. Baca ulang revisi aktif saat job keluar dari antrean dan hentikan job usang.
- Pisahkan identitas MR, build, staging dan produksi. Gunakan environment yang diproteksi dan persetujuan resmi sebelum mutasi. Periksa konfigurasi job hasil perluasan, termasuk pemilihan runner, `needs`, scope akses, dan job manual yang memblokir jalur biasa. Untuk pemulihan, sediakan jalur operator yang tetap tersedia setelah job promosi gagal.

### Rollback A → B → A

1. **Baseline A.** Simpan fingerprint aktual dan referensi immutable untuk artefak, manifest, konfigurasi dan perubahan state. Konfirmasi kesiapan recovery serta target waktu pulih dengan Infra.
2. **Kandidat B.** Rekam fingerprint B yang aktif dan hasil readiness. Jalankan smoke fungsional dari perspektif pengguna. Catat waktu deteksi dan kegagalan. Tahan promosi dan jalankan pemulihan sesuai runbook.
3. **Pulihkan A.** Pilih baseline yang terotorisasi. Sinkronkan manifest dan konfigurasi yang sesuai. Jika state atau schema berubah, gunakan strategi kompatibilitas, restore terverifikasi, atau forward-fix yang disetujui sesuai dampaknya.
4. **Verifikasi pemulihan.** Cocokkan fingerprint aktual dengan baseline. Ulangi readiness, smoke fungsional, dan pemeriksaan integritas state yang berlaku. Simpan waktu pulih, operator, referensi job dan keputusan lanjut. Jika pemulihan gagal, pertahankan status insiden dan jalankan eskalasi/fallback dari runbook.

Pada Kubernetes, rollback revisi Deployment mencakup pod template. Pulihkan versi konfigurasi eksternal, data dan komponen terkait sesuai strategi proyek. [Kubernetes Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-back-a-deployment)

Rujuk [format bukti gate](../../governance/GATE_EVIDENCE.md), [Release Plan](../../deploy/RELEASE_PLAN.md), dan [Runbook](../../deploy/RUNBOOK.md). Jalur di sini memerlukan review serta validasi pada lingkungan proyek sebelum digunakan.
