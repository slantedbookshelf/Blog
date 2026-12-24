export interface SearchDocument {
  title: string;
  url: string;
  description: string;
  keywords: string;
  sections: { heading: string; id: string; text: string }[];
}

function excerpt(text: string, pattern: RegExp) {
  if (text.length <= 86) return text;
  const match = pattern.exec(text);
  const start = Math.max(0, (match?.index ?? 0) - 16);
  const end = start + Math.max(86, (match?.[0].length ?? 0) + 32);
  return (start ? '…' : '') + text.slice(start, end) + (text.length > end ? '…' : '');
}

function rankDocuments(documents: SearchDocument[], terms: RegExp[]) {
  // Keep one result per article. Terms can match both its metadata and a section.
  return documents.flatMap(({ title, url, keywords, description, sections }) => {
    let score = 0;
    const remaining: RegExp[] = [];
    for (const term of terms) {
      if (term.test(title)) score += 10;
      else if (term.test(keywords)) score += 5;
      else if (term.test(description)) score += 3;
      else remaining.push(term);
    }

    if (!remaining.length) {
      const keyword = terms.find(term => !term.test(title) && term.test(keywords));
      const detail = keyword ? keywords : excerpt(description, terms.find(term => term.test(description)) ?? terms[0]);
      return [{ title, url, detail, score }];
    }

    let best: SearchDocument['sections'][number] | undefined;
    let bestScore = 0;
    for (const section of sections) {
      if (!remaining.every(term => term.test(section.heading) || term.test(section.text))) continue;
      const weight = remaining.reduce((sum, term) => sum + (term.test(section.heading) ? 4 : 1), 0);
      if (weight > bestScore) {
        best = section;
        bestScore = weight;
      }
    }
    if (!best) return [];

    const { id, heading, text } = best;
    const term = remaining.find(word => !word.test(heading));
    const detail = term ? excerpt(text, term) : heading;
    return [{ title, url: id ? `${url}#${encodeURIComponent(id)}` : url, detail, score: score + bestScore }];
  }).sort((a, b) => b.score - a.score);
}

export function searchDocuments(documents: SearchDocument[], query: string) {
  const words = query.toLowerCase().trim()
    .replace(/[a-z0-9](?=\p{Script=Han})|\p{Script=Han}(?=[a-z0-9])/gu, '$& ')
    .split(/\s+/).filter(Boolean);
  if (!words.length) {
    const results = documents.slice(0, 5).map(({ title, url }) => ({ title, url, detail: '' }));
    return { results, pattern: null };
  }

  // Prefer whole short names (Go, Gin, Java), but still allow partial input as you type.
  const literals = [...new Set(words)].map(word => word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  let terms = literals.map(word => new RegExp(/^[a-z]{2,4}$/.test(word) ? `\\b${word}\\b` : word, 'i'));
  let results = rankDocuments(documents, terms);
  if (!results.length && terms.some(term => term.source.startsWith('\\b'))) {
    terms = literals.map(word => new RegExp(word, 'i'));
    results = rankDocuments(documents, terms);
  }
  return { results, pattern: new RegExp(terms.map(term => term.source).join('|'), 'gi') };
}
