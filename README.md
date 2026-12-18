# zalo-oa-zns-automator

Bộ công cụ không phụ thuộc thư viện ngoài phục vụ gửi tin nhắn Zalo Official Account (OA) v3 và tự động hóa mẫu tin Zalo Notification Service (ZNS).

## Tính năng chính

1. **Kiểm tra mẫu tin và lô gửi ZNS (`scripts/zns_validator.py`)**
   - Chuẩn hóa số điện thoại di động Việt Nam (`090...`, `+8490...`, `8490...`) về định dạng chuẩn `84xxxxxxxxx`.
   - Kiểm tra `template_id`, giới hạn ký tự tham số trong `template_data`, `tracking_id` và chế độ thử nghiệm `mode: "development"`.
   - Dự toán hạn mức (quota) và chi phí VND cho từng loại tin nhắn ZNS (`otp`, `order_update`, `rating`, `post_purchase`).
   - Kiểm tra tính hợp lệ của payload tin nhắn Zalo OA v3 loại Tư vấn (`cs`), Giao dịch (`transaction`) và Truyền thông (`promotion`).

2. **Trình tạo Payload OA v3 và ZNS (`scripts/oa_payload_builder.ts`)**
   - Công cụ CLI Node.js 26 TypeScript gốc (tương thích type-stripping, không phụ thuộc thư viện ngoài).
   - Tạo sẵn request JSON cho OA v3 (`cs`, `transaction`, `promotion`) và ZNS (`/message/template`).

3. **Xác thực chữ ký Webhook (`scripts/webhook_verifier.js`)**
   - Xác thực theo thời gian hằng số (constant-time) cho header `X-ZEvent-Signature` (`mac=` SHA-256 và `sha256=` HMAC).
   - Phân loại sự kiện webhook Zalo OA (`user_send_text`, `follow`, `unfollow`, `user_received_message`, `user_feedback`).

## Hướng dẫn nhanh

Kiểm tra lô tin ZNS mẫu và dự toán chi phí VND:

```bash
python scripts/zns_validator.py templates/sample-zns-batch.json
```

Tạo payload tin nhắn giao dịch OA v3:

```bash
node scripts/oa_payload_builder.ts --type transaction --order-code DH-2026-0001
```

Chạy tự kiểm tra xác thực chữ ký webhook:

```bash
node scripts/webhook_verifier.js --self-test
```

Chạy toàn bộ kiểm tra qua Bash hoặc PowerShell:

```bash
bash scripts/run_zalo_zns.sh templates/sample-zns-batch.json
```

```powershell
.\scripts\Invoke-ZaloZns.ps1 -BatchFile .\templates\sample-zns-batch.json
```

## Cấu trúc thư mục

- `plugin.json`: File khai báo plugin `zalo-oa-zns-automator`.
- `SKILL.md` và `skills/zalo-oa-zns-automator/SKILL.md`: Hướng dẫn skill cho AI agent.
- `references/`: Tài liệu tham khảo endpoint Zalo OA v3 và quy tắc kiểm định template ZNS.
- `templates/`: File JSON lô ZNS mẫu và kế hoạch hạn mức chiến dịch HTML.
- `scripts/`: Các tiện ích thuần Python 3.12, Node.js 26 TypeScript/JavaScript, Bash và PowerShell.

## Hệ sinh thái AI Skill VBC
- Khám phá và cài đặt nhanh toàn bộ **1.166+ AI Skill** của VBC tại: [vbc-skill-cli](https://github.com/vbc-official/vbc-skill-cli)
