import { test } from "node:test";
import assert from "node:assert/strict";
import { expectedCompute, expectedMemory, verifyProof, verifyChunks, PROOF_THREADS } from "../core/proof.js";

// Values produced by the real kernels on an RTX 5070 (GPU Scope `lab proof`, seed 987654, 2000 iters, 512 MB).
// Integer maths is bit-exact on every GPU, so these are the ground truth for any honest host.
const REAL = { seed: 987654, iters: 2000, threads: PROOF_THREADS, compute_xor: 480111871, mem_mb: 512,
               mem_words: 134217728, mem_xor: 484243168, mem_gb_s: 544 };

test("CPU recomputation matches what a real GPU produced", () => {
  assert.equal(expectedCompute(987654, 2000), 480111871);
  assert.equal(expectedMemory(987654, 134217728), 484243168);
});

test("proof: honest answer passes, any tampering fails with a reason", () => {
  const ch = { seed: 987654, iters: 2000, mem_mb: 512 };
  assert.equal(verifyProof(ch, REAL).pass, true);
  assert.deepEqual(verifyProof(ch, { ...REAL, mem_xor: REAL.mem_xor ^ 1 }).reasons, ["VRAM checksum wrong"]);
  assert.deepEqual(verifyProof(ch, { ...REAL, compute_xor: 1 }).reasons, ["compute checksum wrong"]);
  assert.deepEqual(verifyProof({ ...ch, seed: 1 }, REAL).reasons, ["answered a different challenge"]);
  assert.deepEqual(verifyProof(ch, { ...REAL, mem_words: 1024 }).reasons, ["wrong memory size"]);
});

test("chunk sampling catches skipped work", () => {
  const n = 64, seed = 4242, iters = 50;
  const honest = Buffer.alloc(n * 4);
  for (let i = 0; i < n; i++) honest.writeUInt32LE(expectedCompute(seed + i, iters, PROOF_THREADS), i * 4);
  assert.equal(verifyChunks({ seed, iters }, honest).pass, true);
  const lazy = Buffer.from(honest);
  for (let i = 0; i < n; i += 2) lazy.writeUInt32LE(0, i * 4); // skipped half the chunks
  let caught = 0;
  for (let t = 0; t < 40; t++) if (!verifyChunks({ seed, iters }, lazy).pass) caught++;
  assert.ok(caught >= 30, `caught only ${caught}/40`);           // theory: 1 - 0.5^4 = 94 %
});
