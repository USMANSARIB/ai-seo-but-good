"use client";

import React from 'react';

interface DiscoveryEntity {
    name: string;
    type: 'brand' | 'blog' | 'community' | 'doc';
    citationCount: number;
    trend: 'up' | 'down' | 'stable';
    isReference: boolean; // "Is a Verified Reference"
}

interface Props {
    data: DiscoveryEntity[];
}

// Mock Data
const MOCK_OPPONENTS: DiscoveryEntity[] = [
    { name: 'Reddit (r/SaaS)', type: 'community', citationCount: 42, trend: 'up', isReference: true },
    { name: 'Pinecone Docs', type: 'doc', citationCount: 38, trend: 'stable', isReference: true },
    { name: 'HubSpot', type: 'brand', citationCount: 35, trend: 'down', isReference: false },
    { name: 'Latent Space (Substack)', type: 'blog', citationCount: 18, trend: 'up', isReference: true },
    { name: 'Salesforce', type: 'brand', citationCount: 15, trend: 'down', isReference: false },
];

export default function InvisibleOpponents({ data }: Props) {
    const chartData = data && data.length > 0 ? data : MOCK_OPPONENTS;

    return (
        <div className="w-full border border-border bg-surface p-6">
            <div className="mb-4">
                <h3 className="text-lg font-bold text-text-primary">Invisible Competitors</h3>
                <p className="text-sm text-text-secondary">
                    Top sources AI cites instead of you (including non-brands).
                </p>
            </div>

            <div className="space-y-1">
                {chartData.map((item, idx) => (
                    <div
                        key={idx}
                        className="flex items-center justify-between p-3 border-b border-border hover:bg-white/5 transition-colors"
                    >
                        <div className="flex items-center gap-3">
                            <span className="text-sm font-mono text-text-secondary w-6">#{idx + 1}</span>

                            {/* Type Icon */}
                            <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs border ${item.type === 'community' ? 'bg-orange-500/10 border-orange-500/20 text-orange-500' :
                                    item.type === 'doc' ? 'bg-blue-500/10 border-blue-500/20 text-blue-500' :
                                        item.type === 'blog' ? 'bg-purple-500/10 border-purple-500/20 text-purple-500' :
                                            'bg-gray-500/10 border-gray-500/20 text-gray-400'
                                }`}>
                                {item.type === 'community' ? '📢' :
                                    item.type === 'doc' ? '📄' :
                                        item.type === 'blog' ? '✍️' : '🏢'}
                            </div>

                            <div>
                                <p className="text-sm font-bold text-text-primary">{item.name}</p>
                                <p className="text-xs text-text-secondary capitalize">{item.type}</p>
                            </div>
                        </div>

                        <div className="flex items-center gap-4">
                            {item.isReference && (
                                <span className="px-2 py-0.5 bg-green-500/10 text-green-500 text-[10px] border border-green-500/20 uppercase tracking-wide">
                                    AI Authority
                                </span>
                            )}
                            <div className="text-right">
                                <p className="text-sm font-bold text-text-primary">{item.citationCount}</p>
                                <p className={`text-xs ${item.trend === 'up' ? 'text-green-500' :
                                        item.trend === 'down' ? 'text-red-500' : 'text-gray-500'
                                    }`}>
                                    {item.trend === 'up' ? '↑ Rising' : item.trend === 'down' ? '↓ Falling' : 'Stable'}
                                </p>
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            <div className="mt-4 p-3 bg-blue-500/10 border border-blue-500/20 text-xs text-blue-400">
                💡 <strong>Insight:</strong> Reddit threads are currently outranking verified vendor documentation for "Pricing" queries. Consider a community engagement strategy.
            </div>
        </div>
    );
}
