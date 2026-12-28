// Navegadores y Android de hace unos años no tienen .at()
for (const tipo of [Array, String]) {
  if (!tipo.prototype.at) {
    Object.defineProperty(tipo.prototype, 'at', {
      value(i) { const n = Math.trunc(i) || 0; return this[n < 0 ? this.length + n : n]; },
      writable: true, configurable: true,
    });
  }
}
