"use client";

import React from "react";
import { UserCheck } from "lucide-react";
import type { StatementReportItem } from "@/lib/types";
import { useI18n } from "@/components/i18n-provider";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { EvidenceCard } from "@/components/evidence-card";
import { formatLabel } from "@/lib/utils";

const ATTR_BADGE: Record<
  string,
  "success" | "warning" | "danger" | "neutral"
> = {
  VERIFIED: "success",
  PARTIALLY_VERIFIED: "warning",
  MISATTRIBUTED: "danger",
  NOT_VERIFIED: "neutral",
  UNVERIFIED: "neutral",
};

export function StatementVerification({
  statements,
}: {
  statements: StatementReportItem[];
}) {
  const { t } = useI18n();
  const attributions = statements.filter(
    (s) => s.statement_type === "ATTRIBUTION_CLAIM"
  );

  if (attributions.length === 0) return null;

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <UserCheck className="h-5 w-5 text-primary shrink-0" />
          {t.attribution.title}
        </CardTitle>
        <CardDescription>{t.attribution.description}</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {attributions.map((stmt) => {
          const statusKey = (stmt.attribution_status || "UNVERIFIED").toUpperCase();
          return (
            <div
              key={stmt.id}
              className="rounded-lg border border-border bg-slate-50/70 p-4 space-y-3"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div className="space-y-1">
                  {stmt.attributed_entity && (
                    <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                      {t.attribution.attributedTo}:{" "}
                      <span dir="auto">{stmt.attributed_entity}</span>
                    </p>
                  )}
                  <p dir="auto" className="text-sm font-medium text-foreground">
                    {stmt.statement_text}
                  </p>
                </div>
                <Badge variant={ATTR_BADGE[statusKey] || "neutral"}>
                  {formatLabel(statusKey)}
                </Badge>
              </div>
              {stmt.explanation && (
                <p dir="auto" className="text-sm leading-relaxed text-slate-700">
                  {stmt.explanation}
                </p>
              )}
              {stmt.evidence.length > 0 && (
                <div className="space-y-2 pt-1">
                  {stmt.evidence.map((ev) => (
                    <EvidenceCard key={ev.source_url} item={ev} />
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </CardContent>
    </Card>
  );
}
