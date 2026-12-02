# d02r "iEatz asked what kind of tired I am" (Instagram reel, Dec 2 2026)

A real iEatz screen recording (home screen meal bundles row, then the "New parent on a budget"
bundle) under a deep green headline band. Built outside render-footage.js because the layout is a
band over cropped app footage, which that script does not do.

    node bands.js                      # writes b1..b4.png (and .html) next to this file
    ./build.sh ../../../../assets/video/raw/dec/app-meal-bundles.mp4 out.mp4

Source: `ScreenRecording_11-02-2026 07-11-33_1.mp4` from the social inbox (raw footage is not in git).
The crops only remove the status bar, the avatar row and the tab bar; nothing on the app screen is
drawn or altered. Output is silent: Travis adds the track in Buffer (F-012).
