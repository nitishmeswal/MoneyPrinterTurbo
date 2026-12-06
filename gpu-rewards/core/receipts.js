// Signed usage receipts: how GPU time gets metered without trusting anyone's word.
//
// Each node has an ed25519 key pair. While it runs a job it emits a receipt
// every few minutes ("job J, node N, receipt #k, covering t0..t1, avg load u%,
// partial-output hash h") and signs it. The coordinator only bills time that is
// covered by valid, in-order, non-overlapping receipts. A forged or edited
// receipt fails the signature check; a replayed one fails the sequence check.
import { generateKeyPairSync, sign, verify, createPublicKey } from "node:crypto";

export function newNodeKeys() {
  const { publicKey, privateKey } = generateKeyPairSync("ed25519");
  return { publicKey: publicKey.export({ type: "spki", format: "pem" }), privateKey };
}

const canon = (r) => Buffer.from(JSON.stringify([r.job, r.node, r.seq, r.t0, r.t1, r.avgUtil, r.outHash ?? null]));

export function signReceipt(privateKey, r) {
  return { ...r, sig: sign(null, canon(r), privateKey).toString("base64") };
}

export function verifyReceipt(publicKeyPem, r) {
  try {
    return verify(null, canon(r), createPublicKey(publicKeyPem), Buffer.from(r.sig, "base64"));
  } catch {
    return false;
  }
}

/**
 * Turn a node's receipts for one job into billable seconds.
 * Returns the seconds plus every receipt that was rejected and why, so a
 * disputed bill can be explained line by line.
 */
export function meter(receipts, { publicKey, job, node, minUtil = 50 }) {
  let seconds = 0, lastSeq = -1, lastT1 = -Infinity;
  const accepted = [], rejected = [];
  for (const r of [...receipts].sort((a, b) => a.seq - b.seq)) {
    // 1. Is it a genuine, in-order receipt from this node for this job? If not, it's ignored entirely.
    const fake =
      r.job !== job ? "wrong job" :
      r.node !== node ? "wrong node" :
      !verifyReceipt(publicKey, r) ? "bad signature" :
      r.seq !== lastSeq + 1 ? "out of sequence / replay" :
      r.t0 < lastT1 ? "overlaps previous receipt" :
      r.t1 <= r.t0 ? "empty interval" : null;
    if (fake) { rejected.push({ seq: r.seq, why: fake }); continue; }
    // 2. Genuine: it moves the chain on even if it isn't billed. (Bug fixed 2026-12-03: an unbilled
    //    low-load minute, such as model loading, used to stall the chain, so every later minute was
    //    rejected as a "replay" and the host was paid nothing for a finished LTX job.)
    lastSeq = r.seq; lastT1 = r.t1;
    // 3. Billed only when the GPU was really working.
    if (r.avgUtil < minUtil) { rejected.push({ seq: r.seq, why: `GPU load ${r.avgUtil}% below ${minUtil}% (not really working)` }); continue; }
    seconds += (r.t1 - r.t0) / 1000;
    accepted.push(r.seq);
  }
  return { seconds, accepted, rejected };
}
