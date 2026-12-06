// Append-only, hash-chained, double-entry ledger.
//
// Every movement of money is one entry: `amount` moves from one account to
// another. Balances are never stored; they're recomputed from the entries, so
// anyone holding the entries can check every number (the transparency promise).
// Each entry carries the hash of the previous one, so editing or deleting any
// past entry breaks the chain and verify() points at the exact entry.
//
// Amounts are integers in minor units (paise / cents). No floats ever touch money.
import { createHash } from "node:crypto";

const canon = (e) =>
  JSON.stringify([e.seq, e.ts, e.type, e.from, e.to, e.amount, e.ref, e.memo, e.prev]);
export const hashEntry = (e) => createHash("sha256").update(canon(e)).digest("hex");

// Accounts under external:* represent the outside world (bank, card, payout
// rail) and are the only ones allowed to go negative.
const mayGoNegative = (acct) => acct.startsWith("external:");

export class Ledger {
  constructor(entries = []) {
    this.entries = [];
    this._bal = new Map();
    for (const e of entries) this._append(e, false);
  }

  post({ type, from, to, amount, ref = null, memo = "" }, ts = Date.now()) {
    if (!Number.isInteger(amount) || amount <= 0) throw new Error(`amount must be a positive integer in minor units, got ${amount}`);
    if (from === to) throw new Error("from and to must differ");
    if (!mayGoNegative(from) && this.balance(from) < amount) {
      throw new Error(`insufficient funds in ${from}: has ${this.balance(from)}, needs ${amount}`);
    }
    const prev = this.entries.length ? this.entries[this.entries.length - 1].hash : "GENESIS";
    const e = { seq: this.entries.length, ts, type, from, to, amount, ref, memo, prev };
    e.hash = hashEntry(e);
    return this._append(e, true);
  }

  _append(e, fresh) {
    const frozen = Object.freeze({ ...e });
    this.entries.push(frozen);
    this._bal.set(e.from, (this._bal.get(e.from) || 0) - e.amount);
    this._bal.set(e.to, (this._bal.get(e.to) || 0) + e.amount);
    return frozen;
  }

  balance(acct) { return this._bal.get(acct) || 0; }

  balances(prefix = "") {
    return Object.fromEntries([...this._bal].filter(([a]) => a.startsWith(prefix)).sort());
  }

  /** Recompute every hash and balance from scratch. */
  verify() {
    let prev = "GENESIS";
    const bal = new Map();
    for (let i = 0; i < this.entries.length; i++) {
      const e = this.entries[i];
      if (e.seq !== i) return { ok: false, seq: i, reason: "sequence gap" };
      if (e.prev !== prev) return { ok: false, seq: i, reason: "chain broken (previous hash mismatch)" };
      if (hashEntry(e) !== e.hash) return { ok: false, seq: i, reason: "entry was modified (hash mismatch)" };
      bal.set(e.from, (bal.get(e.from) || 0) - e.amount);
      bal.set(e.to, (bal.get(e.to) || 0) + e.amount);
      prev = e.hash;
    }
    const total = [...bal.values()].reduce((a, b) => a + b, 0);
    if (total !== 0) return { ok: false, reason: `money not conserved (sum ${total})` };
    return { ok: true, entries: this.entries.length, head: prev };
  }

  /** Every entry touching one account, with a running balance: what a user sees. */
  statement(acct) {
    let run = 0;
    return this.entries
      .filter((e) => e.from === acct || e.to === acct)
      .map((e) => {
        const delta = e.to === acct ? e.amount : -e.amount;
        run += delta;
        return { seq: e.seq, ts: e.ts, type: e.type, ref: e.ref, memo: e.memo, delta, balance: run, hash: e.hash };
      });
  }

  toJSON() { return this.entries; }
  static fromJSON(arr) { return new Ledger(arr); }
}
