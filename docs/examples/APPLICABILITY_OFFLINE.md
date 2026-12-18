# Adopsi sesuai profil · latihan N/A HITL

Contoh sintetis: chatbot memakai retrieval sehingga `PROF-RAG` dipicu. Dalam scope fixture, desain dan konfigurasi sintetis menyatakan cache tidak aktif. Agent mengusulkan check **isolasi cache** sebagai N/A, dengan batas bahwa konfigurasi proyek nyata belum diperiksa. Lead atau pemilik domain yang ditunjuk mengonfirmasi setelah mereview bukti. ACL sumber, sitasi, dan fallback tetap dipertimbangkan sesuai scope; N/A cache bukan pengecualian untuk keseluruhan profil.

[Manifest fixture](ci/applicability-onboarding.synthetic.json) menunjukkan record manusia sintetis yang berlaku pada target dan waktu latihan. `evidence_refs` adalah referensi contoh, bukan bukti live. Dalam proyek nyata, gunakan referensi yang dapat diperiksa ke desain, konfigurasi efektif dan approval resmi yang sesuai klasifikasi.

```sh
python3 tools/consistency_check.py --root . \
  --manifest docs/examples/ci/applicability-onboarding.synthetic.json \
  --target docs/examples/ci/target.synthetic.json \
  --evidence docs/examples/ci/evidence.synthetic.json \
  --action promote --mode synthetic --at 2026-12-10T09:00:00Z
```

Hasil fixture adalah `Ready for review` untuk record yang disuplai, bukan keputusan Go. Jika approval N/A belum ada, bukan manusia, sudah dicabut/kedaluwarsa, mode atau target tidak cocok, evidence/alasan kosong, atau CTRL minimum ditandai N/A, pemeriksaan menahan rekomendasi sebagai `Hold`. Kegagalan wajib yang terverifikasi pada target tetap lebih dulu menjadi `No-Go`. Pindah dari synthetic ke live memerlukan bukti dan keputusan live yang sah.

Input `applicability` bersifat opsional untuk CLI lama; job CI baru mengharuskan record tersebut dan inventory terpisah yang cocok dengan target, mode, profil dan ID check. Validator **tidak** menemukan otomatis seluruh check yang berlaku, mengonfirmasi isi atau kecukupan evidence, memverifikasi otoritas manusia, ataupun memeriksa status sumber resmi. Lead/pemilik gate harus memastikan kelengkapan applicability dan melakukan verifikasi tersebut sebelum keputusan gate. Menjalankan job tidak membuktikan kelengkapan inventory, provenance, atau otoritas manusia; verifikasi HITL resmi tetap diperlukan. [Kontrak job CI](ci/CI_CD.md#job-evaluasi-profil-offline).

[Hasil review dan gap sebelum commit](HASIL_REVIEW_HITL.md)

[Hasil uji CI lokal dan gap](ci/HASIL_APPLICABILITY_CI_LOKAL.md)
