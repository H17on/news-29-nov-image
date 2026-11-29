import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

// Resolve file paths
const currentDir = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(currentDir, 'entry.png');
const targetDirectory = process.env.MAKEFUN_OUTPUT_DIR || '/output';
const targetPath = join(targetDirectory, 'entry.png');

// Ensure target directory exists when testing locally
if (targetDirectory !== '/output' && !existsSync(targetDirectory)) {
  mkdirSync(targetDirectory, { recursive: true });
}

// Inspect source image
if (!existsSync(sourcePath)) {
  console.error(`Error: Source image not found at ${sourcePath}`);
  process.exit(1);
}

const fileStats = statSync(sourcePath);
const fileSize = fileStats.size;
const MAX_BYTES = 1024 * 1024; // 1 MiB
const MAX_DIMENSION = 1024;

if (fileSize > MAX_BYTES) {
  console.error(`Warning: entry.png exceeds 1 MiB limit (${fileSize} bytes > ${MAX_BYTES} bytes)`);
}

// Verify dimensions directly from PNG / JPEG header
try {
  const buffer = readFileSync(sourcePath);
  let imageWidth = 0;
  let imageHeight = 0;

  // Check for PNG signature
  if (
    buffer.length >= 24 &&
    buffer[0] === 0x89 &&
    buffer[1] === 0x50 &&
    buffer[2] === 0x4e &&
    buffer[3] === 0x47 &&
    buffer[4] === 0x0d &&
    buffer[5] === 0x0a &&
    buffer[6] === 0x1a &&
    buffer[7] === 0x0a
  ) {
    // IHDR chunk: width at 16, height at 20
    imageWidth = buffer.readUInt32BE(16);
    imageHeight = buffer.readUInt32BE(20);
  } else if (buffer.length >= 4 && buffer[0] === 0xff && buffer[1] === 0xd8) {
    // JPEG header parsing
    let offset = 2;
    while (offset < buffer.length - 8) {
      if (buffer[offset] !== 0xff) break;
      const marker = buffer[offset + 1];
      const length = buffer.readUInt16BE(offset + 2);
      // SOF markers
      if ((marker >= 0xc0 && marker <= 0xc3) || (marker >= 0xc5 && marker <= 0xc7) || (marker >= 0xc9 && marker <= 0xcb) || (marker >= 0xcd && marker <= 0xcf)) {
        imageHeight = buffer.readUInt16BE(offset + 5);
        imageWidth = buffer.readUInt16BE(offset + 7);
        break;
      }
      offset += 2 + length;
    }
  }

  if (imageWidth > MAX_DIMENSION || imageHeight > MAX_DIMENSION) {
    console.error(
      `Warning: entry.png dimensions ${imageWidth}x${imageHeight} exceed maximum allowed ${MAX_DIMENSION}x${MAX_DIMENSION}`
    );
  }
} catch (err) {
  console.error('Warning: Could not parse image headers for dimension verification:', err);
}

// Copy image to destination
copyFileSync(sourcePath, targetPath);
