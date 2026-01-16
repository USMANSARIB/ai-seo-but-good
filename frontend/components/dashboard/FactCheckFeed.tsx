"use client";

import React from 'react';

interface FactCheckItem {
    id: string;
    claim: string;
    groundTruth: string;
    source: string;
    confidence: number;
    status: 'pending' | 'patched';
}

interface Props {
    items: FactCheckItem[];
    onPatch: (id: string) => void;
}

// Mock Data for Skeleton
const MOCK_FACTS: FactCheckItem[] = [
    {
        id: 'fc_1',
        claim: "HubSpot's Starter Plan allows for 50,000 marketing contacts for free.",
        groundTruth: "Marketing Hub Starter includes 1,000 marketing contacts. Additional contacts are sold in bundles of 1,000 starting at $45/mo.",
        source: "https://hubspot.com/pricing",
        confidence: 0.92,
        status: 'pending'
    },
    {
        id: 'fc_2',
        claim: "Salesforce Essentials does not support API access.",
        groundTruth: "API access is available in Salesforce Essentials but is limited to 1,000 calls per 24-hour period.",
        source: "https://help.salesforce.com/docs",
        confidence: 0.88,
        status: 'pending'
    }
];

export default function FactCheckFeed({ items, onPatch }: Props) {
    const data = items && items.length > 0 ? items : MOCK_FACTS;

    return (
        <div className="w-full border border-border bg-surface p-6">
            <div className="flex justify-between items-center mb-6">
                <div>
                    <h3 className="text-lg font-bold text-text-primary">Hallucination Audit</h3>
                    <p className="text-sm text-text-secondary">AI Claims vs. Ground Truth Vault</p>
                </div>
                <div className="text-xs bg-red-500/10 text-red-500 px-2 py-1 border border-red-500/20">
                    Detected Rate: {data.length > 0 ? "12%" : "0%"}
                </div>
            </div>

            <div className="space-y-4">
                {data.map((item) => (
                    <div key={item.id} className="border border-border bg-background p-4 flex flex-col gap-4">

                        {/* The Diff View */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

                            {/* Left: AI Claim (False) */}
                            <div className="bg-red-500/5 border-l-2 border-red-500 p-3">
                                <p className="text-xs font-mono text-red-400 mb-1">AI CLAIM (FALSE)</p>
                                <p className="text-sm text-text-primary">"{item.claim}"</p>
                            </div>

                            {/* Right: Ground Truth (True) */}
                            <div className="bg-green-500/5 border-l-2 border-green-500 p-3">
                                <p className="text-xs font-mono text-green-400 mb-1">GROUND TRUTH (VERIFIED)</p>
                                <p className="text-sm text-text-primary">{item.groundTruth}</p>
                                <a
                                    href={item.source}
                                    target="_blank"
                                    className="text-xs text-text-secondary underline mt-2 block hover:text-green-400"
                                >
                                    Source: {new URL(item.source).hostname}
                                </a>
                            </div>
                        </div>

                        {/* Action Footer */}
                        <div className="flex justify-between items-center border-t border-border pt-3">
                            <div className="flex items-center gap-2">
                                <span className="text-xs text-text-secondary">Confidence: {Math.round(item.confidence * 100)}%</span>
                            </div>

                            {item.status === 'patched' ? (
                                <button disabled className="px-4 py-1 text-xs bg-green-500/20 text-green-500 cursor-not-allowed">
                                    ✓ Patched to llms.txt
                                </button>
                            ) : (
                                <button
                                    onClick={() => onPatch(item.id)}
                                    className="px-4 py-1 text-xs bg-text-primary text-background hover:bg-white transition-colors"
                                >
                                    Patch Knowledge Gap
                                </button>
                            )}
                        </div>

                    </div>
                ))}
            </div>
        </div>
    );
}
