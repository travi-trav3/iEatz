import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { SpinachDeadline, FPS, TOTAL } from './SpinachDeadline.jsx';
import { Boards, BOARD_FRAMES } from './Storyboards.jsx';
import { ChickenNights, CN_TOTAL } from './ChickenNights.jsx';
import { DoorbellNights, DB_TOTAL } from './DoorbellNights.jsx';
import { ReceiptScroll, RS_TOTAL } from './ReceiptScroll.jsx';
import { SauceShelf, SS_TOTAL } from './SauceShelf.jsx';
import { FridgePlan, FP_TOTAL } from './FridgePlan.jsx';
import { SinceNoon, SN_TOTAL } from './SinceNoon.jsx';
import { EggCarton, EC_TOTAL } from './EggCarton.jsx';
import { Couch, CO_TOTAL } from './Couch.jsx';
import { GymBag, GB_TOTAL } from './GymBag.jsx';
import { FPS3D } from './photoreal.jsx';

// One composition per short. 1080x1920, 30 fps. Render:
//   npx remotion render src/index.jsx SpinachDeadline out/spinach-deadline.mp4 \
//     --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
const Root = () => (
  <>
    <Composition id="SpinachDeadline" component={SpinachDeadline} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition id="SpinachDeadlineTikTok" component={SpinachDeadline} defaultProps={{ tiktok: true }} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition id="Boards" component={Boards} durationInFrames={BOARD_FRAMES} fps={FPS} width={1080} height={1920} />
    <Composition id="ChickenNights" component={ChickenNights} durationInFrames={CN_TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition id="DoorbellNights" component={DoorbellNights} durationInFrames={DB_TOTAL} fps={FPS} width={1080} height={1920} />
    <Composition id="ReceiptScroll" component={ReceiptScroll} durationInFrames={RS_TOTAL} fps={FPS} width={1080} height={1920} />
    {/* photoreal: picture from Blender, type laid over it here, 24 fps, built with build3d.sh */}
    <Composition id="SauceShelf" component={SauceShelf} durationInFrames={SS_TOTAL} fps={FPS3D} width={1080} height={1920} />
    <Composition id="FridgePlan" component={FridgePlan} durationInFrames={FP_TOTAL} fps={FPS3D} width={1080} height={1920} />
    <Composition id="SinceNoon" component={SinceNoon} durationInFrames={SN_TOTAL} fps={FPS3D} width={1080} height={1920} />
    <Composition id="EggCarton" component={EggCarton} durationInFrames={EC_TOTAL} fps={FPS3D} width={1080} height={1920} />
    <Composition id="Couch" component={Couch} durationInFrames={CO_TOTAL} fps={FPS3D} width={1080} height={1920} />
    <Composition id="GymBag" component={GymBag} durationInFrames={GB_TOTAL} fps={FPS3D} width={1080} height={1920} />
  </>
);

registerRoot(Root);
