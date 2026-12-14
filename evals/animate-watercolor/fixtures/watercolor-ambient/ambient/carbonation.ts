/** Bubbles rise through the glass from evenly spaced sites, one after another. */
export const Carbonation = {
  sites: [0.2, 0.4, 0.6, 0.8],
  period: 1.2,
  radius: 1.5,

  draw(
    context: CanvasRenderingContext2D,
    box: [number, number, number, number],
    elapsed: number,
  ): void {
    const [x, y, width, height] = box;
    context.fillStyle = "rgba(255, 255, 255, 0.7)";
    Carbonation.sites.forEach((site, index) => {
      const offset = (index * Carbonation.period) / Carbonation.sites.length;
      const phase =
        ((elapsed + offset) % Carbonation.period) / Carbonation.period;
      context.beginPath();
      context.arc(
        x + site * width,
        y + height - phase * height,
        Carbonation.radius,
        0,
        Math.PI * 2,
      );
      context.fill();
    });
  },
};
