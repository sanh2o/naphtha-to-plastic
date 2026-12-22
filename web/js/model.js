/* Shared by the page and the tests. */
(function (root) {
  const eur = v => "€" + Math.round(v).toLocaleString("en-GB");
  const cents = c => (Math.abs(c) >= 100 ? "€" + (c / 100).toFixed(2) : Math.abs(c) < 0.05 ? "less than 0.1 cents" : c.toFixed(1) + " cents");
  /* grams of plastic, price in euros a tonne -> euro cents */
  const cost = (g, price) => g * price / 1e4;
  const change = (g, step, p) => ({ mid: cost(g, step * p.mid), lo: cost(g, step * p.lo), hi: cost(g, step * p.hi) });
  function verdict(g, step, D) {
    const now = cost(g, D.eu_hdpe), us = cost(g, D.us_hdpe), s = `The plastic in it cost about ${cents(now)} at the 2025 price inside the EU, or ${cents(us)} at the price American plastic landed for.`;
    if (!step) return s;
    const c = change(g, Math.abs(step), D.passed.eu_pe);
    return s + ` If naphtha gets €${Math.abs(step)} a tonne ${step > 0 ? "dearer" : "cheaper"}, expect the plastic to cost about ${cents(c.mid)} ${step > 0 ? "more" : "less"} within two months (likely range ${cents(c.lo)} to ${cents(c.hi)}).`;
  }
  const api = { eur, cents, cost, change, verdict }; if (typeof module !== "undefined") module.exports = api; else root.NP = api;
})(this);
