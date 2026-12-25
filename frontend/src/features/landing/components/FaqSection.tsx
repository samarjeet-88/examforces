import { ChevronDown } from "lucide-react";
import { useState } from "react";

import { FAQ_ITEMS } from "../data/landingContent";

export function FaqSection() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);

  return (
    <section
      id="faq"
      className="w-full scroll-mt-16 border-t border-border bg-bg"
    >
      <div className="mx-auto grid max-w-[1120px] grid-cols-1 items-start gap-8 px-4 py-16 sm:px-6 lg:grid-cols-12 lg:gap-12 lg:px-8 lg:py-24">
        <div className="flex flex-col gap-3 lg:col-span-4">
          <h2 className="text-2xl font-semibold tracking-tight text-text sm:text-3xl">
            Frequently asked questions
          </h2>
          <p className="text-base leading-relaxed text-text-muted">
            Quick answers about pricing, accounts, and how questions are
            sourced.
          </p>
          <a
            href="mailto:hello@examforces.in"
            className="inline-flex min-h-11 w-fit items-center text-sm font-medium text-primary-text underline underline-offset-4 transition-opacity hover:opacity-80 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            Contact us
          </a>
        </div>

        <div className="w-full divide-y divide-border rounded-[var(--radius-card)] border border-border bg-surface lg:col-span-8">
          {FAQ_ITEMS.map((item, index) => {
            const isOpen = openIndex === index;
            const buttonId = `faq-trigger-${index}`;
            const panelId = `faq-panel-${index}`;

            return (
              <div key={item.question}>
                <h3>
                  <button
                    id={buttonId}
                    type="button"
                    aria-expanded={isOpen}
                    aria-controls={panelId}
                    onClick={() => setOpenIndex(isOpen ? null : index)}
                    className="flex min-h-14 w-full cursor-pointer items-center justify-between gap-4 px-5 py-4 text-left text-base font-medium text-text transition-colors hover:bg-surface-raised/60 focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-primary"
                  >
                    <span>{item.question}</span>
                    <ChevronDown
                      aria-hidden="true"
                      className={[
                        "h-4 w-4 shrink-0 text-text-muted transition-transform duration-200 motion-reduce:transition-none",
                        isOpen ? "rotate-180" : "",
                      ].join(" ")}
                    />
                  </button>
                </h3>
                <div
                  id={panelId}
                  role="region"
                  aria-labelledby={buttonId}
                  className={[
                    "grid transition-[grid-template-rows] duration-200 ease-out motion-reduce:transition-none",
                    isOpen ? "grid-rows-[1fr]" : "grid-rows-[0fr]",
                  ].join(" ")}
                >
                  <div className="overflow-hidden">
                    <p className="px-5 pb-5 text-base leading-relaxed text-text-muted">
                      {item.answer}
                    </p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

