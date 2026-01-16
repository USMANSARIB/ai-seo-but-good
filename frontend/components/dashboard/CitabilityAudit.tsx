"use client";

import React from 'react';

interface ContentAsset {
    id: string;
    title: string;
    type: 'text' | 'video' | 'image';
    url: string;
    citabilityScore: number;
    infoGain: 'high' | 'medium' | 'low';
    readiness: {
        structure: boolean;
        facts: boolean;
        multimodal: boolean;
    };
    keySnippet?: string;
}

interface Props {
    assets: ContentAsset[];
}

// Mock Data
const MOCK_ASSETS: ContentAsset[] = [
    {
        id: 'as_1',
        title: 'Enterprise Pricing Guide',
        type: 'text',
        url: '/pricing/enterprise',
        citabilityScore: 92,
        infoGain: 'high',
        readiness: { structure: true, facts: true, multimodal: true },
        keySnippet: "Enterprise starts at $5k/mo with unlimited seats."
    },
    {
        id: 'as_2',
        title: 'How to Integrate (Video)',
        type: 'video',
        url: 'youtube.com/watch?v=xyz',
        citabilityScore: 45,
        infoGain: 'low',
        readiness: { structure: false, facts: true, multimodal: false },
        keySnippet: "Transcript missing keyword 'API Rate Limits' found in docs."
    },
    {
        id: 'as_3',
        title: 'Security Architecture Diagram',
        type: 'image',
        url: '/assets/security-arch.png',
        citabilityScore: 20,
        infoGain: 'medium',
        readiness: { structure: false, facts: true, multimodal: false },
        keySnippet: "Data trapped in PNG. Missing HTML Table or Alt-Text."
    }
];

export default function CitabilityAudit({ assets }: Props) {
    const data = assets && assets.length > 0 ? assets : MOCK_ASSETS;

    return (
        <div className="w-full border border-border bg-surface p-6">
            <div className="mb-6 flex justify-between items-end">
                <div>
                    <h3 className="text-lg font-bold text-text-primary">Content Authority Audit</h3>
                    <p className="text-sm text-text-secondary">
                        Multimodal "Information Gain" Check (Google Patent Logic)
                    </p>
                </div>
                <div className="text-right">
                    <span className="text-xs text-text-secondary uppercase">Avg Citability</span>
                    <p className="text-xl font-bold text-yellow-500">52/100</p>
                </div>
            </div>

            <div className="space-y-3">
                {data.map((asset) => (
                    <div key={asset.id} className="p-4 bg-background border border-border hover:border-text-secondary transition-colors cursor-pointer group">
                        <div className="flex justify-between items-start mb-2">
                            <div className="flex items-center gap-3">
                                <span className={`px-2 py-0.5 text-[10px] font-bold uppercase rounded ${asset.type === 'video' ? 'bg-red-500/10 text-red-500' :
                                        asset.type === 'image' ? 'bg-purple-500/10 text-purple-500' :
                                            'bg-blue-500/10 text-blue-500'
                                    }`}>
                                    {asset.type}
                                </span>
                                <span className={`px-2 py-0.5 text-[10px] font-bold uppercase rounded ${asset.infoGain === 'high' ? 'bg-green-500/10 text-green-500' :
                                        asset.infoGain === 'medium' ? 'bg-yellow-500/10 text-yellow-500' :
                                            'bg-gray-500/10 text-gray-500'
                                    }`}>
                                    Info Gain: {asset.infoGain}
                                </span>
                                <h4 className="font-bold text-text-primary text-sm group-hover:underline">{asset.title}</h4>
                            </div>
                            <div className="flex items-center gap-2">
                                <div className="text-right">
                                    <p className={`text-lg font-bold ${asset.citabilityScore >= 80 ? 'text-green-500' :
                                            asset.citabilityScore >= 50 ? 'text-yellow-500' : 'text-red-500'
                                        }`}>
                                        {asset.citabilityScore}
                                    </p>
                                </div>
                            </div>
                        </div>

                        <p className="text-xs text-text-secondary mb-3 font-mono bg-surface p-2 border border-border/50">
                            "{asset.keySnippet}"
                        </p>

                        {/* Checklist */}
                        <div className="flex gap-4 text-xs">
                            <span className={asset.readiness.structure ? "text-green-500" : "text-red-500"}>
                                {asset.readiness.structure ? "✓" : "✗"} LLM Structure
                            </span>
                            <span className={asset.readiness.facts ? "text-green-500" : "text-red-500"}>
                                {asset.readiness.facts ? "✓" : "✗"} Unique Facts
                            </span>
                            <span className={asset.readiness.multimodal ? "text-green-500" : "text-red-500"}>
                                {asset.readiness.multimodal ? "✓" : "✗"} Video/Text Match
                            </span>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
