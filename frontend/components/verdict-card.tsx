"use client";

import React from "react";
import {
  AlertTriangle,
  CheckCircle2,
  HelpCircle,
  Layers,
  MessageSquareQuote,
  Scale,
  XCircle,
} from "lucide-react";
import { useI18n } from "@/components/i18n-provider";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { cn, formatLabel, languageDisplayName } from "@/lib/utils";

const VERDICT_STYLE: Record<
  string,
  {
    icon: React.ComponentType<{ className?: string }>;
    ring: string;
    bg: string;
    badge: "success" | "danger" | "warning" | "info" | "neutral";
  }
> = {
  TRUE: {
    icon: CheckCircle2,
    ring: "border-emerald-200",
    bg: "bg-emerald-50/70",
    badge: "success",
  },
  FALSE: {
    icon: XCircle,
    ring: "border-rose-200",
    bg: "bg-rose-50/70",
    badge: "danger",
  },
  PARTIALLY_TRUE: {
    icon: Scale,
    ring: "border-amber-200",
    bg: "bg-amber-50/70",
    badge: "warning",
  },
  MISLEADING: {
    icon: AlertTriangle,
    ring: "border-amber-200",
    bg: "bg-amber-50/70",
    badge: "warning",
  },
  MIXED: {
    icon: Layers,
    ring: "border-sky-200",
    bg: "bg-sky-50/70",
    badge: "info",
  },
  OPINION: {
    icon: MessageSquareQuote,
    ring: "border-slate-200",
    bg: "bg-slate-50",
    badge: "neutral",
  },
  UNVERIFIED: {
    icon: HelpCircle,
    ring: "border-slate-300",
    bg: "bg-slate-50",
    badge: "neutral",
  },
};

type VerdictStatusKey =
  | "TRUE"
  | "FALSE"
  | "PARTIALLY_TRUE"
  | "MISLEADING"
  | "MIXED"
  | "OPINION"
  | "UNVERIFIED";

interface VerdictCardProps {
  verdict?: string | null;
  summary?: string | null;
  recommendation?: string | null;
  detectedLanguage?: string | null;
  reportLanguage?: string | null;
  subject?: string | null;
  messageType?: string | null;
}

export function VerdictCard({
  verdict,
  summary,
  recommendation,
  detectedLanguage,
  reportLanguage,
  subject,
  messageType,
}: VerdictCardProps) {
  const { t } = useI18n();
  const rawKey = (verdict || "UNVERIFIED").toUpperCase();
  const key = (rawKey in VERDICT_STYLE ? rawKey : "UNVERIFIED") as VerdictStatusKey;
  const style = VERDICT_STYLE[key];
  const copy = t.verdict.statuses[key];
  const Icon = style.icon;

  return (
    <Card className={cn("border-2 overflow-hidden", style.ring)}>
      <div className={cn("p-6", style.bg)}>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div className="flex items-start gap-3.5">
            <div className="rounded-xl bg-white p-2.5 shadow-sm border border-white/80 shrink-0">
              <Icon className="h-7 w-7 text-slate-800" />
            </div>
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  {t.verdict.overallAssessment}
                </span>
                <Badge variant={style.badge} className="text-xs px-2.5 py-0.5">
                  {copy.label}
                </Badge>
              </div>
              <h2 className="mt-1 text-xl font-bold text-slate-900">
                {copy.subtitle}
              </h2>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <Badge variant="outline" className="bg-white/90">
              {t.verdict.detectedLabel}: {languageDisplayName(detectedLanguage)}
            </Badge>
            <Badge variant="outline" className="bg-white/90">
              {t.verdict.reportLabel}: {languageDisplayName(reportLanguage)}
            </Badge>
            {messageType && (
              <Badge variant="secondary" className="bg-white/90">
                {formatLabel(messageType)}
              </Badge>
            )}
          </div>
        </div>
      </div>

      <CardContent className="p-6 space-y-4">
        {subject && (
          <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
            {t.verdict.subjectLabel}:{" "}
            <span dir="auto" className="text-foreground normal-case font-semibold">
              {subject}
            </span>
          </p>
        )}

        {summary && (
          <p dir="auto" className="text-base leading-relaxed text-slate-800">
            {summary}
          </p>
        )}

        {recommendation && (
          <div className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-1">
              {t.verdict.recommendationLabel}
            </p>
            <p dir="auto" className="text-sm leading-relaxed text-slate-800">
              {recommendation}
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
