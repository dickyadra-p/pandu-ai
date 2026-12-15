# Suite evaluasi inference offline

Runner inference membaca capture lokal dengan inti runner yang juga dipakai [suite RAG](RAG_EVAL_OFFLINE.md). Proyek memiliki adapter runtime, kontrak request/response, dan referensi output. Runner menggunakan Python 3.9+ dan menghasilkan evidence untuk [Results](../evaluation/RESULTS.md).

## Coba fixture onboarding

Dari root scaffold, jalankan capture bawaan untuk dua query sintetis, akses repositori dan pemeriksaan lokal.

```sh
python3 tools/evaluation/inference/run.py --output inference-demo.json
```

Untuk meregenerasi capture, gunakan stub lokal. Fingerprint demo berasal dari file stub yang menjalankan inference. Tentukan fingerprint secara independen dari manifest build atau run saat mengadopsi pada proyek.

```sh
fixture=tools/evaluation/inference/demo/capture.py
target=$(python3 -c 'import hashlib,pathlib,sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())' "$fixture")
python3 "$fixture" --scenario pass --output inference-capture.json
python3 tools/evaluation/inference/run.py \
  --suite tools/evaluation/inference/demo/suite.json \
  --captures inference-capture.json \
  --target-fingerprint "$target" \
  --output inference-result.json
```

Gunakan nama output baru saat mengulang. Ubah `--scenario` menjadi `version-mismatch`, `schema-mismatch`, `numeric-drift`, atau `missing-version` untuk menjalankan kasus gagal dan bukti yang kurang. Jalankan tes runner dengan `python3 -B -m unittest discover -s tools/evaluation/inference`.

## Sesuaikan dengan kontrak proyek

Pakai [prompt Evaluation Design](../prompts/design/EVALUATION.md) dengan fokus inference untuk mengisi [EVALUATION.md](../design/EVALUATION.md). Sepakati model yang boleh melayani request, permukaan schema, versi label/golden output, ambang absolut dan relatif, serta pemilik keputusan sebelum mengevaluasi kandidat. Gunakan [suite demo JSON](../../tools/evaluation/inference/demo/suite.json) dan [capture demo JSON](../../tools/evaluation/inference/demo/captures.json) sebagai contoh input.

| Kontrol | Ekspektasi | Capture |
| --- | --- | --- |
| `model_version` | `effective_model` dengan `name` dan `version` yang disetujui | Nama dan versi yang benar-benar teramati pada runtime yang menyelesaikan request. Manifest menyediakan identitas kandidat secara terpisah. |
| `schema` | `request_schema` dan `response_schema` | `request` dan `response` aktual yang sudah disanitasi. |
| `output_tolerance` | `response_path`, `reference`, `atol`, dan `rtol` | `response` aktual yang memuat nilai terukur. |

Schema mendukung subset `object` dengan `properties`, `required` dan opsi `additionalProperties`, serta `array` dengan `items` dan opsi `minItems`/`maxItems`. Tipe dasar yang didukung adalah `number`, `integer`, `string`, `boolean`, dan `null`. Kata kunci di luar subset membuat kontrak Blocked.

Path menggunakan daftar nama properti dan indeks nonnegatif. Path kosong memilih seluruh respons. Referensi berupa skalar atau vektor angka berhingga. Panjang vektor harus cocok. Setiap nilai harus memenuhi `abs(aktual - referensi) ≤ atol + rtol × abs(referensi)`.

Ketiga kontrol inference berlaku wajib dengan jumlah minimum kasus per kontrol. Capture membutuhkan versi `runtime` dan `adapter`. Baseline opsional melalui review applicability. Bila pembandingan diwajibkan, jalankan baseline pada kasus toleransi numerik yang sama. Bukti merekam status baseline terpisah dari keputusan teknis kandidat.

- **Pass · exit 0** jika semua check memenuhi kontrak dan sampel minimum.
- **Fail · exit 1** jika bukti menunjukkan pelanggaran, seperti versi runtime yang salah, respons dengan tipe keliru, atau nilai di luar toleransi.
- **Blocked · exit 2** jika bukti, kontrak, atau provenance belum bisa diverifikasi. Contohnya metadata versi tidak tersedia atau fingerprint berbeda.

Output mengikat hash runner profil, inti runner, suite, capture, dan fingerprint kandidat. Fixture ini menguji kontrak lokal pada stub deterministik. Evaluasi kualitas model, benchmark latensi, dan persetujuan rilis punya bukti tersendiri.
