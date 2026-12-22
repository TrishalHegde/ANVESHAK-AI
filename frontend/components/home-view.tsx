"use client";

import React from "react";
import { FileSearch, Languages, Scale, ShieldAlert } from "lucide-react";
import { useI18n } from "@/components/i18n-provider";
import { MessageInput } from "@/components/message-input";

export function HomeView() {
  const { t } = useI18n();

  const pillars = [
    {
      icon: Languages,
      title: t.home.pillars.multilingual.title,
      description: t.home.pillars.multilingual.description,
    },
    {
      icon: Scale,
      title: t.home.pillars.separation.title,
      description: t.home.pillars.separation.description,
    },
    {
      icon: FileSearch,
      title: t.home.pillars.evidence.title,
      description: t.home.pillars.evidence.description,
    },
    {
      icon: ShieldAlert,
      title: t.home.pillars.tone.title,
      description: t.home.pillars.tone.description,
    },
  ];

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 sm:py-16">
      <div className="mx-auto max-w-3xl text-center space-y-4 mb-10">
        <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 sm:text-5xl">
          {t.home.heroLine1}
          <br />
          <span className="text-primary">{t.home.heroLine2}</span>
        </h1>
        <p className="text-base sm:text-lg text-slate-600 leading-relaxed">
          {t.home.heroDescription}
        </p>
      </div>

      <div className="mx-auto max-w-3xl">
        <MessageInput />
      </div>

      <div className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {pillars.map((pillar) => {
          const Icon = pillar.icon;
          return (
            <div
              key={pillar.title}
              className="rounded-xl border border-border bg-white p-5 shadow-sm"
            >
              <div className="mb-3 inline-flex h-9 w-9 items-center justify-center rounded-lg bg-primary/10 text-primary">
                <Icon className="h-5 w-5" />
              </div>
              <h2 className="text-sm font-semibold text-slate-900">
                {pillar.title}
              </h2>
              <p className="mt-1.5 text-xs leading-relaxed text-slate-600">
                {pillar.description}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
