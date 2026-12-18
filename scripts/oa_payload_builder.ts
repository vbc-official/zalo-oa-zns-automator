#!/usr/bin/env node
/**
 * Zalo OA v3 & ZNS Payload Builder (Node.js 26 native TypeScript stripping).
 * Zero external dependencies. No enum, no namespace, no __dirname.
 */

type MessageKind = "cs" | "transaction" | "promotion" | "zns";

interface BuilderOptions {
  type: MessageKind;
  userId: string;
  phone: string;
  templateId: string;
  customerName: string;
  orderCode: string;
  text: string;
  mode: "development" | "production";
  trackingId: string;
  jsonOnly: boolean;
}

interface OaButton {
  title: string;
  type: string;
  payload: {
    url: string;
  };
}

interface OaPayload {
  endpoint: string;
  headers: Record<string, string>;
  body: Record<string, unknown>;
}

function normalizeVnPhone(rawPhone: string): string {
  const digits = rawPhone.replace(/[^\d]/g, "");
  if (digits.startsWith("0") && digits.length === 10) {
    return `84${digits.slice(1)}`;
  }
  if (digits.startsWith("84") && digits.length === 11) {
    return digits;
  }
  throw new Error(`Invalid Vietnam phone number: ${rawPhone}`);
}

function parseArgs(argv: string[]): BuilderOptions {
  const opts: BuilderOptions = {
    type: "transaction",
    userId: "1000000000000000011",
    phone: "0900000001",
    templateId: "300002",
    customerName: "Nguyen Van A",
    orderCode: "DH-2026-0001",
    text: "Order #DH-2026-0001 has been confirmed.",
    mode: "development",
    trackingId: "trk-ord-20261218-001",
    jsonOnly: false,
  };

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    const next = argv[i + 1] ?? "";
    if (arg === "--type" && next) {
      if (next === "cs" || next === "transaction" || next === "promotion" || next === "zns") {
        opts.type = next;
      }
      i += 1;
    } else if (arg === "--user-id" && next) {
      opts.userId = next;
      i += 1;
    } else if (arg === "--phone" && next) {
      opts.phone = next;
      i += 1;
    } else if (arg === "--template-id" && next) {
      opts.templateId = next;
      i += 1;
    } else if (arg === "--customer-name" && next) {
      opts.customerName = next;
      i += 1;
    } else if (arg === "--order-code" && next) {
      opts.orderCode = next;
      i += 1;
    } else if (arg === "--text" && next) {
      opts.text = next;
      i += 1;
    } else if (arg === "--mode" && next) {
      opts.mode = next === "production" ? "production" : "development";
      i += 1;
    } else if (arg === "--tracking-id" && next) {
      opts.trackingId = next;
      i += 1;
    } else if (arg === "--json") {
      opts.jsonOnly = true;
    }
  }

  return opts;
}

function buildPayload(opts: BuilderOptions): OaPayload {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    access_token: "ACCESS_TOKEN_PLACEHOLDER",
  };

  if (opts.type === "zns") {
    return {
      endpoint: "https://business.openapi.zalo.me/message/template",
      headers,
      body: {
        phone: normalizeVnPhone(opts.phone),
        template_id: opts.templateId,
        template_data: {
          customer_name: opts.customerName,
          order_code: opts.orderCode,
          status: "Confirmed",
        },
        tracking_id: opts.trackingId,
        mode: opts.mode,
      },
    };
  }

  const endpointMap: Record<"cs" | "transaction" | "promotion", string> = {
    cs: "https://openapi.zalo.me/v3.0/oa/message/cs",
    transaction: "https://openapi.zalo.me/v3.0/oa/message/transaction",
    promotion: "https://openapi.zalo.me/v3.0/oa/message/promotion",
  };

  if (opts.type === "cs") {
    return {
      endpoint: endpointMap.cs,
      headers,
      body: {
        recipient: { user_id: opts.userId },
        message: { text: opts.text },
      },
    };
  }

  const buttons: OaButton[] = [
    {
      title: "View Details",
      type: "oa.open.url",
      payload: {
        url: `https://example.com/orders/${encodeURIComponent(opts.orderCode)}`,
      },
    },
  ];

  const templateType =
    opts.type === "promotion" ? "promotion" : "transaction_order";

  return {
    endpoint: endpointMap[opts.type],
    headers,
    body: {
      recipient: { user_id: opts.userId },
      message: {
        text: opts.text,
        attachment: {
          type: "template",
          payload: {
            template_type: templateType,
            elements: [
              {
                type: "header",
                content:
                  opts.type === "promotion"
                    ? "Special Offer"
                    : "Order Confirmation",
              },
              {
                type: "text",
                content: `Customer: ${opts.customerName} | Order: ${opts.orderCode}`,
              },
            ],
            buttons,
          },
        },
      },
    },
  };
}

const options = parseArgs(process.argv.slice(2));
const result = buildPayload(options);
console.log(JSON.stringify(result, null, options.jsonOnly ? 0 : 2));
