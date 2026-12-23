# Build 412 to 413

App/Observability/ObservabilityConfig.swift

```diff
-        options.tracesSampleRate = 0.0
+        options.tracesSampleRate = 0.2
+        options.profilesSampleRate = 0.2
+        options.sessionReplay.sessionSampleRate = 0.0
+        options.sessionReplay.onErrorSampleRate = 1.0
+        options.debug = true
```
