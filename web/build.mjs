import { build } from 'esbuild'
import { readFileSync, writeFileSync } from 'fs'
const r = await build({ entryPoints: ['web/main.js'], bundle: true, minify: true, write: false, format: 'iife', loader: { '.json': 'json' } })
const js = r.outputFiles[0].text.replace(/<\/script/g, '<\\/script'), font = (n, f) => `@font-face{font-family:${n};font-weight:300 800;font-display:swap;src:url(data:font/woff2;base64,${readFileSync(`web/fonts/${f}.woff2`, 'base64')}) format("woff2")}`
writeFileSync('docs/index.html', readFileSync('web/index.html', 'utf8').replace('/*BASE*/', () => font('Head', 'head') + font('Body', 'body') + readFileSync('web/base.css', 'utf8')).replace('<!--APP-->', () => `<script>${js}</script>`))
