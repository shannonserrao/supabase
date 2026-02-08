import { promises as fs } from 'node:fs'
import { basename, join } from 'node:path'

import type { Section } from '../../helpers.mdx.js'
import { BaseLoader, BaseSource } from './base.js'

/**
 * Common ligature replacements found in academic PDFs.
 */
const LIGATURE_MAP: Record<string, string> = {
  '\uFB00': 'ff',
  '\uFB01': 'fi',
  '\uFB02': 'fl',
  '\uFB03': 'ffi',
  '\uFB04': 'ffl',
  '\uFB05': 'ft',
  '\uFB06': 'st',
}

const LIGATURE_REGEX = new RegExp(Object.keys(LIGATURE_MAP).join('|'), 'g')

/**
 * Cleans up raw text extracted from academic PDFs.
 *
 * PDF text extraction often produces garbled output for academic papers:
 * - Words concatenated without spaces (e.g., "Coloredsegementsrepresent")
 * - Ligature characters not decoded (ﬁ, ﬂ, ﬀ, etc.)
 * - Hyphenated line breaks not rejoined
 * - Excessive whitespace or page artifacts
 */
export function cleanPdfText(raw: string): string {
  let text = raw

  // 1. Replace ligature characters
  text = text.replace(LIGATURE_REGEX, (match) => LIGATURE_MAP[match] ?? match)

  // 2. Rejoin hyphenated line breaks (e.g., "com-\nputation" → "computation")
  text = text.replace(/(\w)-\s*\n\s*(\w)/g, '$1$2')

  // 3. Collapse runs of whitespace within a line to a single space,
  //    but preserve paragraph breaks (double newlines)
  text = text.replace(/[ \t]+/g, ' ')
  text = text.replace(/ ?\n ?/g, '\n')
  text = text.replace(/\n{3,}/g, '\n\n')

  // 4. Fix missing spaces between concatenated words.
  //    Academic PDF extractors often drop spaces, producing runs like
  //    "Coloredsegementsrepresentdifferenttopics". We insert a space
  //    before a lowercase→uppercase transition that is NOT at the start
  //    of a word (i.e., camelCase-like boundaries within a run).
  text = text.replace(/([a-z])([A-Z])/g, '$1 $2')

  // 5. Fix missing spaces between a period/comma and the next word
  //    (e.g., "sentences.Fixed-size" → "sentences. Fixed-size")
  text = text.replace(/([.,;:!?])([A-Za-z])/g, '$1 $2')

  // 6. Fix missing spaces between a closing parenthesis and next word
  text = text.replace(/(\))([A-Za-z])/g, '$1 $2')

  // 7. Fix missing spaces between a word and opening parenthesis
  text = text.replace(/([a-zA-Z])(\()/g, '$1 $2')

  // 8. Remove common page header/footer artifacts:
  //    standalone page numbers on their own line
  text = text.replace(/^\s*\d{1,4}\s*$/gm, '')

  // 9. Trim leading/trailing whitespace
  text = text.trim()

  return text
}

/**
 * Splits cleaned PDF text into sections based on detected headings.
 *
 * Detects common academic paper heading patterns:
 * - Numbered sections: "1 Introduction", "2.1 Related Work"
 * - ALL CAPS headings: "ABSTRACT", "REFERENCES"
 * - Markdown-style headings (if present): "# Introduction"
 */
export function splitIntoSections(text: string): Section[] {
  const lines = text.split('\n')
  const sections: Section[] = []

  let currentHeading: string | undefined
  let currentSlug: string | undefined
  let currentLines: string[] = []

  const HEADING_PATTERNS = [
    // Numbered section: "1 Introduction", "2.1 Background", "A.1 Details"
    /^(?:[A-Z]\.?\d*|\d+(?:\.\d+)*)\s+[A-Z][A-Za-z\s:–-]{2,}$/,
    // ALL CAPS heading (at least 3 chars, standalone line)
    /^[A-Z][A-Z\s]{2,}$/,
    // Markdown-style heading
    /^#{1,6}\s+.+$/,
  ]

  function isHeading(line: string): boolean {
    const trimmed = line.trim()
    if (trimmed.length === 0 || trimmed.length > 120) return false
    return HEADING_PATTERNS.some((pattern) => pattern.test(trimmed))
  }

  function slugify(text: string): string {
    return text
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-|-$/g, '')
  }

  function flushSection() {
    const content = currentLines.join('\n').trim()
    if (content.length > 0) {
      sections.push({
        content,
        heading: currentHeading,
        slug: currentSlug,
      })
    }
    currentLines = []
  }

  for (const line of lines) {
    if (isHeading(line.trim())) {
      flushSection()
      const heading = line.trim().replace(/^#+\s+/, '')
      currentHeading = heading
      currentSlug = slugify(heading)
      currentLines.push(line)
    } else {
      currentLines.push(line)
    }
  }

  flushSection()

  // If no headings were detected, split into paragraph-based chunks
  if (sections.length <= 1 && text.length > 2000) {
    return splitIntoParagraphChunks(text)
  }

  return sections
}

/**
 * Fallback: splits text into chunks based on paragraph boundaries.
 * Targets roughly 1000-character chunks for embedding.
 */
function splitIntoParagraphChunks(text: string, targetSize = 1000): Section[] {
  const paragraphs = text.split(/\n\n+/)
  const sections: Section[] = []
  let currentChunk: string[] = []
  let currentLength = 0
  let chunkIndex = 0

  for (const paragraph of paragraphs) {
    const trimmed = paragraph.trim()
    if (trimmed.length === 0) continue

    if (currentLength + trimmed.length > targetSize && currentChunk.length > 0) {
      sections.push({
        content: currentChunk.join('\n\n'),
        heading: `Section ${++chunkIndex}`,
        slug: `section-${chunkIndex}`,
      })
      currentChunk = []
      currentLength = 0
    }

    currentChunk.push(trimmed)
    currentLength += trimmed.length
  }

  if (currentChunk.length > 0) {
    sections.push({
      content: currentChunk.join('\n\n'),
      heading: `Section ${++chunkIndex}`,
      slug: `section-${chunkIndex}`,
    })
  }

  return sections
}

async function createHash(content: string): Promise<string> {
  const encoder = new TextEncoder()
  const data = encoder.encode(content)
  const hashBuffer = await crypto.subtle.digest('SHA-256', data)
  const hashArray = Array.from(new Uint8Array(hashBuffer))
  return hashArray.map((byte) => byte.toString(16).padStart(2, '0')).join('')
}

export class PdfLoader extends BaseLoader {
  type = 'pdf' as const

  constructor(
    source: string,
    public dirPath: string
  ) {
    super(source, dirPath)
  }

  async load(): Promise<PdfSource[]> {
    const stat = await fs.stat(this.dirPath)

    if (stat.isFile() && this.dirPath.endsWith('.pdf')) {
      const filename = basename(this.dirPath)
      const path = this.dirPath.replace(/\.pdf$/, '')
      return [new PdfSource(this.source, path, this.dirPath, filename)]
    }

    const entries = await fs.readdir(this.dirPath)
    const pdfFiles = entries.filter((entry) => entry.endsWith('.pdf'))

    return pdfFiles.map((filename) => {
      const filePath = join(this.dirPath, filename)
      const path = `${this.dirPath}/${filename.replace(/\.pdf$/, '')}`
      return new PdfSource(this.source, path, filePath, filename)
    })
  }
}

export class PdfSource extends BaseSource {
  type = 'pdf' as const

  constructor(
    source: string,
    path: string,
    public filePath: string,
    public filename: string
  ) {
    super(source, path)
  }

  async process(): Promise<{
    checksum: string
    meta?: Record<string, unknown>
    ragIgnore?: boolean
    sections: Section[]
  }> {
    const buffer = await fs.readFile(this.filePath)
    // Import the lib directly to avoid pdf-parse's test file loading on require
    const pdfParse = (await import('pdf-parse/lib/pdf-parse.js')).default
    const pdfData = await pdfParse(buffer)

    const cleanedText = cleanPdfText(pdfData.text)
    const checksum = await createHash(cleanedText)
    const sections = splitIntoSections(cleanedText)

    const meta: Record<string, unknown> = {
      title: pdfData.info?.Title || this.filename.replace(/\.pdf$/, ''),
      author: pdfData.info?.Author,
      pageCount: pdfData.numpages,
      filename: this.filename,
    }

    this.checksum = checksum
    this.meta = meta
    this.sections = sections

    return {
      checksum,
      meta,
      sections,
    }
  }

  extractIndexedContent(): string {
    const title = (this.meta?.title as string) ?? this.filename
    const sections = this.sections ?? []
    const sectionText = sections.map(({ content }) => content).join('\n\n')
    return `# ${title}\n\n${sectionText}`
  }
}
