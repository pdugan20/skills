export interface DropletPath {
  x: number;
  top: number;
  base: number;
}

/** A condensation droplet runs down the outside of the glass. */
export const Droplet = {
  duration: 1.8,
  radius: 2.5,

  draw(
    context: CanvasRenderingContext2D,
    path: DropletPath,
    elapsed: number,
  ): void {
    const t = (elapsed % Droplet.duration) / Droplet.duration;
    const y = path.top + t * (path.base - path.top);
    context.fillStyle = "rgba(255, 255, 255, 0.85)";
    context.beginPath();
    context.arc(path.x, y, Droplet.radius, 0, Math.PI * 2);
    context.fill();
  },
};
