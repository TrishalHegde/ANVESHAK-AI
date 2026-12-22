"use client";

import React from "react";
import { FileCheck2 } from "lucide-react";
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

const VERDICT_VARIANT: Record<
  string,
  "success" | "danger" | "warning" | "info" | "neutral"
> = {
  TRUE: "success",
  FALSE: "danger",
  PARTIALLY_TRUE: "warning",
  MISLEADING: "warning",
  MIXED: "info",
  OPINION: "neutral",
  UNVERIFIED: "neutral",
};

export function ClaimAnalysis({
  statements,
}: {
  statements: StatementReportItem[];
}) {
  const { t } = useI18n();

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <FileCheck2 className="h-5 w-5 text-primary shrink-0" />
          {t.claims.title} ({statements.length})
        </CardTitle>
        <CardDescription>{t.claims.description}</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {statements.length === 0 ? (
          <p className="text-sm text-muted-foreground">{t.claims.empty}</p>
        ) : (
          statements.map((stmt, idx) => {
            const vKey = (stmt.verdict || "").toUpperCase();
            return (
              <div
                key={stmt.id}
                className="rounded-lg border border-border bg-white p-4 space-y-3"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div className="flex items-start gap-2.5">
                    <span
                      dir="ltr"
                      className="mt-0.5 inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-slate-100 text-xs font-bold text-slate-700"
                    >
                      {stmt.statement_code || `S${idx + 1}`}
                    </span>
                    <div className="space-y-1">
                      <p
                        dir="auto"
                        className="text-sm font-semibold leading-snug text-slate-900"
                      >
                        {stmt.statement_text}
                      </p>
                      <div className="flex flex-wrap items-center gap-1.5">
                        <Badge variant="outline" className="text-[11px]">
                          {formatLabel(stmt.statement_type)}
                        </Badge>
                        {stmt.evidence_status && (
                          <Badge variant="secondary" className="text-[11px]">
                            {t.claims.evidencePrefix}:{" "}
                            {formatLabel(stmt.evidence_status)}
                          </Badge>
                        )}
                      </div>
                    </div>
                  </div>
                  {stmt.verdict && (
                    <Badge variant={VERDICT_VARIANT[vKey] || "neutral"}>
                      {formatLabel(vKey)}
                    </Badge>
                  )}
                </div>

                {stmt.explanation && (
                  <p
                    dir="auto"
                    className="text-sm leading-relaxed text-slate-700 ps-8"
                  >
                    {stmt.explanation}
                  </p>
                )}

                {stmt.evidence.length > 0 && (
                  <div className="space-y-2 ps-8 pt-1">
                    {stmt.evidence.map((ev) => (
                      <EvidenceCard key={ev.source_url} item={ev} />
                    ))}
                  </div>
                )}
              </div>
            );
          })
        )}
      </CardContent>
    </Card>
  );
}
