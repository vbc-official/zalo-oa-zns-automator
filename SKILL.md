---
name: zalo-oa-zns-automator
description: Kích hoạt khi làm việc với tin nhắn Zalo Official Account (OA) v3, mẫu tin Zalo Notification Service (ZNS), chuẩn hóa số điện thoại Việt Nam (84xxxxxxxxx), dự toán hạn mức/chi phí ZNS theo VND hoặc xác thực chữ ký SHA-256 X-ZEvent-Signature trên webhook Zalo.
---

# Tự động hóa Zalo OA v3 & ZNS (`zalo-oa-zns-automator`)

Sử dụng skill này để kiểm tra lô gửi template ZNS, chuẩn hóa số điện thoại Việt Nam, dự toán chi phí ZNS bằng VND, tạo payload tin nhắn Zalo OA v3 và xác thực chữ ký webhook Zalo không cần thư viện ngoài.

## Quy trình thực hiện

1. **Kiểm tra lô ZNS và Dự toán chi phí VND**
   - Chạy `python scripts/zns_validator.py templates/sample-zns-batch.json` (hoặc file JSON lô ZNS mục tiêu).
   - Xác nhận toàn bộ số điện thoại được chuẩn hóa về `84xxxxxxxxx`, giá trị trong `template_data` tuân thủ giới hạn ký tự tối đa và các mục có `mode: "development"` được loại trừ khỏi tổng chi phí VND tính phí.

2. **Tạo Payload yêu cầu OA v3 hoặc ZNS**
   - Chạy `node scripts/oa_payload_builder.ts --type <cs|transaction|promotion|zns>` kèm `--user-id`, `--phone`, `--template-id`, `--order-code` và `--mode`.
   - Tham khảo `references/zalo-oa-v3-endpoints.md` và `references/zns-template-rules.md` để xem URL endpoint, cấu trúc attachment và giới hạn tham số.

3. **Xác thực chữ ký Webhook Zalo**
   - Chạy `node scripts/webhook_verifier.js --body '<json>' --signature 'mac=<hex>' --app-id <id> --timestamp <ts> --secret <secret>`.
   - Dùng `node scripts/webhook_verifier.js --self-test` để kiểm tra cục bộ cơ chế xác thực SHA-256 theo thời gian hằng số.

4. **Quy tắc an toàn và bảo mật**
   - Tuyệt đối không commit số điện thoại khách hàng thật, OA ID thật hoặc giá trị `access_token` / `app_secret` môi trường production.
   - Luôn kiểm thử mẫu ZNS mới với `"mode": "development"` trước khi chuyển sang gửi thật trên production.
