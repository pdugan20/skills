import assert from "node:assert/strict";
import { test } from "node:test";
import { WatercolorPlayer } from "../player/WatercolorPlayer.ts";
import { fakeCanvas, installBrowserFakes } from "./browserFakes.ts";

const frames = installBrowserFakes();

test("the first play reveals every region by the end of the score", () => {
  const { canvas, draws } = fakeCanvas();
  new WatercolorPlayer(canvas, "beer-can-and-glass").play();
  frames.run(2300);
  assert.equal(draws.filter((draw) => draw.kind === "image").length, 4);
});

test("halfway through, the glass body is still arriving", () => {
  const { canvas, draws } = fakeCanvas();
  new WatercolorPlayer(canvas, "beer-can-and-glass").play();
  frames.run(1000);
  assert.ok(
    draws.some(
      (draw) => draw.kind === "image" && draw.x === 150 && draw.y === 160,
    ),
  );
});
