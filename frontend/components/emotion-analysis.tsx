"use client";

import React from "react";
import { Activity } from "lucide-react";
import type { EmotionSignal } from "@/lib/types";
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

const INTENSITY_VARIANT: Record<string, "danger" | "warning" | "neutral"> = {
  high: "danger",
  medium: "warning",
  low: "neutral",
};

export function EmotionAnalysis({ emotions }: { emotions: EmotionSignal[] }) {
  const { t } = useI18n();

  return (
    <Card>
      <CardHeader className="pb-4">
        <CardTitle className="flex items-center gap-2 text-base">
          <Activity className="h-4 w-4 text-primary shrink-0" />
          {t.emotion.title}
        </CardTitle>
        <CardDescription className="text-xs">
          {t.emotion.description}
        </CardDescription>
      </CardHeader>
      <CardContent>
        {emotions.length === 0 ? (
          <p className="text-xs text-muted-foreground">{t.emotion.empty}</p>
        ) : (
          <ul className="space-y-2.5">
            {emotions.map((em, i) => (
              <li
                key={`${em.category}-${i}`}
                className="rounded-lg border border-border bg-slate-50/70 p-3 space-y-1"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-semibold text-foreground">
                    {formatLabel(em.category)}
                  </span>
                  <Badge variant={INTENSITY_VARIANT[em.intensity] || "neutral"}>
                    {formatLabel(em.intensity)} {t.emotion.intensitySuffix}
                  </Badge>
                </div>
                {em.evidence && (
                  <p dir="auto" className="text-xs italic text-slate-600">
                    “{em.evidence}”
                  </p>
                )}
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
