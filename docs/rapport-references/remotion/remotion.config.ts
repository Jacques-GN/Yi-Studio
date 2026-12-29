import {Config} from '@remotion/cli/config';

// Réglages alignés sur les 9 références : 720x1280, 30 i/s, H.264 + AAC.
// PNG (sans perte) : avec le format d'image JPEG, l'encodeur H.264 sortait en yuvj420p
// (pleine plage) au lieu du yuv420p attendu par la checklist QA.
Config.setVideoImageFormat('png');
Config.setJpegQuality(95);
Config.setCodec('h264');
Config.setCrf(18);
Config.setPixelFormat('yuv420p');
Config.setConcurrency(4);
Config.setChromiumOpenGlRenderer('angle');
Config.overrideWebpackConfig((config) => config);
