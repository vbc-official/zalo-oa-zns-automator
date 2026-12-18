#!/usr/bin/env node
/**
 * Zalo OA Webhook Signature Verifier & Event Parser.
 * Zero external dependencies (pure Node.js crypto).
 */

const crypto = require("node:crypto");
const fs = require("node:fs");

const EVENT_CATEGORIES = new Map([
  ["user_send_text", "customer_message"],
  ["user_send_image", "customer_message"],
  ["user_send_link", "customer_message"],
  ["follow", "follower_lifecycle"],
  ["unfollow", "follower_lifecycle"],
  ["user_received_message", "delivery_receipt"],
  ["user_seen_message", "delivery_receipt"],
  ["user_feedback", "zns_rating"],
]);

function constantTimeHexEqual(a, b) {
  const bufA = Buffer.from(a.toLowerCase(), "utf8");
  const bufB = Buffer.from(b.toLowerCase(), "utf8");
  if (bufA.length !== bufB.length) {
    return false;
  }
  return crypto.timingSafeEqual(bufA, bufB);
}

function verifySignature({ body, signature, secret, appId = "", timestamp = "" }) {
  const trimmed = String(signature || "").trim();
  if (trimmed.startsWith("mac=")) {
    const provided = trimmed.slice(4).trim();
    const expected = crypto
      .createHash("sha256")
      .update(`${appId}${body}${timestamp}${secret}`, "utf8")
      .digest("hex");
    return {
      valid: constantTimeHexEqual(provided, expected),
      scheme: "zalo-mac-sha256",
    };
  }

  if (trimmed.startsWith("sha256=")) {
    const provided = trimmed.slice(7).trim();
    const expected = crypto
      .createHmac("sha256", secret)
      .update(body, "utf8")
      .digest("hex");
    return {
      valid: constantTimeHexEqual(provided, expected),
      scheme: "hmac-sha256",
    };
  }

  return {
    valid: false,
    scheme: "unknown",
    error: "Header must begin with mac= or sha256=",
  };
}

function parseEvent(rawBody) {
  try {
    const parsed = JSON.parse(rawBody);
    const eventName = String(parsed.event_name || "unknown");
    return {
      event_name: eventName,
      category: EVENT_CATEGORIES.get(eventName) || "other",
      app_id: String(parsed.app_id || ""),
      timestamp: String(parsed.timestamp || ""),
      sender_id: String(parsed.sender?.id || ""),
    };
  } catch {
    return { event_name: "invalid_json", category: "error" };
  }
}

function runSelfTest() {
  const sampleBody = JSON.stringify({
    app_id: "1000000000000000001",
    sender: { id: "1000000000000000011" },
    event_name: "user_send_text",
    timestamp: "1766021916000",
    message: { text: "Check order DH-2026-0001" },
  });
  const secret = "OA_APP_SECRET_PLACEHOLDER";
  const macHex = crypto
    .createHash("sha256")
    .update(`1000000000000000001${sampleBody}1766021916000${secret}`, "utf8")
    .digest("hex");

  const sigResult = verifySignature({
    body: sampleBody,
    signature: `mac=${macHex}`,
    secret,
    appId: "1000000000000000001",
    timestamp: "1766021916000",
  });
  const eventInfo = parseEvent(sampleBody);
  const output = { self_test: true, ...sigResult, event: eventInfo };
  console.log(JSON.stringify(output, null, 2));
  if (!sigResult.valid) {
    process.exitCode = 1;
  }
}

function main() {
  const args = process.argv.slice(2);
  if (args.length === 0 || args.includes("--self-test")) {
    runSelfTest();
    return;
  }

  let body = "";
  let bodyFile = "";
  let signature = "";
  let secret = "OA_APP_SECRET_PLACEHOLDER";
  let appId = "";
  let timestamp = "";

  for (let i = 0; i < args.length; i += 1) {
    const arg = args[i];
    const next = args[i + 1] || "";
    if (arg === "--body" && next) {
      body = next;
      i += 1;
    } else if (arg === "--body-file" && next) {
      bodyFile = next;
      i += 1;
    } else if (arg === "--signature" && next) {
      signature = next;
      i += 1;
    } else if (arg === "--secret" && next) {
      secret = next;
      i += 1;
    } else if (arg === "--app-id" && next) {
      appId = next;
      i += 1;
    } else if (arg === "--timestamp" && next) {
      timestamp = next;
      i += 1;
    }
  }

  if (bodyFile) {
    body = fs.readFileSync(bodyFile, "utf8");
  }

  const sigResult = verifySignature({
    body,
    signature,
    secret,
    appId,
    timestamp,
  });
  const eventInfo = parseEvent(body);
  console.log(JSON.stringify({ ...sigResult, event: eventInfo }, null, 2));
  if (!sigResult.valid) {
    process.exitCode = 1;
  }
}

main();
