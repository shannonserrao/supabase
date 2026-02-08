import { promises as fs } from 'node:fs'
import { join } from 'node:path'
import { afterAll, beforeAll, describe, expect, it } from 'vitest'

import { cleanPdfText, PdfLoader, PdfSource, splitIntoSections } from './pdf'

describe('cleanPdfText', () => {
  it('should replace ligature characters', () => {
    expect(cleanPdfText('e\uFB03cient')).toBe('efficient')
    expect(cleanPdfText('\uFB01nd')).toBe('find')
    expect(cleanPdfText('a\uFB02oat')).toBe('afloat')
  })

  it('should rejoin hyphenated line breaks', () => {
    expect(cleanPdfText('compu-\ntation')).toBe('computation')
    expect(cleanPdfText('algo-\n  rithm')).toBe('algorithm')
  })

  it('should insert spaces at camelCase-like boundaries', () => {
    const input = 'ColoredSegmentsRepresentDifferentTopics'
    const result = cleanPdfText(input)
    expect(result).toBe('Colored Segments Represent Different Topics')
  })

  it('should fix missing spaces after punctuation', () => {
    expect(cleanPdfText('sentences.Fixed-size')).toBe('sentences. Fixed-size')
    expect(cleanPdfText('chunks,acommon')).toBe('chunks, acommon')
    expect(cleanPdfText('quality(Lewis')).toBe('quality (Lewis')
  })

  it('should fix missing spaces after closing parenthesis', () => {
    expect(cleanPdfText(')Toalleviate')).toBe(') Toalleviate')
  })

  it('should collapse excessive whitespace', () => {
    expect(cleanPdfText('hello   world')).toBe('hello world')
    expect(cleanPdfText('a\n\n\n\n\nb')).toBe('a\n\nb')
  })

  it('should remove standalone page numbers', () => {
    const input = 'Some text\n\n42\n\nMore text'
    const result = cleanPdfText(input)
    expect(result).not.toMatch(/^\s*42\s*$/m)
    expect(result).toContain('Some text')
    expect(result).toContain('More text')
  })

  it('should handle the concatenated academic paper text from the bug report', () => {
    const garbled =
      'Coloredsegementsrepresentdifferenttopicswithinthesampledocument:Purpleforpsychology'
    const result = cleanPdfText(garbled)
    // Should have spaces inserted at case transitions
    expect(result).not.toEqual(garbled)
    expect(result).toContain('Coloredsegementsrepresentdifferenttopicswithinthesampledocument')
    // The colon-to-uppercase transition should be fixed
    expect(result).toContain(': Purpleforpsychology')
  })
})

describe('splitIntoSections', () => {
  it('should detect numbered section headings', () => {
    const text = [
      '1 Introduction',
      'This is the introduction paragraph.',
      '',
      '2 Related Work',
      'This discusses related work.',
      '',
      '3 Methodology',
      'This describes the methodology.',
    ].join('\n')

    const sections = splitIntoSections(text)
    expect(sections.length).toBe(3)
    expect(sections[0].heading).toBe('1 Introduction')
    expect(sections[0].slug).toBe('1-introduction')
    expect(sections[0].content).toContain('introduction paragraph')
    expect(sections[1].heading).toBe('2 Related Work')
    expect(sections[2].heading).toBe('3 Methodology')
  })

  it('should detect ALL CAPS headings', () => {
    const text = ['ABSTRACT', 'This is the abstract.', '', 'INTRODUCTION', 'This is the intro.'].join(
      '\n'
    )

    const sections = splitIntoSections(text)
    expect(sections.length).toBe(2)
    expect(sections[0].heading).toBe('ABSTRACT')
    expect(sections[1].heading).toBe('INTRODUCTION')
  })

  it('should detect markdown-style headings', () => {
    const text = ['# Title', 'Content here.', '', '## Subsection', 'More content.'].join('\n')

    const sections = splitIntoSections(text)
    expect(sections.length).toBe(2)
    expect(sections[0].heading).toBe('Title')
    expect(sections[1].heading).toBe('Subsection')
  })

  it('should fall back to paragraph chunks for text without headings', () => {
    // Generate text longer than 2000 chars without any headings
    const longParagraph = 'This is a paragraph of text. '.repeat(100)
    const text = `${longParagraph}\n\n${longParagraph}\n\n${longParagraph}`

    const sections = splitIntoSections(text)
    expect(sections.length).toBeGreaterThan(1)
    sections.forEach((section) => {
      expect(section.heading).toBeDefined()
      expect(section.slug).toBeDefined()
      expect(section.content.length).toBeGreaterThan(0)
    })
  })

  it('should handle empty text', () => {
    const sections = splitIntoSections('')
    expect(sections.length).toBe(0)
  })
})

describe('PdfSource', () => {
  const testPdfPath = join(process.cwd(), '../../uploads/2025.findings-naacl.114.pdf')
  let pdfExists = false

  beforeAll(async () => {
    try {
      await fs.access(testPdfPath)
      pdfExists = true
    } catch {
      pdfExists = false
    }
  })

  it('should extract and clean text from an academic PDF', async () => {
    if (!pdfExists) {
      console.warn(`Skipping PDF integration test: ${testPdfPath} not found`)
      return
    }

    const source = new PdfSource('test', '/test/pdf', testPdfPath, '2025.findings-naacl.114.pdf')
    const result = await source.process()

    expect(result.checksum).toBeTruthy()
    expect(result.sections.length).toBeGreaterThan(0)
    expect(result.meta).toBeDefined()
    expect(result.meta?.filename).toBe('2025.findings-naacl.114.pdf')
    expect(result.meta?.pageCount).toBeGreaterThan(0)

    // Verify text is cleaned — no long runs of concatenated words
    const allContent = result.sections.map((s) => s.content).join(' ')
    expect(allContent.length).toBeGreaterThan(100)

    // The cleaned text should have spaces — check that average word length
    // is reasonable (garbled text has very long "words")
    const words = allContent.split(/\s+/).filter((w) => w.length > 0)
    const avgWordLength = words.reduce((sum, w) => sum + w.length, 0) / words.length
    expect(avgWordLength).toBeLessThan(20)
  })

  it('should produce extractIndexedContent with title', async () => {
    if (!pdfExists) {
      console.warn(`Skipping PDF integration test: ${testPdfPath} not found`)
      return
    }

    const source = new PdfSource('test', '/test/pdf', testPdfPath, '2025.findings-naacl.114.pdf')
    await source.process()

    const indexed = source.extractIndexedContent()
    expect(indexed).toMatch(/^# .+/)
    expect(indexed.length).toBeGreaterThan(100)
  })
})

describe('PdfLoader', () => {
  const uploadsDir = join(process.cwd(), '../../uploads')
  let dirExists = false

  beforeAll(async () => {
    try {
      await fs.access(uploadsDir)
      dirExists = true
    } catch {
      dirExists = false
    }
  })

  it('should discover PDF files in a directory', async () => {
    if (!dirExists) {
      console.warn(`Skipping PdfLoader test: ${uploadsDir} not found`)
      return
    }

    const loader = new PdfLoader('test', uploadsDir)
    const sources = await loader.load()

    const pdfSources = sources.filter((s) => s.filename.endsWith('.pdf'))
    expect(pdfSources.length).toBeGreaterThan(0)
  })

  it('should load a single PDF file by path', async () => {
    const testPdfPath = join(uploadsDir, '2025.findings-naacl.114.pdf')
    let fileExists = false
    try {
      await fs.access(testPdfPath)
      fileExists = true
    } catch {
      fileExists = false
    }

    if (!fileExists) {
      console.warn(`Skipping single PDF test: ${testPdfPath} not found`)
      return
    }

    const loader = new PdfLoader('test', testPdfPath)
    const sources = await loader.load()

    expect(sources.length).toBe(1)
    expect(sources[0].filename).toBe('2025.findings-naacl.114.pdf')
  })
})
