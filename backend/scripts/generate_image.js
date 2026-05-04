#!/usr/bin/env node
/**
 * scripts/generate_image.js
 *
 * Generates an image via Puter.js txt2img and prints a single JSON line to
 * stdout.  ALL debug / info output goes to stderr so callers can parse stdout
 * cleanly.
 *
 * Usage:  node generate_image.js "<prompt text>"
 *
 * Exit codes:
 *   0 — success  { "image_url": "https://..." }
 *   1 — failure  { "error": "<message>" }
 */

"use strict";

const IMAGE_TIMEOUT_MS = 55_000; // 55-second timeout for puter.ai.txt2img

(async () => {
  const prompt = process.argv[2];

  if (!prompt) {
    process.stdout.write(JSON.stringify({ error: "No prompt provided" }) + "\n");
    process.exit(1);
  }

  process.stderr.write(`[generate_image] Starting image generation for prompt: ${prompt.slice(0, 80)}\n`);

  try {
    // Dynamically import @heyputer/puter.js as it is an ES Module
    let puter;
    try {
      const mod = await import("@heyputer/puter.js");
      puter = mod.puter;
    } catch (importErr) {
      process.stderr.write(`[generate_image] Failed to import '@heyputer/puter.js': ${importErr.message}\n`);
      process.stdout.write(JSON.stringify({ error: `puter package not found: ${importErr.message}` }) + "\n");
      process.exit(1);
    }

    // Race puter.ai.txt2img against a hard timeout.
    // Using testMode: true for faster/free testing as per common Puter.js patterns.
    const imagePromise = puter.ai.txt2img(prompt, { testMode: true });
    const timeoutPromise = new Promise((_, reject) =>
      setTimeout(() => reject(new Error("Image generation timed out")), IMAGE_TIMEOUT_MS)
    );

    const result = await Promise.race([imagePromise, timeoutPromise]);

    // Puter returns either a URL string or a File-like object with a src field.
    let imageUrl;
    if (typeof result === "string") {
      imageUrl = result;
    } else if (result && typeof result === "object") {
      // Puter File objects often have a 'src' property that contains the blob/data URL.
      imageUrl = result.src || result.url || result.image_url || (result.toDataURL ? await result.toDataURL() : null);
    }

    if (!imageUrl) {
      process.stderr.write(`[generate_image] Result inspection: ${JSON.stringify(result)}\n`);
      process.stdout.write(JSON.stringify({ error: "No image URL found in puter response" }) + "\n");
      process.exit(1);
    }

    process.stderr.write(`[generate_image] Success: ${imageUrl}\n`);
    process.stdout.write(JSON.stringify({ image_url: imageUrl }) + "\n");
    process.exit(0);

  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    process.stderr.write(`[generate_image] Error: ${message}\n`);
    process.stdout.write(JSON.stringify({ error: message }) + "\n");
    process.exit(1);
  }
})();
