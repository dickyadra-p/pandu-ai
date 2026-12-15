# Cara membahas dan mencatat keputusan

Agent boleh merekomendasikan keputusan dan menantang posisi tim. Persetujuan tetap dicatat oleh pemilik keputusan. Gunakan praktik ini untuk pilihan yang mengubah outcome, scope, biaya, kontrol, hak akses, desain material, atau kesiapan rilis.

## Sebelum bertanya

1. Rumuskan keputusan yang dibutuhkan, pemiliknya, batas yang sudah disepakati, dan konsekuensi jika ditunda. Ambil posisi awal pemilik dari sumber jika tersedia. Jika belum ada, ajukan rekomendasi bersyarat dan nyatakan asumsi.
2. Baca sumber yang diizinkan. Pisahkan fakta yang didukung bukti, asumsi, dan hal yang belum diketahui. Untuk angka, cantumkan definisi, satuan, pembanding, cakupan sampel, serta versi atau periode.
3. Ajukan paling banyak tiga pertanyaan yang paling mungkin mengubah keputusan per ronde. Sampaikan saran, bukti minimum yang akan mengubahnya, dan siapa yang perlu menjawab. Kerjakan bagian reversibel yang tidak bergantung pada jawaban. Serahkan perubahan scope atau tindakan berisiko ke pemiliknya.

## Menantang asumsi

- Tampilkan posisi tim secara adil. Akui argumen yang didukung bukti. Pilih asumsi yang bila keliru akan mengubah rekomendasi, lalu sebut dampaknya dan cara mengujinya.
- Bandingkan kondisi saat ini, opsi reversibel terkecil yang layak, dan opsi yang diajukan bila relevan. Gunakan pembanding yang setara. Jika satu opsi melanggar kontrol wajib, rekam sebagai blocker.
- Pada keputusan material atau risiko tinggi, gunakan review independen sesuai kontrol yang berlaku. Berikan brief, kandidat, rubrik, dan bukti yang relevan. Catat dukungan, keberatan, serta keterbatasan review.
- Pisahkan rekomendasi agent, alasan pemilik keputusan, dan status formal. Catat kritik yang diterima, ditolak, atau perlu bukti tambahan. Jika keputusan berubah, rujuk keputusan sebelumnya dan alasan perubahan.

## Contoh format pertanyaan

| Pertanyaan yang bisa mengubah keputusan | Bukti, pihak yang menjawab, dan konsekuensi |
| --- | --- |
| Apakah penghematan waktu sudah memperhitungkan review manusia dan rework? | Business Owner dan QA membaca hasil pembanding per cohort. Jika nilai turun di bawah ambang ekspansi, rekomendasikan Hold atau pilot yang masih memenuhi syarat. |
| Apakah petugas hanya bisa mengambil sumber yang boleh ia lihat? | Lead dan Data Owner meninjau bukti isolasi akses pada kandidat yang diuji. Jika kontrol wajib gagal, rekomendasikan No-Go untuk kandidat itu. |
| Siapa yang bisa menghentikan fitur jika kontrol gagal saat pilot? | Operator menunjukkan jalur pause, fallback, dan rehearsal. Bila bukti belum tersedia, tahan rekomendasi promosi. |

Pertanyaan dan evidence awal dicatat di [Discovery Evidence](../discovery/EVIDENCE.md). Gunakan [Decision Log](../build/DECISION.md) untuk keputusan dan keberatan. Untuk rilis, gunakan [Go/No-Go](../deploy/GO_NO_GO.md) dan bukti pemilik keputusan di [Approval Log](APPROVALS.md).
