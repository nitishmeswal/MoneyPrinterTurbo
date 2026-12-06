// Proof-of-GPU verifier. The host runs GPU Scope's k_proof / k_fill / k_xor
// kernels with a seed WE choose; integer maths is bit-exact on every GPU, so we
// recompute the expected answer on the CPU and compare. A host that lies about
// having a GPU, or about its VRAM, can't produce the right numbers.
import { randomInt } from "node:crypto";

export const PROOF_THREADS = 256 * 256;

export function newChallenge({ iters = 2000, memMB = 512 } = {}) {
  return { seed: randomInt(0, 2 ** 31), iters, mem_mb: memMB };
}

export function expectedCompute(seed, iters, threads = PROOF_THREADS) {
  let acc = 0;
  for (let gid = 0; gid < threads; gid++) {
    let x = (Math.imul(gid, 0x9e3779b9) ^ seed) >>> 0;
    for (let i = 0; i < iters; i++) {
      x = (Math.imul(x, 1664525) + 1013904223) >>> 0;
      x = (x ^ (x >>> 13)) >>> 0;
    }
    acc = (acc ^ x) >>> 0;
  }
  return acc;
}

export function expectedMemory(seed, words) {
  let acc = 0;
  for (let i = 0; i < words; i++) {
    let v = Math.imul((i ^ seed) >>> 0, 0x9e3779b9) >>> 0;
    v = (v ^ (v >>> 16)) >>> 0;
    v = Math.imul(v, 0x85ebca6b) >>> 0;
    v = (v ^ (v >>> 13)) >>> 0;
    acc = (acc ^ v) >>> 0;
  }
  return acc;
}

/**
 * Check a "compute-check" job: the host says chunk i (seed+i) has checksum c[i].
 * We recompute `samples` random chunks. If a host faked a fraction f of the
 * chunks, the chance it slips past k samples is (1-f)^k: faking 30% with
 * 4 samples is caught 76% of the time, on every single job.
 */
export function verifyChunks({ seed, iters }, buf, samples = 4) {
  const n = Math.floor(buf.length / 4);
  if (!n) return { pass: false, chunks: 0, checked: [], reasons: ["no chunks returned"] };
  const view = new DataView(buf.buffer, buf.byteOffset, n * 4);
  const checked = [];
  for (let k = 0; k < Math.min(samples, n); k++) {
    const i = randomInt(0, n);
    const want = expectedCompute((seed + i) >>> 0, iters);
    const got = view.getUint32(i * 4, true);
    checked.push({ chunk: i, ok: want === got });
  }
  const bad = checked.filter((c) => !c.ok);
  return { pass: bad.length === 0, chunks: n, checked, reasons: bad.map((c) => `chunk ${c.chunk} wrong`) };
}

/** Check a host's answer. Returns pass/fail with the reason and measured speeds. */
export function verifyProof(challenge, answer) {
  const words = (challenge.mem_mb * 2 ** 20) / 4;
  const checks = [];
  if (answer.seed !== challenge.seed || answer.iters !== challenge.iters) checks.push("answered a different challenge");
  if (answer.threads !== PROOF_THREADS) checks.push("wrong thread count");
  if (answer.mem_words !== words) checks.push("wrong memory size");
  if (!checks.length && answer.compute_xor !== expectedCompute(challenge.seed, challenge.iters)) checks.push("compute checksum wrong");
  if (!checks.length && answer.mem_xor !== expectedMemory(challenge.seed, words)) checks.push("VRAM checksum wrong");
  return { pass: checks.length === 0, reasons: checks, memGBs: answer.mem_gb_s, computeMs: answer.compute_ms };
}
