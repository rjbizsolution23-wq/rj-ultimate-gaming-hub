/**
 * RJ SOVEREIGN CLOUD ARCADE — 24/7 EDGE WORKER + CLOUD SAVE & STORAGE ENGINE (worker.js)
 * Backed by Cloudflare KV (`ARCADE_SAVES_KV`: 8149f2aec9d24abd9b382686483154b8)
 *
 * Handles:
 *   1. Permanent Lead Capture & Member Registry (POST /api/leads & GET /api/leads) -> Stored permanently in ARCADE_SAVES_KV
 *   2. Cross-Device Cloud Save Vault API:
 *      - POST /api/saves/upload   -> Saves game battery SRAM (.srm) or instant Save State (.state) + metadata in ARCADE_SAVES_KV
 *      - GET  /api/saves/list     -> Lists all saved games & save slots for a user (`?user=<email_or_id>`)
 *      - GET  /api/saves/download -> Downloads raw binary save state or SRAM (`?user=<user>&game=<game_id>&slot=<slot>`)
 *      - POST /api/saves/profile  -> Syncs user Favorites, Recently Played, and Settings across Firestick, Android TV, Phone & PC
 *      - GET  /api/saves/profile  -> Loads user Favorites, Recently Played, and Settings (`?user=<user>`)
 *   3. Master Owner & VIP Pass Verification (POST /api/verify-pass)
 *   4. Static Assets Delivery with automatic cache-busting on index.html, sw.js, and games.json
 */

const ADMIN_EXPORT_KEY = "rj-sovereign-admin-2026";
const VIP_ACCESS_CODE = "RJ-SOVEREIGN-VIP";
const MEMORY_LEADS = [];
const MEMORY_SAVES = new Map();

function corsHeaders() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization, X-Arcade-User",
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

function normalizeUserKey(raw) {
  const clean = (raw || "rick-master-owner").trim().toLowerCase().replace(/[^a-z0-9@._-]/g, "_");
  return clean || "rick-master-owner";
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
      params.append("line_items[0][price_data][product_data][description]", "Unlimited 24/7 Cloud Play, Cloud Save Storage & ROM Downloads");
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
    } catch (err) {}
  }

  if (env.STRIPE_PAYMENT_LINK) {
    const sep = env.STRIPE_PAYMENT_LINK.includes("?") ? "&" : "?";
    return {
      checkout_url: `${env.STRIPE_PAYMENT_LINK}${sep}prefilled_email=${encodeURIComponent(lead.email)}`,
      provider: "payment_link",
    };
  }

  return { checkout_url: null, provider: "hosted_checkout" };
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const kv = env.ARCADE_SAVES_KV || env.LEADS_KV || null;

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders() });
    }

    // =========================================================================
    // 1. CLOUD SAVE STATE & SRAM VAULT API (/api/saves/*)
    // =========================================================================
    if (url.pathname === "/api/saves/upload" && request.method === "POST") {
      try {
        const body = await request.json();
        const user = normalizeUserKey(body.user);
        const gameId = (body.game_id || "unknown_game").trim();
        const title = (body.title || gameId).trim();
        const system = (body.system || "console").trim();
        const slot = String(body.slot || "slot1").trim();
        const saveType = (body.save_type || "state").trim(); // "state" or "sram"
        const base64Data = body.data_b64 || "";

        if (!base64Data) {
          return jsonResponse({ ok: false, error: "Missing save data_b64 payload" }, 400);
        }

        const saveKey = `save:${user}:${gameId}:${slot}`;
        const indexKey = `save_index:${user}`;
        const now = new Date().toISOString();
        const sizeBytes = Math.round((base64Data.length * 3) / 4);

        const metaEntry = {
          key: saveKey,
          user,
          game_id: gameId,
          title,
          system,
          slot,
          save_type: saveType,
          size_kb: Math.round((sizeBytes / 1024) * 10) / 10,
          updated_at: now,
        };

        if (kv) {
          await kv.put(saveKey, base64Data);
          let existingIdx = [];
          try {
            const rawIdx = await kv.get(indexKey);
            if (rawIdx) existingIdx = JSON.parse(rawIdx);
          } catch (e) {}
          existingIdx = existingIdx.filter((item) => item.key !== saveKey);
          existingIdx.unshift(metaEntry);
          await kv.put(indexKey, JSON.stringify(existingIdx.slice(0, 200)));
        } else {
          MEMORY_SAVES.set(saveKey, { meta: metaEntry, data_b64: base64Data });
        }

        return jsonResponse({
          ok: true,
          save: metaEntry,
          message: `Cloud Save synced (${metaEntry.size_kb} KB) to Slot '${slot}' for ${title}!`,
        });
      } catch (e) {
        return jsonResponse({ ok: false, error: String(e) }, 500);
      }
    }

    if (url.pathname === "/api/saves/list" && request.method === "GET") {
      try {
        const user = normalizeUserKey(url.searchParams.get("user"));
        const gameFilter = url.searchParams.get("game_id") || "";
        const indexKey = `save_index:${user}`;
        let list = [];
        if (kv) {
          const rawIdx = await kv.get(indexKey);
          if (rawIdx) list = JSON.parse(rawIdx);
        } else {
          for (const val of MEMORY_SAVES.values()) {
            if (val.meta.user === user) list.push(val.meta);
          }
        }
        if (gameFilter) {
          list = list.filter((x) => x.game_id === gameFilter);
        }
        return jsonResponse({ ok: true, user, total_saves: list.length, saves: list });
      } catch (e) {
        return jsonResponse({ ok: false, error: String(e) }, 500);
      }
    }

    if (url.pathname === "/api/saves/download" && request.method === "GET") {
      try {
        const user = normalizeUserKey(url.searchParams.get("user"));
        const gameId = (url.searchParams.get("game_id") || "").trim();
        const slot = (url.searchParams.get("slot") || "slot1").trim();
        const saveKey = `save:${user}:${gameId}:${slot}`;

        let base64Data = null;
        if (kv) {
          base64Data = await kv.get(saveKey);
        } else if (MEMORY_SAVES.has(saveKey)) {
          base64Data = MEMORY_SAVES.get(saveKey).data_b64;
        }

        if (!base64Data) {
          return jsonResponse({ ok: true, found: false, user, game_id: gameId, slot, data_b64: null }, 200);
        }
        return jsonResponse({ ok: true, found: true, user, game_id: gameId, slot, data_b64: base64Data });
      } catch (e) {
        return jsonResponse({ ok: false, error: String(e) }, 500);
      }
    }

    if (url.pathname === "/api/saves/delete" && request.method === "POST") {
      try {
        const body = await request.json();
        const user = normalizeUserKey(body.user);
        const saveKey = body.key || `save:${user}:${body.game_id}:${body.slot || "slot1"}`;
        const indexKey = `save_index:${user}`;
        if (kv) {
          await kv.delete(saveKey);
          const rawIdx = await kv.get(indexKey);
          if (rawIdx) {
            const filtered = JSON.parse(rawIdx).filter((x) => x.key !== saveKey);
            await kv.put(indexKey, JSON.stringify(filtered));
          }
        } else {
          MEMORY_SAVES.delete(saveKey);
        }
        return jsonResponse({ ok: true, deleted: saveKey });
      } catch (e) {
        return jsonResponse({ ok: false, error: String(e) }, 500);
      }
    }

    // Sync User Profile (Favorites, Recently Played, Custom Settings across devices)
    if (url.pathname === "/api/saves/profile") {
      const user = normalizeUserKey(url.searchParams.get("user") || "rick-master-owner");
      const profKey = `profile:${user}`;
      if (request.method === "GET") {
        let profile = { favorites: [], recent: [], settings: {} };
        if (kv) {
          const raw = await kv.get(profKey);
          if (raw) profile = JSON.parse(raw);
        }
        return jsonResponse({ ok: true, user, profile });
      }
      if (request.method === "POST") {
        const body = await request.json();
        const uKey = normalizeUserKey(body.user || user);
        const profile = {
          favorites: body.favorites || [],
          recent: body.recent || [],
          settings: body.settings || {},
          updated_at: new Date().toISOString(),
        };
        if (kv) {
          await kv.put(`profile:${uKey}`, JSON.stringify(profile));
        }
        return jsonResponse({ ok: true, user: uKey, profile });
      }
    }

    // =========================================================================
    // 2. LEAD CAPTURE & $3/MONTH MEMBERSHIP API (/api/leads)
    // =========================================================================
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
          plan: "$3.00/month Unlimited Cloud Play, Cloud Saves & Downloads",
          device_ua: request.headers.get("User-Agent") || "unknown",
          ip_country: request.cf?.country || "US",
          created_at: new Date().toISOString(),
        };

        MEMORY_LEADS.unshift(leadRecord);
        if (MEMORY_LEADS.length > 1000) MEMORY_LEADS.pop();

        if (kv) {
          ctx.waitUntil(
            (async () => {
              await kv.put(`lead:${email}`, JSON.stringify(leadRecord));
              let allLeads = [];
              try {
                const rawLeads = await kv.get("leads:master_list");
                if (rawLeads) allLeads = JSON.parse(rawLeads);
              } catch (e) {}
              allLeads = allLeads.filter((l) => l.email !== email);
              allLeads.unshift(leadRecord);
              await kv.put("leads:master_list", JSON.stringify(allLeads.slice(0, 2000)));
            })()
          );
        }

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

    if (url.pathname === "/api/leads" && request.method === "GET") {
      const key = url.searchParams.get("key") || "";
      if (key !== ADMIN_EXPORT_KEY) {
        return jsonResponse({ ok: false, error: "Unauthorized. Provide ?key=rj-sovereign-admin-2026" }, 401);
      }
      let leads = MEMORY_LEADS;
      if (kv) {
        const rawLeads = await kv.get("leads:master_list");
        if (rawLeads) leads = JSON.parse(rawLeads);
      }
      return jsonResponse({
        ok: true,
        total_leads: leads.length,
        leads,
      });
    }

    // 4. Serve static assets with no-cache on index.html, play.html, sw.js, and games.json
    if (env.ASSETS) {
      const assetResp = await env.ASSETS.fetch(request);
      if (url.pathname === "/" || url.pathname === "/index.html" || url.pathname === "/play.html" || url.pathname === "/sw.js" || url.pathname === "/games.json") {
        const newHeaders = new Headers(assetResp.headers);
        newHeaders.set("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0");
        newHeaders.set("Permissions-Policy", "gamepad=(self), fullscreen=(self), autoplay=(self)");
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
