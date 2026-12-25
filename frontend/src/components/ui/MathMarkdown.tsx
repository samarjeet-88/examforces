import ReactMarkdown from "react-markdown";
import rehypeKatex from "rehype-katex";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";

import type { QuestionAssetOut } from "../../types/api";

interface MathMarkdownProps {
  content: string;
  assets?: QuestionAssetOut[];
  inline?: boolean;
}

function resolveAssetUrls(
  content: string,
  assets: QuestionAssetOut[],
): string {
  const byId = new Map<string, string>();
  for (const asset of assets) {
    if (asset.id) {
      byId.set(asset.id, asset.url);
    }
  }
  return content.replace(/\(asset:([0-9a-fA-F-]+)\)/g, (match, id: string) => {
    const resolved = byId.get(id);
    return resolved ? `(${resolved})` : match;
  });
}

export function MathMarkdown({
  content,
  assets = [],
  inline = false,
}: MathMarkdownProps) {
  const prepared = assets.length > 0 ? resolveAssetUrls(content, assets) : content;

  return (
    <div
      className={
        inline
          ? "min-w-0 leading-relaxed text-text [&_.katex]:text-[1em] [&_p]:m-0"
          : "flex min-w-0 flex-col gap-3 text-base leading-relaxed text-text [&_.katex-display]:my-2 [&_.katex-display]:overflow-x-auto [&_.katex-display]:rounded-[var(--radius-control)] [&_.katex-display]:border [&_.katex-display]:border-border [&_.katex-display]:bg-bg [&_.katex-display]:px-4 [&_.katex-display]:py-3"
      }
    >
      <ReactMarkdown
        remarkPlugins={[remarkGfm, remarkMath]}
        rehypePlugins={[rehypeKatex]}
        components={{
          table: ({ children }) => (
            <div className="my-2 w-full overflow-x-auto rounded-[var(--radius-card)] border border-border">
              <table className="w-full min-w-[320px] border-collapse text-left text-sm text-text">
                {children}
              </table>
            </div>
          ),
          thead: ({ children }) => (
            <thead className="bg-surface-raised">{children}</thead>
          ),
          th: ({ children }) => (
            <th className="border-b border-border p-3 font-semibold text-text">
              {children}
            </th>
          ),
          td: ({ children }) => (
            <td className="border-t border-border p-3 align-top text-text">
              {children}
            </td>
          ),
          pre: ({ children }) => (
            <pre className="overflow-x-auto rounded-[var(--radius-control)] border border-border bg-bg p-4 font-mono text-xs leading-relaxed text-text">
              {children}
            </pre>
          ),
          code: ({ className, children, ...props }) => {
            const isBlock = Boolean(className?.includes("language-"));
            return (
              <code
                className={
                  isBlock
                    ? "font-mono text-xs"
                    : "rounded-[var(--radius-badge)] border border-border bg-bg px-1.5 py-0.5 font-mono text-[0.9em]"
                }
                {...props}
              >
                {children}
              </code>
            );
          },
          img: ({ src, alt }) => (
            <img
              src={src}
              alt={alt ?? "Question figure"}
              className="mx-auto my-2 max-h-96 w-auto rounded-[var(--radius-control)] border border-border bg-surface-raised/30 object-contain p-2"
            />
          ),
          ul: ({ children }) => (
            <ul className="list-disc space-y-1 pl-5">{children}</ul>
          ),
          ol: ({ children }) => (
            <ol className="list-decimal space-y-1 pl-5">{children}</ol>
          ),
        }}
      >
        {prepared}
      </ReactMarkdown>
    </div>
  );
}

export { MathMarkdown as QuestionRenderer };

