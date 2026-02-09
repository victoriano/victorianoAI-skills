#!/usr/bin/env node
/**
 * Image manipulation CLI using sharp.
 *
 * Commands:
 *   rembg <input> [--color white|black|auto] [--threshold 30] [--out path]
 *       Remove solid color background, output transparent PNG.
 *
 *   svg2png <input.svg> [--width 4096] [--out path]
 *       Convert SVG to PNG preserving transparency.
 *
 *   convert <input> [--format png|jpg|webp] [--width N] [--out path]
 *       Convert between formats or resize.
 *
 * All outputs default to /tmp/img-output.png
 */

import sharp from 'sharp'
import { readFileSync, writeFileSync } from 'fs'
import { resolve, extname, basename } from 'path'

const args = process.argv.slice(2)
const command = args[0]
const flags = {}
const positional = []

for (let i = 1; i < args.length; i++) {
  if (args[i] === '--color') flags.color = args[++i]
  else if (args[i] === '--threshold') flags.threshold = parseInt(args[++i])
  else if (args[i] === '--width') flags.width = parseInt(args[++i])
  else if (args[i] === '--height') flags.height = parseInt(args[++i])
  else if (args[i] === '--out') flags.out = args[++i]
  else if (args[i] === '--format') flags.format = args[++i]
  else positional.push(args[i])
}

const input = positional[0]
if (!command || !input) {
  console.log(`Usage:
  node img.mjs rembg <file> [--color white|black|auto] [--threshold 30] [--out path]
  node img.mjs svg2png <file.svg> [--width 4096] [--out path]
  node img.mjs convert <file> [--format png|jpg|webp] [--width N] [--out path]`)
  process.exit(1)
}

const inputPath = resolve(input)
const defaultOut = `/tmp/img-output.png`

if (command === 'svg2png') {
  const width = flags.width || 4096
  const outPath = flags.out || defaultOut
  await sharp(inputPath, { density: 300 })
    .resize(width)
    .png()
    .toFile(outPath)
  const info = await sharp(outPath).metadata()
  console.log(`PNG: ${outPath} (${info.width}x${info.height}, ${info.channels}ch, hasAlpha: ${info.hasAlpha})`)

} else if (command === 'rembg') {
  const threshold = flags.threshold || 30
  const outPath = flags.out || defaultOut

  const image = sharp(inputPath).ensureAlpha()
  const { data, info } = await image.raw().toBuffer({ resolveWithObject: true })
  const { width, height, channels } = info

  // Detect background color if auto
  let targetR, targetG, targetB
  if (flags.color === 'black') {
    targetR = 0; targetG = 0; targetB = 0
  } else if (flags.color === 'white' || !flags.color) {
    targetR = 255; targetG = 255; targetB = 255
  } else if (flags.color === 'auto') {
    // Sample corners to detect bg color
    const corners = [
      0, // top-left
      (width - 1) * 4, // top-right
      (height - 1) * width * 4, // bottom-left
      ((height - 1) * width + (width - 1)) * 4, // bottom-right
    ]
    let rSum = 0, gSum = 0, bSum = 0
    for (const offset of corners) {
      rSum += data[offset]; gSum += data[offset + 1]; bSum += data[offset + 2]
    }
    targetR = Math.round(rSum / 4)
    targetG = Math.round(gSum / 4)
    targetB = Math.round(bSum / 4)
    console.log(`Auto-detected bg color: rgb(${targetR}, ${targetG}, ${targetB})`)
  } else {
    // Parse hex color
    const hex = flags.color.replace('#', '')
    targetR = parseInt(hex.slice(0, 2), 16)
    targetG = parseInt(hex.slice(2, 4), 16)
    targetB = parseInt(hex.slice(4, 6), 16)
  }

  let removed = 0
  for (let i = 0; i < data.length; i += 4) {
    const r = data[i], g = data[i + 1], b = data[i + 2]
    const dist = Math.sqrt((r - targetR) ** 2 + (g - targetG) ** 2 + (b - targetB) ** 2)
    if (dist <= threshold) {
      data[i + 3] = 0 // transparent
      removed++
    } else if (dist <= threshold * 2) {
      // Smooth edge: partial transparency
      const alpha = Math.round(255 * (dist - threshold) / threshold)
      data[i + 3] = Math.min(data[i + 3], alpha)
      removed++
    }
  }

  await sharp(data, { raw: { width, height, channels: 4 } })
    .png()
    .toFile(outPath)

  const totalPixels = width * height
  console.log(`Removed ${removed} pixels (${(removed / totalPixels * 100).toFixed(1)}%) matching rgb(${targetR},${targetG},${targetB}) ±${threshold}`)
  console.log(`PNG: ${outPath} (${width}x${height}, transparent)`)

} else if (command === 'convert') {
  const format = flags.format || 'png'
  const outPath = flags.out || `/tmp/img-output.${format}`

  let pipeline = sharp(inputPath)
  if (flags.width) pipeline = pipeline.resize(flags.width, flags.height || null)

  if (format === 'png') await pipeline.png().toFile(outPath)
  else if (format === 'jpg' || format === 'jpeg') await pipeline.jpeg({ quality: 90 }).toFile(outPath)
  else if (format === 'webp') await pipeline.webp({ quality: 90 }).toFile(outPath)

  const info = await sharp(outPath).metadata()
  console.log(`${format.toUpperCase()}: ${outPath} (${info.width}x${info.height})`)

} else {
  console.error(`Unknown command: ${command}. Use: rembg, svg2png, convert`)
  process.exit(1)
}
