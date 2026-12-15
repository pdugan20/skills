# Bug kinds

Charlie Cheever named these kinds after finding real bugs in his app Exact. His [post on implicit state machines](https://x.com/ccheever/status/2125524484857708594) came first, then a [thread of fifteen more](https://x.com/ccheever/status/2125875800838902272). The numbers follow his thread, and each entry's examples from Exact are his. The places each kind hides, how to confirm it and the usual fix were written for this skill.

## Contents

- [0. Implicit state machines](#0-implicit-state-machines)
- [1. Mid-flight cancellation and teardown](#1-mid-flight-cancellation-and-teardown)
- [2. Out-of-order arrival](#2-out-of-order-arrival)
- [3. Back doors](#3-back-doors)
- [4. Two sources of truth](#4-two-sources-of-truth)
- [5. Quadratic work, stack depth and allocation](#5-quadratic-work-stack-depth-and-allocation)
- [6. Trust boundaries](#6-trust-boundaries)
- [7. Halfway failure](#7-halfway-failure)
- [8. Asymmetric pairs](#8-asymmetric-pairs)
- [9. Boundaries](#9-boundaries)
- [10. Copy-paste drift](#10-copy-paste-drift)
- [11. Dropped plumbing](#11-dropped-plumbing)
- [12. Numeric narrowing, Unicode and escaping](#12-numeric-narrowing-unicode-and-escaping)
- [13. Check, then act](#13-check-then-act)
- [14. Fail-open defaults](#14-fail-open-defaults)
- [15. Bypassed tests](#15-bypassed-tests)

## 0. Implicit state machines

A process that is in one situation at a time, such as idle, saving, failed or done, is tracked by separate booleans, nullable fields and refs. Most combinations of those flags were never intended, and the bugs live in the combinations nobody decided. Charlie's first audit for this kind found four real bugs in Exact.

It hides where several flags describe one process (`isLoading`, `isSaving`, `error`, `result`, `dismissed`), where a flag is set in one place and cleared in several, in refs and latches that survive a change of route or record, and in status fields written without checking the current status. That last pattern can revive a terminal state such as `cancelled`. Watch flags such as "dismissed" or "completed" that live as long as the app but should reset for each account, forms that stay editable while a submit awaits so the sent, saved and displayed values diverge, and filtered lists that are empty while more pages exist, so nothing ever asks for the next page.

To confirm it, list the situations the flags can encode. Then ask what each event does in each situation, including a new request, an error, a cancel, a retry and a change of the selected record. A combination the code can reach and nobody handles is a bug.

The usual fix replaces the flags with one value that has named cases and keeps its transitions in one place.

## 1. Mid-flight cancellation and teardown

Work starts asynchronously, then its owner is cancelled, closed or unmounted before the work finishes, and the completion touches something that no longer exists. In Exact, a worker teardown freed a WebAssembly handle while queued animation-frame callbacks still fired, and a pending timer brought a closed host back to life.

It hides in timers, intervals, animation frames, subscriptions, sockets, listeners and promises started by anything that can close. It also hides in cleanup functions that capture stale values and in native, GPU or WebAssembly resources freed while callbacks still hold them. Cancelling a caller that waits on a shared task doesn't cancel the shared work, so the caller can still wait past its own deadline. Startup and warm-up work that captured a user ID before sign-out can finish and write that user's data after the purge.

To confirm it, follow the close, cancel or unmount path and list everything the owner started. Each item must stop, or must be ignored once the owner has closed. Anything else is a bug.

The usual fix cancels pending work on close, checks the owner's state in every callback and frees resources only after pending work drains.

## 2. Out-of-order arrival

A late reply, retry or event arrives after the state moved on and overwrites newer state. In Exact, fast camera switches raced an unsynchronized capture callback, and a WebAssembly message arriving mid-turn overwrote the active closure context.

It hides in async handlers that assign shared state after an `await` with no request ID, generation counter, abort signal or check of the current selection. Watch type-ahead search, record switching, filters, replacement uploads, retries and webhooks that can arrive out of order. A late acknowledgement or rollback can clear or restore a value after a newer write to the same key. Work taken from a queue in order can still finish out of order when two drains of the queue overlap.

To confirm it, start slow request A and then fast request B. Let B resolve, then A. If A's result replaces B's, it's a bug. A guard counts only when it covers every write after the `await`, including loading flags.

The usual fix tags each request and drops stale replies, aborts the previous request, or compares versions before applying an event.

## 3. Back doors

A secondary path reaches the same operation as the main path and walks around its safety checks. In Exact, helper calls bypassed narrowed permission grants, and secondary callers could open sign-in UI that was supposed to wait for a user action.

It hides in bulk and batch endpoints, admin tools, CLI and RPC handlers, webhooks, deep links, internal helpers, legacy routes, and guest or promotional exceptions that reach an operation guarded somewhere else.

To confirm it, list every caller of the guarded operation. Compare each one with the main path for authentication, permissions, validation, size limits, rate limits and billing.

The usual fix moves the check into the operation itself or sends every caller through one guarded entry point.

## 4. Two sources of truth

The same fact is stored in two places that drift apart, such as a value and its cache, a prop and the local state copied from it, or a table and a denormalized copy. In Exact, incremental updates left stale cross-node rows, and garbage collection reclaimed live hover colors that a second table still tracked.

It hides in caches and memoization, state initialized from props, derived tables, in-memory copies of stored data, indexes kept beside the data, and list keys that stay the same across different items.

To confirm it, find every write, delete, reset and cleanup of the primary copy. For each one, find the code that updates or invalidates the second copy. A path with none is a bug.

The usual fix derives the second copy instead of storing it, or gives both copies one owner that updates them together.

## 5. Quadratic work, stack depth and allocation

Nested, cyclic or hostile input triggers unbounded recursion, quadratic or worse work, or giant allocations. In Exact, a cyclic `aria-labelledby` overflowed the stack, an untrusted SVG `<style>` caused a multi-gigabyte out-of-memory crash, and PNG buffers had no size cap.

It hides in recursion over references, includes, inheritance or parent links without a depth limit or a visited set. It also hides in list membership tests inside loops, string building in loops, regular expressions with nested quantifiers run on user text, buffers sized from a length field and decompression without an output cap.

To confirm it, construct the input, such as a cycle, a deep tree, a list of 100,000 items or a declared length of 4 GB, and trace what the code does with it. If nothing caps the work, it's a bug.

The usual fix adds depth limits and visited sets, uses sets or maps for lookups and checks sizes before allocating.

## 6. Trust boundaries

Data from a file, URL, network response or save state is trusted without validation. In Exact, `javascript:` URLs reached links, unvalidated remote refs reached `git fetch` as arguments, and corrupt saves aborted release builds.

It hides in URLs placed in links or fetched by a server, values written into HTML, SQL, shell commands or command arguments, file paths joined from input, deserialized data and parsers that crash on truncated input. An argument that starts with `-` can become an option.

To confirm it, trace one external value from where it enters to where it's used, and name the validation, escaping or bound at each step. A step with none is a bug.

The usual fix validates at the boundary against an allowlist, escapes for the destination format, passes `--` before positional arguments and returns a clean error for corrupt input.

## 7. Halfway failure

A multi-step write fails partway and leaves state half-changed or stuck. In Exact, a failed save of a payment was swallowed without rollback, so retries consumed an in-app purchase that was never recorded, and window flags changed before the GPU configuration that could fail.

It hides in functions that write to two systems in sequence, such as a database and a payment provider, in catch blocks that log and continue, in state changed before a step that can fail, and in external calls that a retry repeats.

To confirm it, make each step fail in turn. Follow what the retry, the next request or the cleanup job does with the state left behind.

The usual fix uses a transaction, runs the step most likely to fail first, records intent before the side effect, or passes an idempotency key to the external call.

## 8. Asymmetric pairs

Two operations that must agree, such as encode and decode, export and import, or validate and execute, quietly drift apart. In Exact, design tokens exported under names their own importer rejected, and a renderer required texture flags that the validator never checked.

It hides in serializers and parsers, migrations up and down, client and server schemas, and validators that check different rules from the code they protect. Timestamps often differ between the format they're written in and the format they're compared in.

To confirm it, round-trip realistic and edge values through both sides, including empty values, separators, quotes, Unicode and time zones. Read the pair side by side for fields one side drops.

The usual fix changes the side that loses information and adds a round-trip test with the value that broke it.

## 9. Boundaries

Zero, empty, maximum-size or off-by-one input breaks a loop or an allocator. In Exact, a 20-byte save header triggered a 1 GiB allocation before the length check, and a decoder read a count without checking the bytes remaining.

It hides in length fields used before checking the remaining bytes, `<` and `<=` in loop bounds, `items[0]` on lists that can be empty, truthiness checks that reject a valid zero, division by a count and size arithmetic that can overflow.

To confirm it, walk the code with 0, 1, an empty value, a negative value and the maximum.

The usual fix checks lengths against what's available before using them and tests the edges explicitly.

## 10. Copy-paste drift

Near-duplicate code lives in several platforms or files, and a fix landed in one copy and missed another. In Exact, a selection-bounds fix for macOS never reached iOS, and a display call left unguarded crashed Android 10 on launch.

It hides in per-platform adapters, sibling endpoints, parsers for related formats, sync and async versions of one function, and batch and single-item handlers.

To confirm it, search the history for recent fixes with `git log`, using words such as fix, guard and crash. Check each sibling for the same change, and diff siblings side by side.

The usual fix applies the change to every copy and, where practical, shares the code.

## 11. Dropped plumbing

A flag, scope, kind or init hook gets left off when a new path or target is wired up. In Exact, missing launch-init hooks silently dropped Android geofence and background wakes, and an image cache dropped the source kind, so assets with the same name collided.

It hides in wrappers that forward options or context, cache keys missing a distinguishing field, clones or spreads that drop metadata, new entry points or platform targets that skip setup older ones run, and cancellation signals not passed to child calls.

To confirm it, trace one option or field from the entry point to where it's used, through every wrapper, cache key and copy.

The usual fix passes the whole context, includes every distinguishing field in keys and shares entry-point setup.

## 12. Numeric narrowing, Unicode and escaping

Integers are silently truncated, values are coerced, or raw text goes unescaped where one format meets another. In Exact, 16-bit casts collided with `0xFFFF` sentinels, and nulls zeroed Google Pay totals.

It hides in casts to smaller integer types, floating point used for money, null coerced to zero or an empty string, string lengths counted in UTF-16 units where bytes or characters matter, and text written into HTML, JSON, CSV, URLs, regular expressions or shell commands without escaping for that format.

To confirm it, feed the edge values through, such as the largest value, a sentinel, null, a fraction, quotes, delimiters and an emoji, and check what comes out.

The usual fix checks ranges before narrowing, keeps money in integer minor units and escapes with the destination format's own encoder.

## 13. Check, then act

Code checks a precondition and then acts later, after another thread, request, file or revision changed what it checked. In Exact, background preview refreshes overwrote newer revisions, and an update's download and verify steps let a refused, corrupt bundle survive.

It hides in a read followed by an unconditional write, such as a `SELECT` and then an `UPDATE` without `WHERE status = ...`, in file existence checks before a read or delete, in balance or quota checks before an `await`, and in cleanup jobs acting on an old snapshot.

To confirm it, pause between the check and the act, run a competing change, then resume. If the act overwrites or ignores that change, it's a bug.

The usual fix makes the check and the act one atomic step with a conditional write, a lock or a version compare.

## 14. Fail-open defaults

Missing configuration, an unexpected exit code or an unknown status silently falls through as allowed or passed. In Exact, a test harness dropped refused steps and reported green, and a missed path in a nightly build script cached empty environment variables.

It hides in `default` and `else` branches of permission, validation and status code, lookups that return a permissive value for a missing key, `catch` blocks that return success, exit codes compared with a single failure value and feature gates that open when configuration is missing.

To confirm it, supply the missing, unknown or failing input and follow it to the decision.

The usual fix denies or fails on anything unrecognized and logs it.

## 15. Bypassed tests

A test can skip its check or bail out early and still pass. In Exact, a model checker skipped all 24 of its laws whenever a schedule hit a press event, and a pixel test skipped its rounded-corner checks if any border side was 0.

It hides in assertions inside `if` blocks, assertions inside loops over collections that can be empty, early returns, skips that depend on the environment or on a fixture being present, `try` blocks that swallow the expected failure, and mocks that check only that a call happened.

To confirm it, imagine the code under test broken in the way the test should catch. If the test can still pass, it's a bug.

The usual fix asserts the precondition, fails when nothing ran and checks that the test fails against a broken implementation.
