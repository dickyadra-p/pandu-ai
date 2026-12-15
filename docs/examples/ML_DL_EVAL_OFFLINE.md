# Suite evaluasi ML/DL offline

Suite ini memakai inti runner yang sama dengan [RAG](RAG_EVAL_OFFLINE.md), [inference](INFERENCE_EVAL_OFFLINE.md), [agentic](AGENTIC_EVAL_OFFLINE.md), dan [harness](HARNESS_EVAL_OFFLINE.md). Versi ini menguji lineage artefak, isolasi split, serta precision, recall dan F1 per kelas untuk klasifikasi single-label. Adapter proyek merekam manifest aktual dan prediksi yang sudah disanitasi.

## Coba fixture onboarding

Jalankan dari root scaffold dengan Python 3.9+.

```sh
python3 tools/evaluation/ml_dl/run.py --output ml-dl-demo.json
```

Capture bawaan memakai classifier token yang dilatih lokal pada enam dokumen onboarding dummy. Holdout terdiri dari enam dokumen, dua per kelas untuk repositori, pemeriksaan kode, dan bantuan. Untuk merekam ulang checkpoint dan capture, gunakan nama output baru.

```sh
fixture=tools/evaluation/ml_dl/demo/capture.py
python3 "$fixture" --scenario pass --output ml-capture.json --checkpoint-output ml-checkpoint.json
target=$(python3 -c 'import hashlib,pathlib,sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())' ml-checkpoint.json)
python3 tools/evaluation/ml_dl/run.py \
  --suite tools/evaluation/ml_dl/demo/suite.json \
  --captures ml-capture.json \
  --target-fingerprint "$target" \
  --output ml-result.json
```

Fixture menyediakan `lineage-mismatch`, `split-leak`, `fit-leak`, `metric-collapse`, dan `missing-evidence`. Unit test dapat dijalankan dengan `python3 -B -m unittest discover -s tools/evaluation/ml_dl`.

## Sesuaikan dengan proyek

Gunakan fokus ML/DL pada [prompt Evaluation Design](../prompts/design/EVALUATION.md) untuk mengisi [EVALUATION.md](../design/EVALUATION.md). Bekukan rujukan dataset, konfigurasi dan revisi training, sumber label, partisi fit/evaluasi, minimum support, serta ambang per kelas. [Contoh suite JSON](../../tools/evaluation/ml_dl/demo/suite.json) · [Contoh capture JSON](../../tools/evaluation/ml_dl/demo/captures.json)

| Kontrol | Ekspektasi | Bukti capture |
| --- | --- | --- |
| `lineage` | Dataset ID/SHA-256, hash konfigurasi, revisi training, dan fingerprint checkpoint dari manifest independen. | Graph yang mengikat dataset → split → training → checkpoint. Training juga mengikat daftar record aktual yang dikonsumsi proses fit. |
| `split_integrity` | Minimum sampel per partisi, daftar partisi fit, dan satu partisi evaluasi yang dikeluarkan dari fit. | Roster dengan `record_id`, `group_id`, `content_sha256` dan `label_sha256`; assignment partisi; dan daftar unik `fit_record_ids` yang diamati. Runner menolak penggunaan record yang sama atau overlap grup/konten antar-partisi, serta record di luar partisi fit yang ditemukan pada input training. |
| `class_metrics` | Referensi kasus split, nama partisi holdout, label beku per ID, dan minimum support, precision, recall, serta F1 untuk tiap kelas. | Prediksi tiap ID holdout, hash checkpoint, dan hash split. Runner mencocokkan label dengan digest dataset sebelum menghitung TP, FP, FN, support dan skor per kelas. |

Capture memuat versi `runtime`, `adapter`, `dataset_id`, `dataset_sha256`, `split_sha256`, `config_sha256`, `training_revision`, dan `fit_records_sha256`. Untuk manifest ini, hash JSON objek terurut menggunakan UTF-8, key terurut dan pemisah ringkas. Urutkan roster berdasarkan ID, assignment berdasarkan pasangan ID dan partisi, serta input fit berdasarkan ID. Untuk checkpoint, gunakan hash byte artefak aktual. Label holdout disimpan sebagai ID kelas yang disetujui dan hash label dihitung dari string JSON terkanonisasi yang sama.

Definisikan grup dengan unit independen yang relevan, seperti dokumen sumber, entitas, atau pelanggan. Pemeriksaan ini memvalidasi ID, grup, digest konten dan roster aktual berdasarkan capture. Kebijakan split waktu, deteksi near-duplicate, tugas generatif, regresi kontinu, dan multilabel memerlukan check tambahan sesuai kontrak proyek.

Macro-F1 dan rata-rata skor lain dilaporkan sebagai ringkasan. Gate kelas mengikuti minimum per kelas, termasuk precision dan F1 bernilai nol ketika kelas dengan support tidak pernah diprediksi. Baseline opsional melalui review applicability. Bila dibandingkan, baseline memakai holdout yang sama dan checkpoint baseline tervalidasi.

- **Pass · exit 0** ketika seluruh check memenuhi kontrak fixture.
- **Fail · exit 1** ketika bukti menunjukkan lineage yang salah, kontaminasi split/fit, atau skor di bawah ambang pada kelas dengan support cukup.
- **Blocked · exit 2** ketika manifest, prediksi, checkpoint, atau support wajib belum dapat diverifikasi.

Catat `RUN-ID`, fingerprint, versi label, skor per kelas, dan batas interpretasi pada [Results](../evaluation/RESULTS.md). Skor fixture kecil memberi bukti perilaku runner dan classifier dummy.
