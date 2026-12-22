"use client";

import React from "react";
import { ShieldAlert } from "lucide-react";
import type { BehaviouralPattern, CriticalPhraseSignal } from "@/lib/types";
import { useI18n } from "@/components/i18n-provider";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatLabel } from "@/lib/utils";

const SEVERITY_VARIANT: Record<string, "danger" | "warning" | "neutral"> = {
  high: "danger",
  medium: "warning",
  low: "neutral",
};

export function PhraseAnalysis({
  signals,
  patterns,
}: {
  signals: CriticalPhraseSignal[];
  patterns: BehaviouralPattern[];
}) {
  const { t } = useI18n();

  return (
    <Card>
      <CardHeader className="pb-4">
        <CardTitle className="flex items-center gap-2 text-base">
          <ShieldAlert className="h-4 w-4 text-primary shrink-0" />
          {t.phrases.title}
        </CardTitle>
        <CardDescription className="text-xs">
          {t.phrases.description}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {signals.length === 0 && patterns.length === 0 ? (
          <p className="text-xs text-muted-foreground">{t.phrases.empty}</p>
        ) : (
          <>
            {signals.length > 0 && (
              <div className="space-y-2">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                  {t.phrases.flaggedHeading}
                </h4>
                {signals.map((sig, i) => (
                  <div
                    key={`${sig.phrase}-${i}`}
                    className="rounded-lg border border-border bg-slate-50/70 p-3 space-y-1.5"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span
                        dir="auto"
                        className="text-sm font-medium text-foreground"
                      >
                        “{sig.phrase}”
                      </span>
                      <div className="flex items-center gap-1.5">
                        <Badge variant="outline" className="text-[11px]">
                          {formatLabel(sig.category)}
                        </Badge>
                        <Badge
                          variant={SEVERITY_VARIANT[sig.severity] || "neutral"}
                        >
                          {formatLabel(sig.severity)}
                        </Badge>
                      </div>
                    </div>
                    <p dir="auto" className="text-xs text-slate-600">
                      {sig.explanation}
                    </p>
                  </div>
                ))}
              </div>
            )}

            {patterns.length > 0 && (
              <div className="space-y-2">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                  {t.phrases.patternsHeading}
                </h4>
                {patterns.map((pat, i) => (
                  <div
                    key={`${pat.type}-${i}`}
                    className="rounded-lg border border-border bg-white p-3 space-y-1"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-semibold text-foreground">
                        {formatLabel(pat.type)}
                      </span>
                    </div>
                    {pat.evidence && (
                      <p dir="auto" className="text-xs italic text-slate-500">
                        “{pat.evidence}”
                      </p>
                    )}
                    <p dir="auto" className="text-xs text-slate-600">
                      {pat.explanation}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </>
        )}
      </CardContent>
    </Card>
  );
}
