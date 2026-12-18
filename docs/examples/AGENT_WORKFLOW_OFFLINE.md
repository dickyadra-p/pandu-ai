# Contoh workflow agent SiPandu · offline

Contoh onboarding sintetis, bukan proyek live atau persetujuan. Gunakan Python 3.9+, Git dan shell lokal. Tidak ada panggilan provider, ClickUp, GitLab atau deploy. Repo proyek dan Context Circuit tetap sumber masing-masing.

## Intake dan resume

Minta agent membaca [workflow](../governance/AGENT_WORKFLOW.md), [contoh PRD](ONBOARDING_PRD.md), [walkthrough](SYNTHETIC_WALKTHROUGH.md), serta [adaptasi](../../PROJECT_ADAPTATION.md) dalam mode REVIEW. Contoh hasil:

- **Fakta fixture:** REQ-001 dan TEST-001 ada di dokumen contoh; itu belum membuktikan keduanya benar untuk proyek nyata.
- **TBD:** owner, PRD resmi, sumber corpus, matriks akses, dan ambang pada proyek nyata.
- **Rekomendasi:** tentukan corpus yang diizinkan dan matriks akses sebelum membuat holdout. Minta Data Owner mengonfirmasi sumber dan batas izin; minta QA/Lead menetapkan rubrik serta ambang.
- **Resume:** di sesi berikutnya baca ulang sumber resmi dan status gate, lalu susun next action; jangan menganggap handoff sebagai approval.

Jika engineer memilih EDIT, gunakan [prompt Intake Review](../prompts/governance/INTAKE_REVIEW.md) atau [prompt Session Handoff](../prompts/governance/SESSION_HANDOFF.md) satu per satu pada template existing masing-masing.

## Handoff ke testing: contoh SiProof

Bawa requirement, kandidat, environment dan fixture ke skill testing yang tersedia. Pada kasus SiProof, status aplikasi `stale` dan `fail` dapat muncul bersamaan dan test tetap Pass jika observasi itu memang sesuai ekspektasi. Pisahkan status aplikasi, hasil test dan verdict gate. Untuk penolakan akses, bukti juga perlu menunjukkan state/efek samping tidak berubah. Cocokkan artifact, commit, fixture, image dan label target; rehearsal container CI serta Docker staging lokal memiliki scope berbeda. Verifikasi fingerprint, state, smoke setelah pemulihan dan durasi pada rollback. Contoh ini tidak memberi approval rilis.

## Konsistensi struktural

```sh
python3 tools/consistency_check.py --root . \
  --manifest docs/examples/ci/consistency-onboarding.synthetic.json \
  --target docs/examples/ci/target.synthetic.json \
  --evidence docs/examples/ci/evidence.synthetic.json \
  --action promote --mode synthetic --at 2026-12-10T09:00:00Z
```

Contoh menghasilkan `Ready for review` untuk fixture sintetis yang lengkap, bukan keputusan Go. Exit 0 berarti siap direview, 2 Hold atau input invalid, 3 No-Go. [Manifest contoh](ci/consistency-onboarding.synthetic.json) menyatakan hubungan requirement–test dan referensi laporan; ID harus muncul pada file di root yang diberikan. Validator hanya memeriksa struktur dan isi yang diberikan: keberadaan ID bukan bukti kebenaran hubungan, ketercakupan, hasil test, provenance, atau kewenangan approval. Adapter dan reviewer harus memverifikasi sumber resmi, status terkini, mode, dan otorisasi. Jangan membuat laporan manual untuk mewakili hasil uji live.

## Koordinasi dan checkpoint lokal

```sh
python3 tools/workflow_assist.py coordination docs/examples/ci/coordination.synthetic.json
python3 tools/workflow_assist.py checkpoint --repo . --destination /tmp/sipandu-checkpoint-example
```

Koordinasi mengeluarkan peringatan overlap path serta dependensi, bukan lock. Perintah checkpoint di atas hanya preview. Untuk membuat snapshot, pilih direktori baru di luar setiap checkout yang aman untuk data proyek dan tambahkan `--create`. Snapshot berisi isi file tracked pada working tree, termasuk perubahan yang belum di-commit; ia mengecualikan file untracked, file yang telah dihapus, metadata Git, symlink dan permission file. Symlink ditolak. Jangan menyimpan snapshot di lokasi yang tidak diizinkan untuk data tersebut.

```sh
python3 tools/workflow_assist.py restore --repo . \
  --checkpoint /tmp/sipandu-checkpoint-example --destination /tmp/sipandu-restore-example
```

Restore default juga hanya preview. Tambahkan `--apply` untuk menyalin ke direktori sandbox **baru** di luar checkout; tidak ada reset atau perubahan pada repo aktif. SHA-256 mendeteksi perubahan isi terhadap manifest, tetapi manifest sendiri tidak diautentikasi. Snapshot tidak lengkap untuk seluruh state Git dan bukan backup atau rollback aplikasi di staging/produksi.

[Hasil verifikasi lokal sintetis](AGENT_WORKFLOW_VERIFICATION.md)
