#!/usr/bin/env node
// Assemble a flat Thought Palette draft.json into a library file that opens directly in the tool.
// Usage: node assemble.mjs <draft.json> [output.json] [--base <existing-library.json>]
//   default output: <library name>.json beside the draft (<library name>.perspective.json with --base)
// See SCHEMA.md for the draft format, id rules, and validation.
import { existsSync, readFileSync, realpathSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { createHash } from 'node:crypto'

const PROTECTED = ['未分類', '通用']
const PROTECTED_SUFFIX = { 未分類: 'u', 通用: 'g' }
const HEX_RE = /^#[0-9A-Fa-f]{6}$/
const SLUG_RE = /^[a-z0-9-]+$/
const RELATION_KINDS = ['depends', 'conflicts', 'reinforces']
const EXPORT_VERSION = 1
const isNum = (v) => typeof v === 'number' && Number.isFinite(v)

/** Stable id fragment: latin slug, plus an 8-char SHA-1 of the name when it holds non-ASCII text. */
function slugify(name) {
  const text = String(name)
  const slug = text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '')
  const hash = createHash('sha1').update(text, 'utf8').digest('hex').slice(0, 8)
  if (!slug) return hash
  return /[^\x00-\x7F]/.test(text) ? `${slug}-${hash}` : slug
}

/** Same rule as the tool's default "Save As" file name. */
function suggestFileName(storageName, suffix = '') {
  const printable = Array.from(String(storageName)).filter((ch) => ch.charCodeAt(0) >= 0x20).join('')
  const base = printable.replace(/[<>:"/\\|?*]/g, '').trim().replace(/[.\s]+$/, '')
  return `${base || 'library'}${suffix}.json`
}

function readJson(path) {
  return JSON.parse(readFileSync(path, 'utf-8').replace(/^﻿/, ''))
}

/** Comparable form of a path: resolves symlinks / 8.3 names when the file exists; case-insensitive on Windows. */
function samePath(a, b) {
  const norm = (p) => {
    let r = resolve(p)
    if (existsSync(r)) { try { r = realpathSync.native(r) } catch { /* keep resolved */ } }
    return process.platform === 'win32' ? r.toLowerCase() : r
  }
  return norm(a) === norm(b)
}

/** Element id with the library prefix. */
const withPrefix = (prefix, id) => (String(id).startsWith(`${prefix}.`) ? String(id) : `${prefix}.${id}`)
/** Element id without its library prefix: the part after the first `.`, or the whole id. */
const localPart = (id) => { const s = String(id); const i = s.indexOf('.'); return i < 0 ? s : s.slice(i + 1) }

function parseArgs(argv) {
  const positional = []
  let base = null
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === '--base') { base = argv[++i] ?? ''; continue }
    positional.push(argv[i])
  }
  return { draftPath: positional[0], outPath: positional[1], basePath: base }
}

function loadBase(basePath, errors) {
  let data
  try { data = readJson(basePath) } catch (e) { errors.push(`--base '${basePath}' cannot be read as JSON (${e.message})`); return null }
  const libs = Array.isArray(data) ? data : Array.isArray(data?.libraries) ? data.libraries : null
  if (!libs) { errors.push(`--base '${basePath}' is not a library file ({ version, exportedAt, libraries } or Library[])`); return null }
  if (libs.length !== 1) { errors.push(`--base '${basePath}' must contain exactly one library (found ${libs.length})`); return null }
  const lib = libs[0]
  if (typeof lib?.storage_id !== 'string' || !Array.isArray(lib.storage_element) || !Array.isArray(lib.paletas)) {
    errors.push(`--base '${basePath}' library is missing storage_id / storage_element / paletas`); return null
  }
  return lib
}

function main(argv) {
  const { draftPath, outPath: outArg, basePath } = parseArgs(argv)
  if (!draftPath || basePath === '') {
    console.error('Usage: node assemble.mjs <draft.json> [output.json] [--base <existing-library.json>]')
    return 2
  }
  let draft
  try { draft = readJson(draftPath) } catch (e) { console.error(`Cannot read draft '${draftPath}': ${e.message}`); return 2 }
  const errors = []
  const warnings = []

  const base = basePath ? loadBase(basePath, errors) : null
  if (basePath && !base) { report(errors, warnings, null, null); return 1 }

  if (!draft.library && !base) warnings.push(`draft has no 'library' name; using 'Analysis' (two projects without names would share the id lib-analysis)`)
  const draftLibrary = draft.library || 'Analysis'
  const library = base ? base.storage_name : draftLibrary
  if (base && draft.library && draft.library !== base.storage_name) {
    warnings.push(`draft library '${draft.library}' differs from base library '${base.storage_name}'; using the base name`)
  }
  const storageId = base ? base.storage_id : (draft.library_id || `lib-${slugify(library)}`)
  if (base && draft.library_id && draft.library_id !== base.storage_id) {
    warnings.push(`draft library_id '${draft.library_id}' ignored; using base storage_id '${base.storage_id}'`)
  }
  const prefix = storageId.replace(/^lib-/, '')
  const elements = draft.elements || []
  const palettes = draft.palettes || []

  // Base lookups: element id -> { cat, ele }; local part -> hit (only when unique); text -> id; storage cat name -> cat.
  const baseEle = new Map()
  const baseByLocal = new Map()
  const baseByText = new Map()
  const baseCatByName = new Map()
  if (base) {
    for (const c of base.storage_element) {
      if (!baseCatByName.has(c.cat_name)) baseCatByName.set(c.cat_name, c)
      for (const e of c.cat_ele || []) {
        const hit = { cat: c, ele: e }
        baseEle.set(e.ele_id, hit)
        const local = localPart(e.ele_id)
        baseByLocal.set(local, baseByLocal.has(local) ? null : hit) // null = ambiguous
        if (e.text && !baseByText.has(e.text)) baseByText.set(e.text, e.ele_id)
      }
    }
  }

  // Elements: draft id -> final ele_id; reused base elements stay in their base storage cat.
  const eleById = new Map()
  const finalId = new Map()
  let reusedCount = 0
  for (let i = 0; i < elements.length; i++) {
    const e = elements[i]
    const raw = e.id
    if (!raw) { errors.push(`elements[${i}] missing id`); continue }
    if (eleById.has(raw)) { errors.push(`duplicate element id '${raw}'`); continue }
    eleById.set(raw, e)
    const prefixed = withPrefix(prefix, raw)
    const hit = baseEle.get(String(raw)) ?? baseEle.get(prefixed) ?? baseByLocal.get(localPart(raw)) ?? null
    if (hit) {
      reusedCount++
      finalId.set(raw, hit.ele.ele_id)
      if (e.text && e.text !== hit.ele.text) warnings.push(`element '${raw}' text differs from the base library; merging keeps the base text`)
      if (e.storage_cat && e.storage_cat !== hit.cat.cat_name) warnings.push(`element '${raw}' stays in base storage cat '${hit.cat.cat_name}' (draft says '${e.storage_cat}')`)
      continue
    }
    if (!SLUG_RE.test(String(prefixed).slice(prefix.length + 1))) warnings.push(`element id '${raw}' is not a latin slug [a-z0-9-]`)
    if (!e.text) warnings.push(`element '${raw}' has empty text`)
    if (e.text && baseByText.has(e.text)) warnings.push(`new element '${raw}' has the same text as base element '${baseByText.get(e.text)}'; reuse that id to avoid a duplicate`)
    if (!e.storage_cat) warnings.push(`element '${raw}' has no storage_cat; filed under 未分類`)
    finalId.set(raw, prefixed)
  }
  // Palettes may reference an element by its draft id with or without the library prefix.
  const alias = new Map()
  for (const raw of finalId.keys()) {
    const s = String(raw)
    alias.set(s, raw)
    alias.set(s.startsWith(`${prefix}.`) ? s.slice(prefix.length + 1) : withPrefix(prefix, s), raw)
  }
  const toRaw = (id) => alias.get(String(id))
  {
    const seen = new Map()
    for (const [raw, id] of finalId) {
      if (seen.has(id)) errors.push(`elements '${seen.get(id)}' and '${raw}' resolve to the same ele_id '${id}'`)
      else seen.set(id, raw)
    }
  }

  // Storage cats: new elements are filed by name; reused elements go back to their exact base cat (by cat_id).
  const storageCats = new Map() // cat_id -> StorageCat
  const catClash = new Set()
  const storageCatId = (name) => {
    const b = baseCatByName.get(name)
    if (b) return b.cat_id
    return PROTECTED_SUFFIX[name] ? `scat-${PROTECTED_SUFFIX[name]}` : `scat-${slugify(name)}`
  }
  const ensureStorageCat = (catId, name) => {
    const existing = storageCats.get(catId)
    if (existing) {
      const key = `${existing.cat_name}\u0000${name}`
      if (existing.cat_name !== name && !catClash.has(key)) {
        catClash.add(key)
        errors.push(`storage cats '${existing.cat_name}' and '${name}' resolve to the same cat_id '${catId}'; rename one`)
      }
      return existing
    }
    const cat = { cat_id: catId, cat_name: name, cat_ele: [] }
    storageCats.set(catId, cat)
    return cat
  }
  for (const name of PROTECTED) ensureStorageCat(storageCatId(name), name)
  for (const e of elements) {
    if (!e.id || !finalId.has(e.id)) continue
    const id = finalId.get(e.id)
    const hit = baseEle.get(id)
    if (hit) { ensureStorageCat(hit.cat.cat_id, hit.cat.cat_name).cat_ele.push({ ele_id: id, text: hit.ele.text }); continue }
    const name = e.storage_cat || '未分類'
    ensureStorageCat(storageCatId(name), name).cat_ele.push({ ele_id: id, text: e.text || '' })
  }
  const storageElement = [...storageCats.values()]

  const referenced = new Set()
  const basePalIds = new Set(base ? base.paletas.map((p) => p.pal_id) : [])
  const palIds = new Map()
  const paletas = []
  const relationCounts = []

  palettes.forEach((p, pi) => {
    const pname = p.name || `Palette ${pi + 1}`
    const palId = p.id || `pal-${slugify(pname)}`
    if (palIds.has(palId)) errors.push(`palettes '${palIds.get(palId)}' and '${pname}' resolve to the same pal_id '${palId}'; set an explicit id`)
    else palIds.set(palId, pname)
    if (basePalIds.has(palId)) warnings.push(`palette '${pname}' id '${palId}' already exists in the base library; merging adds its cats into that palette and keeps its metadata, adding only the relation pairs it lacks`)
    const palKey = palId.replace(/^pal-/, '')

    const uCat = { cat_id: `pcat-${palKey}-u`, cat_name: '未分類', cat_base: 0, cat_factor: 1, cat_ele: [] }
    const gCat = { cat_id: `pcat-${palKey}-g`, cat_name: '通用', cat_base: 0, cat_factor: 1, cat_color: '#FFFFFF', cat_ele: [] }
    const protectedTargets = { 未分類: uCat, 通用: gCat }
    const outCats = [uCat, gCat]
    const catNameToId = new Map([['未分類', uCat.cat_id], ['通用', gCat.cat_id]])
    const seenInPalette = new Set()
    const groups = {}

    ;(p.cats || []).forEach((c, ci) => {
      const cname = c.name || `cat ${ci + 1}`
      let catBase = c.base ?? 0
      let factor = c.factor ?? 1
      if (!isNum(catBase)) { errors.push(`palette '${pname}' cat '${cname}' base is not numeric`); catBase = 0 }
      if (!isNum(factor)) { errors.push(`palette '${pname}' cat '${cname}' factor is not numeric`); factor = 1 }
      if (isNum(catBase) && catBase < 0) warnings.push(`palette '${pname}' cat '${cname}' has negative base (${catBase})`)

      const refs = []
      for (const pl of c.elements || []) {
        const ele = toRaw(pl.ele)
        if (ele === undefined) { errors.push(`palette '${pname}' cat '${cname}' references unknown element '${pl.ele}'`); continue }
        if (seenInPalette.has(ele)) { errors.push(`palette '${pname}' references element '${ele}' more than once`); continue }
        seenInPalette.add(ele)
        referenced.add(ele)
        let val = pl.val ?? 0
        if (!isNum(val)) { errors.push(`palette '${pname}' cat '${cname}' element '${ele}' val is not numeric`); val = 0 }
        else if (val < -5 || val > 5) warnings.push(`palette '${pname}' cat '${cname}' element '${ele}' val ${val} outside -5..+5`)
        refs.push({ ele_id: finalId.get(ele), val, index: refs.length })
      }

      let color = c.color ?? null
      if (color !== null && !HEX_RE.test(String(color))) {
        errors.push(`palette '${pname}' cat '${cname}' color '${color}' is not #RRGGBB`); color = null
      }

      if (protectedTargets[cname]) {
        const target = protectedTargets[cname]
        target.cat_base = catBase
        target.cat_factor = factor
        if (c.group) groups[target.cat_id] = c.group
        if (cname === '未分類' && color) target.cat_color = color
        for (const r of refs) { r.index = target.cat_ele.length; target.cat_ele.push(r) }
        return
      }

      const catId = c.id || `pcat-${palKey}-${slugify(cname)}`
      if ([...catNameToId.values()].includes(catId)) {
        errors.push(`palette '${pname}' cat '${cname}' resolves to an id already used in this palette ('${catId}'); set an explicit id`)
      }
      catNameToId.set(cname, catId)
      if (c.group) groups[catId] = c.group
      const cat = { cat_id: catId, cat_name: cname, cat_base: catBase, cat_factor: factor, cat_ele: refs }
      if (color) cat.cat_color = color
      outCats.push(cat)
    })

    if (!gCat.cat_ele.length) warnings.push(`palette '${pname}' has an empty 通用 cat; consider cross-cutting elements (documentation health, conventions, DX)`)

    const named = outCats.filter((c) => !PROTECTED.includes(c.cat_name))
    if (named.length > 21) errors.push(`palette '${pname}' has ${named.length} named cats (max 21)`)
    else if (named.length > 11) warnings.push(`palette '${pname}' has ${named.length} named cats (>11 may fatigue the user)`)

    const metadata = { ...p.metadata }
    if (p.kind) metadata.kind = p.kind
    if ('relations' in metadata || 'relations_version' in metadata) {
      warnings.push(`palette '${pname}' metadata.relations / relations_version ignored; write relations in the palette's 'relations' array`)
      delete metadata.relations
      delete metadata.relations_version
    }
    if (Object.keys(groups).length && metadata.cat_groups === undefined) metadata.cat_groups = groups

    // Element relations (per palette).
    const relations = []
    const pairs = new Set()
    ;(p.relations || []).forEach((r, ri) => {
      const where = `palette '${pname}' relations[${ri}]`
      const a = toRaw(r?.a) ?? r?.a
      const b = toRaw(r?.b) ?? r?.b
      const ab = r?.ab ?? 0
      const ba = r?.ba ?? 0
      let ok = true
      for (const [end, id] of [['a', a], ['b', b]]) {
        if (!seenInPalette.has(id)) { errors.push(`${where} ${end} '${id}' is not an element referenced by this palette`); ok = false }
      }
      if (a === b) { errors.push(`${where} links '${a}' to itself`); ok = false }
      for (const [k, v] of [['ab', ab], ['ba', ba]]) {
        if (!Number.isInteger(v) || v < 0 || v > 5) { errors.push(`${where} ${k} ${JSON.stringify(v)} is not an integer 0..5`); ok = false }
      }
      if (ab === 0 && ba === 0) { errors.push(`${where} has ab = ba = 0 (no relation)`); ok = false }
      if (r?.kind !== undefined && !RELATION_KINDS.includes(r.kind)) { errors.push(`${where} kind '${r.kind}' is not one of ${RELATION_KINDS.join(' / ')}`); ok = false }
      const pairKey = [a, b].map(String).sort().join('\u0000')
      if (ok && pairs.has(pairKey)) { errors.push(`${where} duplicates the pair '${a}' / '${b}'`); ok = false }
      if (!ok) return
      pairs.add(pairKey)
      const out = { a: finalId.get(a), b: finalId.get(b), ab, ba }
      if (r.kind !== undefined) out.kind = r.kind
      if (r.note) out.note = String(r.note)
      relations.push(out)
    })
    if (relations.length > 2 * seenInPalette.size) {
      warnings.push(`palette '${pname}' has ${relations.length} relations for ${seenInPalette.size} elements; keep only the ones that matter for the overview`)
    }
    if (relations.length) {
      metadata.relations = relations
      metadata.relations_version = 1
    }
    relationCounts.push(relations.length)

    paletas.push({ pal_id: palId, pal_name: pname, metadata, cats: outCats })
  })

  for (const [raw, id] of finalId) {
    if (!referenced.has(raw) && !baseEle.has(id)) warnings.push(`element '${raw}' is not referenced by any palette`)
  }

  const lib = { storage_id: storageId, storage_name: library, storage_element: storageElement, paletas }
  const output = { version: EXPORT_VERSION, exportedAt: new Date().toISOString(), libraries: [lib] }

  const outPath = outArg || join(dirname(draftPath), suggestFileName(library, base ? '.perspective' : ''))
  if (basePath && samePath(outPath, basePath)) {
    errors.push(`output '${outPath}' is the --base library file; write the new perspective to a separate file`)
  } else if (!outArg && existsSync(outPath)) {
    errors.push(`default output '${outPath}' already exists (it may be a library file the tool writes back to); pass an explicit output path to write anyway`)
  }

  report(errors, warnings, lib, { outPath, relationCounts, base: !!base, reusedCount, newCount: finalId.size - reusedCount })
  if (errors.length) { console.error(`\nNOT written: resolve ${errors.length} error(s) first.`); return 1 }
  writeFileSync(outPath, JSON.stringify(output, null, 2), 'utf-8')
  console.log(`\nWrote ${outPath}`)
  return 0
}

// Cat total = base + factor × Σval; negative = Σ of per-element (base + factor × val) below 0
function catScores(cat) {
  const vals = cat.cat_ele.map((r) => (typeof r.val === 'number' ? r.val : 0))
  const totalRaw = cat.cat_base + cat.cat_factor * vals.reduce((a, v) => a + v, 0)
  let negativeRaw = 0
  for (const v of vals) { const term = cat.cat_base + cat.cat_factor * v; if (term < 0) negativeRaw += term }
  return { totalRaw, negativeRaw }
}

function report(errors, warnings, lib, info) {
  console.log('=== Thought Palette assembly ===')
  if (lib) {
    console.log(`library: ${lib.storage_name} (id ${lib.storage_id})`)
    console.log(`output: ${info.outPath}`)
    console.log(`storage cats: ${lib.storage_element.length}, elements: ${lib.storage_element.reduce((a, c) => a + c.cat_ele.length, 0)}`)
    if (info.base) console.log(`base: ${info.reusedCount} element(s) reused, ${info.newCount} new`)
    lib.paletas.forEach((p, i) => {
      const named = p.cats.filter((c) => !PROTECTED.includes(c.cat_name))
      console.log(`palette '${p.pal_name}' (id ${p.pal_id}, ${p.metadata.kind || '-'}): ${named.length} named cats, ${p.cats.reduce((a, c) => a + c.cat_ele.length, 0)} refs, ${info.relationCounts[i]} relations`)
      // Scores use the tool's formulas: 未分類 is not scored; integers via Math.trunc.
      // Palette totals sum the scored cats' raw values, then truncate once.
      let totalFloat = 0
      let negFloat = 0
      for (const c of p.cats) {
        if (c.cat_name === '未分類') continue
        const s = catScores(c)
        totalFloat += s.totalRaw
        negFloat += s.negativeRaw
        console.log(`  cat '${c.cat_name}': ${c.cat_ele.length} element(s), total ${Math.trunc(s.totalRaw)}, negative ${Math.trunc(s.negativeRaw)}`)
      }
      console.log(`  palette total: ${Math.trunc(totalFloat)}, negative total: ${Math.trunc(negFloat)}`)
    })
  }
  if (warnings.length) { console.log(`\n${warnings.length} WARNING(s):`); for (const w of warnings) console.log(`  ! ${w}`) }
  if (errors.length) { console.log(`\n${errors.length} ERROR(s):`); for (const e of errors) console.log(`  x ${e}`) }
  if (!errors.length && !warnings.length) console.log('no issues.')
}

process.exit(main(process.argv))
