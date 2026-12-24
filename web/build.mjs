import { build } from 'esbuild'
import { readFileSync, writeFileSync } from 'fs'
const r = await build({ entryPoints: ['web/main.js'], bundle: true, minify: true, write: false, format: 'iife', loader: { '.json': 'json' } })
const js = r.outputFiles[0].text.replace(/<\/script/g, '<\\/script')
writeFileSync('docs/index.html', readFileSync('web/index.html', 'utf8').replace('<!--APP-->', () => `<script>${js}</script>`))
