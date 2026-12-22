"use client";

import React from "react";
import { BookOpen } from "lucide-react";
import type { EvidenceItem } from "@/lib/types";
import { useI18n } from "@/components/i18n-provider";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { EvidenceCard } from "@/components/evidence-card";

export function CitationList({ sources }: { sources: EvidenceItem[] }) {
  const { t } = useI18n();

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <BookOpen className="h-5 w-5 text-primary shrink-0" />
          {t.citations.title} ({sources.length})
        </CardTitle>
        <CardDescription>{t.citations.description}</CardDescription>
      </CardHeader>
      <CardContent>
        {sources.length === 0 ? (
          <p className="rounded-lg border border-dashed border-border bg-slate-50 p-4 text-sm text-muted-foreground">
            {t.citations.empty}
          </p>
        ) : (
          <div className="grid gap-3 md:grid-cols-2">
            {sources.map((src) => (
              <EvidenceCard key={src.source_url} item={src} />
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
