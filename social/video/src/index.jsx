import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { SpinachDeadline, FPS, TOTAL } from './SpinachDeadline.jsx';
import { Boards, BOARD_FRAMES } from './Storyboards.jsx';

// One composition per short. 1080x1920, 30 fps. Render:
//   npx remotion render src/index.jsx SpinachDeadline out/spinach-deadline.mp4 \
//     --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
const Root = () => (
  <>
    <Composition id="SpinachDeadline" component={SpinachDeadline} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition id="SpinachDeadlineTikTok" component={SpinachDeadline} defaultProps={{ tiktok: true }} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition id="Boards" component={Boards} durationInFrames={BOARD_FRAMES} fps={FPS} width={1080} height={1920} />
  </>
);

registerRoot(Root);
