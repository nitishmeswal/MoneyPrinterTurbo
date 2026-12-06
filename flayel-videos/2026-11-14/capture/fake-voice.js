// Injected before the page loads: a scripted speech recogniser standing in for the browser's
// SpeechRecognition, so the real "Speak your project" UI runs as it does for a visitor, with a
// known line of speech. Words arrive as interim results, then each sentence is finalised.
(() => {
  const SCRIPT = window.__FLAYEL_VOICE__ || [];
  let played = false;
  class FakeRecognition {
    constructor() {
      this.continuous = true;
      this.interimResults = true;
      this.lang = 'en-US';
      this.onresult = null;
      this.onend = null;
      this.onerror = null;
      this.onstart = null;
      this._timers = [];
      this._live = false;
    }
    start() {
      this._live = true;
      setTimeout(() => this.onstart && this.onstart(new Event('start')), 30);
      if (played) return; // the page restarts us after each pause; the script plays once
      played = true;
      const finals = [];
      let at = 500;
      SCRIPT.forEach((sentence) => {
        const words = sentence.split(' ');
        words.forEach((_, i) => {
          at += 230 + (i % 3) * 40;
          const partial = words.slice(0, i + 1).join(' ');
          this._timers.push(setTimeout(() => this._emit([...finals], partial), at));
        });
        at += 380;
        this._timers.push(
          setTimeout(() => {
            finals.push(sentence);
            this._emit([...finals], '');
          }, at)
        );
      });
      window.__FLAYEL_VOICE_DONE_AT__ = at;
    }
    _emit(finals, interim) {
      if (!this._live || !this.onresult) return;
      const results = finals.map((t) => Object.assign([{ transcript: t, confidence: 0.94 }], { isFinal: true }));
      if (interim) results.push(Object.assign([{ transcript: interim, confidence: 0.8 }], { isFinal: false }));
      this.onresult({ resultIndex: 0, results });
    }
    stop() {
      this._live = false;
      setTimeout(() => this.onend && this.onend(new Event('end')), 40);
    }
    abort() {
      this._live = false;
      this._timers.forEach(clearTimeout);
      setTimeout(() => this.onend && this.onend(new Event('end')), 20);
    }
    addEventListener(type, fn) {
      this['on' + type] = fn;
    }
    removeEventListener() {}
  }
  window.SpeechRecognition = FakeRecognition;
  window.webkitSpeechRecognition = FakeRecognition;
})();
