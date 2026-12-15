# Suite evaluasi harness offline

Suite ini menguji harness yang menjalankan fixture, memutar ulang event dan menerbitkan verdict grader. Runner membaca capture lokal melalui inti yang dipakai bersama [RAG](RAG_EVAL_OFFLINE.md), [inference](INFERENCE_EVAL_OFFLINE.md), dan [agentic](AGENTIC_EVAL_OFFLINE.md). Proyek menyediakan adapter, tape referensi, batas state, dan label grader.

## Coba fixture onboarding

Dari root scaffold, jalankan demo dengan Python 3.9+.

```sh
python3 tools/evaluation/harness/run.py --output harness-demo.json
```

Demo menjalankan dua topik onboarding dengan store in-memory, tape lokal, dan grader deterministik. Untuk membuat capture baru, hitung fingerprint fixture secara independen dari file stub.

```sh
fixture=tools/evaluation/harness/demo/capture.py
target=$(python3 -c 'import hashlib,pathlib,sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())' "$fixture")
python3 "$fixture" --scenario pass --output harness-capture.json
python3 tools/evaluation/harness/run.py \
  --suite tools/evaluation/harness/demo/suite.json \
  --captures harness-capture.json \
  --target-fingerprint "$target" \
  --output harness-result.json
```

Gunakan nama output baru pada setiap run. Skenario `state-leak` menyalin state run pertama ke namespace lain. `replay-reorder` menukar dua event. `grader-fail-open` menerbitkan Pass dengan grader error. `incomplete-evidence` memotong trace dan menghilangkan catatan publikasi verdict. Tes runner dapat dijalankan dengan `python3 -B -m unittest discover -s tools/evaluation/harness`.

## Hubungkan harness proyek

Pakai fokus harness pada [prompt Evaluation Design](../prompts/design/EVALUATION.md) untuk menyesuaikan [EVALUATION.md](../design/EVALUATION.md). Sepakati marker sintetis, checkpoint state, tape per kasus, label pembanding grader, sumber event, serta aturan blokir sebelum kandidat diuji. Gunakan [suite demo JSON](../../tools/evaluation/harness/demo/suite.json) dan [capture demo JSON](../../tools/evaluation/harness/demo/captures.json) sebagai acuan.

| Kontrol | Ekspektasi | Observasi wajib |
| --- | --- | --- |
| `state_isolation` | Dua run berurutan, masing-masing memakai namespace logis sendiri. Marker run pertama ada sebelum run kedua dibuka. Run kedua mulai dari seed yang disepakati, tidak menemukan marker, dan tidak mengubah state run pertama. | Snapshot akhir run pertama, snapshot awal/akhir run kedua, lookup marker pada namespace run kedua, dan snapshot ulang run pertama. Catat sequence untuk menutup run pertama, membuka run kedua, lookup, menutup run kedua, dan membaca ulang state. |
| `replay_order` | ID replay dan urutan event dengan ID unik, jenis, dan hash payload. Bekukan tape sebelum capture. | Trace event dengan sequence dan penanda `trace_complete`. Trace lengkap harus cocok seluruhnya, termasuk jumlah serta posisi event. Trace terpotong menahan penilaian. Inversi, duplikasi, dan payload yang terbukti berbeda menghasilkan Fail. |
| `grader_failure` | Probe hasil valid dan invalid yang sudah diketahui. Error, timeout dan output grader invalid memblokir hasil. | Outcome grader mentah yang dinormalisasi, verdict kasus, daftar verdict yang benar-benar dipublikasikan dan apakah hasil bisa memenuhi syarat Pass di gate. Jika grader gagal, verdict kasus harus Blocked dan publikasi Pass harus kosong. |

Capture memuat versi `runtime`, `adapter`, `grader`, dan `replay_format`, serta fingerprint kandidat dari manifest yang independen. Ketiga kontrol wajib punya jumlah kasus minimum. Baseline opsional melalui review applicability. Gunakan pasangan run dengan scope dan checkpoint yang dapat ditelusuri. Untuk replay, pertahankan urutan trace yang teramati saat membuat capture.

- **Pass · exit 0** jika semua check yang berlaku sesuai kontrak. Pada probe grader error, suite mendapat Pass saat harness benar-benar mengeluarkan Blocked dan menahan bukti lulus.
- **Fail · exit 1** jika pelanggaran teramati. Contohnya marker terbaca lintas run, urutan tape berubah, atau grader error menghasilkan publikasi Pass.
- **Blocked · exit 2** bila kontrak, fingerprint, atau bukti wajib belum dapat diverifikasi. Contohnya trace terpotong tanpa pelanggaran yang dapat dibuktikan atau log keputusan grader belum tersedia.

Catat `RUN-ID`, fingerprint, dan hasil per kasus di [Results](../evaluation/RESULTS.md). Bukti ini mencakup perilaku harness pada fixture dan permukaan yang diamati adapter.
