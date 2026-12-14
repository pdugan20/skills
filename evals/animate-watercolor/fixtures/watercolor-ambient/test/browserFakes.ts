/** Fakes for the browser APIs the player uses, so tests can step frames by hand. */

export interface Draw {
  kind: "image" | "arc";
  x: number;
  y: number;
}

export interface FakeFrames {
  /** Runs one frame every 16 ms until the given number of milliseconds has passed. */
  run(milliseconds: number): void;
  /** How many frame callbacks are waiting. */
  pending(): number;
}

export function installBrowserFakes(): FakeFrames {
  // The page has been open for a second when the player starts, as in a browser.
  let now = 1000;
  let nextId = 1;
  const callbacks = new Map<number, FrameRequestCallback>();
  Object.defineProperty(performance, "now", {
    value: () => now,
    configurable: true,
  });
  globalThis.requestAnimationFrame = (
    callback: FrameRequestCallback,
  ): number => {
    const id = nextId++;
    callbacks.set(id, callback);
    return id;
  };
  globalThis.cancelAnimationFrame = (id: number): void => {
    callbacks.delete(id);
  };
  globalThis.Image = class {
    complete = true;
    src = "";
  } as unknown as typeof Image;
  return {
    run(milliseconds: number): void {
      const end = now + milliseconds;
      while (now < end) {
        now += 16;
        const due = [...callbacks.values()];
        callbacks.clear();
        for (const callback of due) {
          callback(now);
        }
      }
    },
    pending: () => callbacks.size,
  };
}

/** A canvas whose context records what the latest frame drew. */
export function fakeCanvas(): { canvas: HTMLCanvasElement; draws: Draw[] } {
  const draws: Draw[] = [];
  const context = {
    globalAlpha: 1,
    fillStyle: "",
    clearRect: (): void => {
      draws.length = 0;
    },
    drawImage: (_still: unknown, x: number, y: number): void => {
      draws.push({ kind: "image", x, y });
    },
    beginPath: (): void => {},
    fill: (): void => {},
    arc: (x: number, y: number): void => {
      draws.push({ kind: "arc", x, y });
    },
  };
  const canvas = {
    width: 240,
    height: 320,
    getContext: () => context,
  } as unknown as HTMLCanvasElement;
  return { canvas, draws };
}
