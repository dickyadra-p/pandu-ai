# Contoh usulan check berdasarkan profil · offline

Pembuat usulan ini membantu agent mengingat topik dari [kontrol minimum dan profil](../governance/CONTROL_PROFILES.md). Ia tidak memilih profil secara otomatis, tidak menetapkan ambang, dan tidak membuat inventory yang disetujui. Agent dan pemilik domain tetap harus mengkaji data, pengguna, aksi, dampak dan sumber proyek; tambahkan risiko atau check yang belum terwakili. Output bukan pengganti SOP PRD, Intent–Plan native, skill testing atau keputusan manusia.

## Demo onboarding sintetis

Dari root repo, jalankan dengan direktori output baru:

```sh
out_dir="$(mktemp -d)"
python3 tools/evaluation/profile_mapper.py \
  --target tools/evaluation/demo/onboarding/release-target.json \
  --assessment docs/examples/ci/profile-assessment.synthetic.json \
  --output "$out_dir/proposal.json"
```

Fixture menyatakan PROF-RAG terpicu, sementara lima profil lain dinyatakan tidak terpicu untuk scope sintetis saja. Target juga memilih suite inference dan harness. Hasil mengusulkan CTRL-01–06, topik RAG termasuk holdout, akses, cache/isolasi, sitasi dan fallback, serta overlay teknis inference dan harness. Setiap topik tambahan dimulai `TBD`; tidak ada N/A atau approval otomatis. Output mencatat hash assessment, target dan mapper serta fingerprint target.

Jika sumber suatu profil tidak tersedia, pemicunya `unknown`, atau assessment bertentangan dengan profil pada target, hasilnya `Hold`. Agent perlu menjelaskan pertanyaan yang dapat mengubah keputusan dan meminta pemilik domain menilai sumber. Sumber yang hanya berisi klaim juga harus diverifikasi manusia.

## Mengubah usulan menjadi inventory CI

1. Review daftar dengan konteks aktual dan sumber resmi. Tambahkan check yang belum dicakup, tetapkan gate, test, owner, bukti, dan reviewer. Topik per suite bukan daftar lengkap untuk semua jenis inference, harness atau ML/DL.
2. Tentukan applicability tiap check. Untuk usulan N/A, agent menjelaskan alasan dan evidence; manusia yang berwenang mengonfirmasi. Catat dan verifikasi sumber sesuai [kontrak approval](../governance/APPROVAL_VERIFICATION.md).
3. Hanya setelah review, susun inventory dan record sesuai [kontrak CI](ci/CI_CD.md#job-evaluasi-profil-offline). Proposal ini tidak memiliki `required_check_ids` dan tidak dapat langsung digunakan sebagai inventory CI. Perubahan material pada profil, target atau data memerlukan review ulang.

Pemetaan bersifat kerangka awal, tidak dapat membuktikan bahwa keseluruhan risiko dan check sudah teridentifikasi. Penggunaan pada kandidat live tetap memerlukan sumber resmi, verifikasi kewenangan dan keputusan gate manusia.
