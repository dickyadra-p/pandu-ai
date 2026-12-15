# Skill Selection

Dokumen ini mencatat skill atau panduan yang digunakan agent per proyek. Isi referensi ke `SKILL.md`, playbook, atau dokumen resmi yang benar-benar tersedia di lingkungan tim. Jika ada gap, jadikan task tertaut dan tentukan apakah gate perlu menunggu.

| Skill/panduan | Kondisi pakai | Sumber dan versi | Batas dan cara verifikasi | Owner |
| --- | --- | --- | --- | --- |
| {{go conventions}} | {{service Go}} | {{lokasi resmi atau TBD}} | {{perintah dan path yang boleh disentuh}} | {{isi}} |
| {{Python/eval}} | {{pipeline atau AI test}} | {{isi}} | {{isi}} | {{isi}} |
| {{design system dan UI QA}} | {{React/UI}} | {{isi}} | {{isi}} | {{isi}} |
| {{data dan query review}} | {{Snowflake/Metabase/DB}} | {{isi}} | {{data minimization dan izin}} | {{isi}} |
| {{kontribusi, reviewer, security, release}} | {{sesuai task}} | {{isi}} | {{role dan gate}} | {{isi}} |

Untuk alur Intent dan Plan gunakan skill bawaan workspace Context Circuit. Untuk PRD dan CR gunakan skill ClickUp yang resmi. Cocokkan Sidal, Siboy/Simona, Silib, Gezit, dan QA staging dengan pekerjaan dan sumber yang benar.

Verifikasi ketersediaan, aturan akses, versi, dan kecocokan skill sebelum memasukkannya ke prompt agen. Gunakan [Project Context](../governance/PROJECT_CONTEXT.md) untuk aset existing yang dipakai ulang.
