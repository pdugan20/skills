# Opening search, current build

Recorded on an iPhone 16 development build at 60 fps, from tap to settled.

- Frame 0: inbox at rest, search field at x = 16.
- Frame 1, the first moving frame: the search field is drawn at x = 28, then travels left. In frame 0 the inbox field's icon is a magnifying glass; from frame 1 it's the search screen field with a magnifying glass and a microphone.
- Frames 3 and 4 are identical. The JS thread shows ResultsPanel mounting and building its index during them.
- Frame 18: settled.
- With Reduce Motion on, the screens cross-fade in 200 ms. Keep that.
