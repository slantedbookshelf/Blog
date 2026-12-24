import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { fromHtml } from 'hast-util-from-html';
import { toText } from 'hast-util-to-text';
import { archiveCategories } from '../lib/archiveCategories';
import type { SearchDocument } from '../lib/documentSearch';
import { getPostSlug, withBase } from '../lib/site';

// Use the rendered headings so links match Astro's IDs, including duplicate headings.
function sectionsFromHtml(html: string) {
  const { children } = fromHtml(html, { fragment: true });
  const sections: SearchDocument['sections'] = [];
  let start = 0;
  let heading = '';
  let id = '';

  function finishSection(end: number) {
    const text = toText({ type: 'root', children: children.slice(start, end) })
      .replace(/\s+/g, ' ').trim();
    if (text || heading) sections.push({ heading, id, text });
  }

  children.forEach((node, i) => {
    if (node.type !== 'element' || !/^h[1-6]$/.test(node.tagName)) return;
    finishSection(i);
    heading = toText(node);
    id = String(node.properties.id ?? '');
    start = i + 1;
  });
  finishSection(children.length);
  return sections;
}

export const GET: APIRoute = async () => {
  const posts = await getCollection('posts', ({ data }) => !data.draft);
  const documents: SearchDocument[] = posts
    .sort((a, b) => b.data.pubDate.getTime() - a.data.pubDate.getTime())
    .map(({ id, data, rendered }) => ({
      title: data.title,
      url: withBase(`/posts/${getPostSlug(id)}/`),
      description: data.description,
      keywords: [...new Set([...archiveCategories(data), data.category, ...data.tags])].join(' · '),
      sections: sectionsFromHtml(rendered?.html ?? '')
    }));

  return Response.json(documents);
};
