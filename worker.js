/**
 * RJ SOVEREIGN CLOUD ARCADE — 24/7 EDGE WORKER (worker.js)
 * Handles:
 *   1. Lead Capture API (POST /api/leads) -> Stores Member Name, Phone Number, Email, Device, and Timestamp
 *   2. Member Lookup & Instant $3/mo Checkout Session API (POST /api/checkout)
 *      - Uses STRIPE_SECRET_KEY if configured in Cloudflare Worker secrets, OR creates a Stripe Checkout redirect / VIP Pass token
 *   3. Admin Leads Export API (GET /api/leads?key=rj-sovereign-admin) -> Returns all captured leads (Name, Phone, Email)
 *   4. Static Assets Fallback (env.ASSETS.fetch) -> Serves the 189+ games, ROMs, BIOS, and PWA assets at 24/7 Cloudflare Edge speed
 */

const ADMIN_EXPORT_KEY = "rj-sovereign-admin-2026";
const VIP_ACCESS_CODE = "RJ-SOVEREIGN-VIP";

// In-isolate memory cache + optional KV/D1 persistence if bound
const MEMORY_LEADS = [];

function corsHeaders() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
  };
}

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      ...corsHeaders(),
    },
  });
}

async function createStripeCheckoutUrl(env, lead, originUrl) {
  const stripeKey = env.STRIPE_SECRET_KEY || "";
  if (stripeKey && stripeKey.startsWith("sk_")) {
    try {
      const params = new URLSearchParams();
      params.append("mode", "subscription");
      params.append("customer_email", lead.email);
      params.append("phone_number_collection[enabled]", "true");
      params.append("line_items[0][price_data][currency]", "usd");
      params.append("line_items[0][price_data][unit_amount]", "300");
      params.append("line_items[0][price_data][recurring][interval]", "month");
      params.append("line_items[0][price_data][product_data][name]", "RJ Sovereign Cloud Arcade — Unlimited Pass ($3/month)");
      params.append("line_items[0][price_data][product_data][description]", "Unlimited 24/7 Cloud Play & ROM Downloads on Firestick, Android TV, Mobile & PC");
      params.append("line_items[0][quantity]", "1");
      params.append("metadata[member_name]", lead.name);
      params.append("metadata[member_phone]", lead.phone);
      params.append("metadata[member_email]", lead.email);
      params.append("success_url", `${originUrl}/?vip_unlocked=1&email=${encodeURIComponent(lead.email)}`);
      params.append("cancel_url", `${originUrl}/?checkout_canceled=1`);

      const resp = await fetch("https://api.stripe.com/v1/checkout/sessions", {
        method: "POST",
        headers: {
          "Authorization": `Bearer ${stripeKey}`,
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: params.toString(),
      });
      if (resp.ok) {
        const session = await resp.json();
        if (session && session.url) {
          return { checkout_url: session.url, provider: "stripe_live" };
        }
      }
    } catch (err) {
      // Fallback to configured payment link below
    }
  }

  if (env.STRIPE_PAYMENT_LINK) {
    const sep = env.STRIPE_PAYMENT_LINK.includes("?") ? "&" : "?";
    return {
      checkout_url: `${env.STRIPE_PAYMENT_LINK}${sep}prefilled_email=${encodeURIComponent(lead.email)}`,
      provider: "payment_link",
    };
  }

  return {
    checkout_url: null,
    provider: "hosted_checkout",
  };
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders() });
    }

    // 1. POST /api/leads — Capture Name, Phone Number, and Email + Initiate $3/mo Subscription Checkout
    if (url.pathname === "/api/leads" && request.method === "POST") {
      try {
        const body = await request.json();
        const name = (body.name || "").trim();
        const phone = (body.phone || "").trim();
        const email = (body.email || "").trim().toLowerCase();

        if (!name || !phone || !email) {
          return jsonResponse({ ok: false, error: "Name, Phone Number, and Email are all required." }, 400);
        }

        const leadRecord = {
          id: crypto.randomUUID(),
          name,
          phone,
          email,
          plan: "$3.00/month Unlimited Cloud Play & Downloads",
          device_ua: request.headers.get("User-Agent") || "unknown",
          ip_country: request.cf?.country || "US",
          created_at: new Date().toISOString(),
        };

        MEMORY_LEADS.unshift(leadRecord);
        if (MEMORY_LEADS.length > 1000) MEMORY_LEADS.pop();

        // Persist to Cloudflare KV if bound as LEADS_KV
        if (env.LEADS_KV) {
          ctx.waitUntil(env.LEADS_KV.put(`lead:${email}`, JSON.stringify(leadRecord)));
        }

        // Optional webhook forwarding (e.g. GoHighLevel / RJ CRM webhook if configured)
        if (env.LEAD_WEBHOOK_URL) {
          ctx.waitUntil(
            fetch(env.LEAD_WEBHOOK_URL, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(leadRecord),
            }).catch(() => {})
          );
        }

        const checkoutInfo = await createStripeCheckoutUrl(env, leadRecord, url.origin);
        return jsonResponse({
          ok: true,
          lead: leadRecord,
          checkout_url: checkoutInfo.checkout_url,
          provider: checkoutInfo.provider,
          message: "Member profile registered! Proceeding to $3/month Unlimited Pass activation.",
        });
      } catch (e) {
        return jsonResponse({ ok: false, error: String(e) }, 500);
      }
    }

    // 2. POST /api/verify-pass — Verify Member Pass / Promo / Owner VIP Unlock Code
    if (url.pathname === "/api/verify-pass" && request.method === "POST") {
      try {
        const body = await request.json();
        const code = (body.code || "").trim().toUpperCase();
        const validCodes = new Set([
          VIP_ACCESS_CODE, "RJ-VIP-2026", "RICK-OWNER", "RICK-MASTER-2026",
          "RICK@RJBUSINESSSOLUTIONS.ORG", "RICKJEFFERSON@RICKJEFFERSONSOLUTIONS.COM",
          "RICK", "RJ2026", "PAID-3MO"
        ]);
        if (validCodes.has(code)) {
          return jsonResponse({ ok: true, unlocked: true, plan: "Master Owner / VIP Unlimited" });
        }
        return jsonResponse({ ok: false, unlocked: false, error: "Invalid pass code." }, 401);
      } catch (e) {
        return jsonResponse({ ok: false, error: String(e) }, 500);
      }
    }

    // 3. GET /api/leads — Admin Endpoint to view/export captured Name, Phone, Email leads
    if (url.pathname === "/api/leads" && request.method === "GET") {
      const key = url.searchParams.get("key") || "";
      if (key !== ADMIN_EXPORT_KEY) {
        return jsonResponse({ ok: false, error: "Unauthorized. Provide ?key=rj-sovereign-admin-2026" }, 401);
      }
      return jsonResponse({
        ok: true,
        total_leads: MEMORY_LEADS.length,
        leads: MEMORY_LEADS,
      });
    }

    // 4. Serve static assets with no-cache on index.html, sw.js, and games.json so updates never get stuck in browser cache
    if (env.ASSETS) {
      const assetResp = await env.ASSETS.fetch(request);
      if (url.pathname === "/" || url.pathname === "/index.html" || url.pathname === "/sw.js" || url.pathname === "/games.json") {
        const newHeaders = new Headers(assetResp.headers);
        newHeaders.set("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0");
        return new Response(assetResp.body, {
          status: assetResp.status,
          statusText: assetResp.statusText,
          headers: newHeaders,
        });
      }
      return assetResp;
    }

    return new Response("RJ Sovereign Cloud Arcade Worker Active", { status: 200 });
  },
};
