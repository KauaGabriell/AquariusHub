import assert from "node:assert/strict";
import { readdir, readFile } from "node:fs/promises";
import { test } from "node:test";

test("Tailwind emits custom utilities used by the interface", async () => {
  const assetsDirectory = new URL("../dist/assets/", import.meta.url);
  const assets = await readdir(assetsDirectory);
  const stylesheet = assets.find((asset) => asset.endsWith(".css"));

  assert.ok(stylesheet, "the frontend build should emit a CSS asset");

  const css = await readFile(new URL(stylesheet, assetsDirectory), "utf8");
  const requiredSelectors = [
    ".bg-forest{",
    ".border-stroke{",
    ".text-muted{",
    ".font-display{",
    ".bg-page{",
    ".text-ink{",
  ];

  for (const selector of requiredSelectors) {
    assert.ok(css.includes(selector), `expected generated CSS to contain ${selector}`);
  }
});
