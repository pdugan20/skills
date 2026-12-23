# Opening the account sheet

Release build on an iPhone 15, captured with the app's tracing.

| Time | Event |
| --- | --- |
| 0 ms | Tap on Account |
| 4 ms | Sheet mounts and starts GET /v1/account/summary |
| 4 to 778 ms | JS and UI threads idle |
| 4 to 774 ms | Server span account.summary: 770 ms |
| 778 ms | Response parsed, one state publication |
| 784 ms | Summary revealed |
