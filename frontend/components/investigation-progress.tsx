"use client";

import React from "react";
import { CheckCircle2, Circle, Loader2 } from "lucide-react";
import { useI18n } from "@/components/i18n-provider";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";

const STAGE_KEYS = [
  "queued",
  "interpreting_message",
  "analyzing_language_and_tone",
  "extracting_statements",
  "classifying_statements",
  "verifying_attributions",
  "researching_claims",
  "extracting_articles",
  "evaluating_evidence",
  "generating_verdict",
  "generating_report",
] as const;

export function InvestigationProgress({
  currentStage,
}: {
  currentStage?: string | null;
}) {
  const { t } = useI18n();
  const activeIdx = Math.max(
    0,
    STAGE_KEYS.findIndex((k) => k === currentStage)
  );
  const progressPct = Math.round(((activeIdx + 1) / STAGE_KEYS.length) * 100);

  return (
    <Card className="mx-auto max-w-2xl">
      <CardHeader>
        <div className="flex items-center justify-between gap-3">
          <div>
            <CardTitle className="flex items-center gap-2 text-xl">
              <Loader2 className="h-5 w-5 animate-spin text-primary shrink-0" />
              {t.progress.title}
            </CardTitle>
            <CardDescription className="mt-1">
              {t.progress.description}
            </CardDescription>
          </div>
          <span
            className="text-sm font-semibold text-primary tabular-nums"
            dir="ltr"
          >
            {progressPct}%
          </span>
        </div>
        <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            className="h-full rounded-full bg-primary transition-all duration-500"
            style={{ width: `${progressPct}%` }}
          />
        </div>
      </CardHeader>
      <CardContent>
        <ul className="space-y-2.5">
          {STAGE_KEYS.map((key, idx) => {
            const done = idx < activeIdx;
            const active = idx === activeIdx;
            return (
              <li key={key} className="flex items-center gap-3 text-sm">
                {done ? (
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" />
                ) : active ? (
                  <Loader2 className="h-4 w-4 shrink-0 animate-spin text-primary" />
                ) : (
                  <Circle className="h-4 w-4 shrink-0 text-slate-300" />
                )}
                <span
                  className={
                    active
                      ? "font-semibold text-foreground"
                      : done
                      ? "text-slate-600"
                      : "text-slate-400"
                  }
                >
                  {t.progress.stages[key]}
                </span>
              </li>
            );
          })}
        </ul>
      </CardContent>
    </Card>
  );
}
