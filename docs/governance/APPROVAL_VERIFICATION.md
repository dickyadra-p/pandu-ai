# Review approval manusia dan applicability

Ini kontrak review generik, bukan adapter ke sistem resmi atau daftar RACI SiCepat. Sumber resmi proyek (misalnya record PRD sesuai SOP, Intent–Plan native, MR atau sistem persetujuan yang berlaku) tetap pemilik keputusan. Identitas atau `Approved` pada file input belum membuktikan identitas, otoritas maupun keputusan yang masih berlaku.

## Urutan review

1. Tentukan keputusan, gate, scope, environment, fingerprint atau revisi material, serta keputusan pendahulu yang relevan. Gunakan [Integrasi](INTEGRATION.md) untuk membedakan sign-off PRD, approval Intent, permintaan planning dan permintaan execute. Tentukan siapa pemegang mandat berdasarkan RACI atau delegasi **yang bisa diverifikasi**. Jika belum ditetapkan, catat TBD dan Hold pada gate terkait.
2. Agent menyajikan usulan, alasan, bukti yang dapat diperiksa, batas, risiko dan alternatif. Untuk N/A, jelaskan mengapa check kondisional tidak terpicu, konsekuensi jika salah, dan pemicu review ulang. Kontrol minimum tidak bisa dinyatakan N/A. Jika sumber tidak tersedia atau bertentangan, jangan mengubahnya menjadi persetujuan.
3. Pemegang mandat meninjau dan menyatakan keputusan dalam sumber resmi. Verifikator manusia yang ditunjuk proyek memeriksa sumber, identitas serta wewenang, keputusan eksplisit, waktu/window, state saat ini, source revision dan kecocokan target. Reviewer domain, Data Owner atau Security ikut sesuai pemicu dan kebijakan. Jangan menyimpulkan kewenangan dari nama peran pada JSON, ID record, atau hasil CI.
4. Catat rujukan yang boleh dibagikan di [Approval Log](APPROVALS.md), tanpa token atau data mentah. Ikat acceptance pada scope, fingerprint, mode, pihak yang memeriksa, waktu pemeriksaan dan hasil sumber. Sumber synthetic hanya dapat menopang latihan synthetic. Jika verifikasi gagal atau tidak tersedia, `Pending/Blocked` dan rekomendasi Hold; jika kontrol wajib terverifikasi gagal pada kandidat, No-Go tetap didahulukan.
5. Periksa ulang sebelum gate dan setelah perubahan material: data, fitur, role, konfigurasi, model, prompt, corpus, policy, target, RACI atau pencabutan. Tandai record lama revoked/superseded sesuai sumber; minta penilaian dan keputusan baru. Jangan memakai waktu kedaluwarsa fixture sebagai kebijakan default.

## Integrasi adapter

Adapter masa depan dapat membaca sumber resmi dengan hak minimum, tetapi harus memverifikasi provenance dan identitas, menangani pagination/rate limit, kegagalan atau hasil ambigu secara fail-closed, dan tidak menulis keputusan tanpa otorisasi. Pisahkan kesalahan teknis dari keputusan penolakan. Rekam versi adapter, query/scope tersanitasi, waktu dan referensi immutable; hindari memasukkan credential atau isi sensitif pada artifact CI. Perlindungan sumber inventory dan penentuan kewenangan dilakukan oleh sistem resmi, bukan oleh nilai yang disuplai job.

`ci_review.py` saat ini memeriksa struktur dan mengharuskan inventory; ia **belum** mengakses sumber resmi dan mode offline replay tetap Hold. Jangan menganggap job hijau fixture sebagai persetujuan produksi.
