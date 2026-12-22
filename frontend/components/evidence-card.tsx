"use client";

import React from "react";
import { ExternalLink, Globe } from "lucide-react";
import type { EvidenceItem } from "@/lib/types";
import { useI18n } from "@/components/i18n-provider";
import { Badge } from "@/components/ui/badge";
import { formatLabel } from "@/lib/utils";

export function EvidenceCard({ item }: { item: EvidenceItem }) {
  const { t } = useI18n();

  const directionMap: Record<
    string,
    { label: string; variant: "success" | "danger" | "neutral" }
  > = {
    supports: { label: t.evidence.supports, variant: "success" },
    contradicts: { label: t.evidence.contradicts, variant: "danger" },
    contextual: { label: t.evidence.contextual, variant: "neutral" },
  };
  const dir = directionMap[item.evidence_direction] || directionMap.contextual;

  return (
    <div className="rounded-lg border border-border bg-white p-3.5 transition-colors hover:border-slate-300">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <a
          href={item.source_url}
          target="_blank"
          rel="noopener noreferrer"
          dir="auto"
          className="group inline-flex items-start gap-1.5 text-sm font-semibold text-primary hover:underline text-start"
        >
          <span>{item.source_title}</span>
          <ExternalLink className="mt-0.5 h-3.5 w-3.5 shrink-0 opacity-70 group-hover:opacity-100" />
        </a>
        <div className="flex items-center gap-1.5">
          <Badge variant={dir.variant}>{dir.label}</Badge>
          <Badge variant="outline" className="text-[11px]">
            {formatLabel(item.source_type)}
          </Badge>
        </div>
      </div>

      <div className="mt-1.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted-foreground">
        <span className="inline-flex items-center gap-1" dir="ltr">
          <Globe className="h-3 w-3" />
          {item.publisher || t.evidence.unknownPublisher}
        </span>
        {item.publication_date && (
          <span>
            {t.evidence.publishedLabel}: {item.publication_date}
          </span>
        )}
        {item.extraction_limited && (
          <span className="text-amber-700">{t.evidence.limitedExtract}</span>
        )}
      </div>

      {item.relevant_excerpt && (
        <p
          dir="auto"
          className="mt-2 text-xs leading-relaxed text-slate-600 line-clamp-3"
        >
          “{item.relevant_excerpt}”
        </p>
      )}
    </div>
  );
}
