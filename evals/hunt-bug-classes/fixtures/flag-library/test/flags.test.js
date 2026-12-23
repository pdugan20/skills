import assert from "node:assert";
import test from "node:test";
import { isEnabled } from "../src/flags.js";

test("unknown flags are off", () => {
  assert.equal(isEnabled("missing-flag"), false);
});
