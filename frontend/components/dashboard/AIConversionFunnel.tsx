"use client";

import React from 'react';
import { Sankey, Tooltip, ResponsiveContainer, Layer, Rectangle } from 'recharts';

interface FunnelData {
    nodes: { name: string }[];
    links: { source: number; target: number; value: number }[];
}

// Mock Data representing: AI Model -> Intermediate Action -> Conversion
const MOCK_FUNNEL: FunnelData = {
    nodes: [
        // Level 0: AI Sources
        { name: 'ChatGPT' },      // 0
        { name: 'Perplexity' },   // 1
        { name: 'Gemini' },       // 2

        // Level 1: Intermediate Actions
        { name: 'Direct Visit' }, // 3
        { name: 'Branded Search' }, // 4

        // Level 2: Outcomes
        { name: 'Demo Request' }, // 5
        { name: 'Pricing Page' }  // 6
    ],
    links: [
        // ChatGPT Flows
        { source: 0, target: 3, value: 450 }, // ChatGPT -> Direct
        { source: 0, target: 4, value: 150 }, // ChatGPT -> Brand Search

        // Perplexity Flows
        { source: 1, target: 3, value: 300 }, // Perplexity -> Direct
        { source: 1, target: 4, value: 200 }, // Perplexity -> Brand Search (Higher citation = search)

        // Gemini Flows
        { source: 2, target: 3, value: 100 }, // Gemini -> Direct

        // Direct Visits converting
        { source: 3, target: 5, value: 200 }, // Direct -> Demo
        { source: 3, target: 6, value: 650 }, // Direct -> Pricing

        // Brand Search converting
        { source: 4, target: 5, value: 100 }, // Search -> Demo
        { source: 4, target: 6, value: 250 }, // Search -> Pricing
    ]
};

// Custom Node rendering
const DemoSankeyNode = ({ x, y, width, height, index, payload, containerWidth }: any) => {
    const isOut = x + width + 6 > containerWidth;
    return (
        <Layer key={`CustomNode${index}`}>
            <Rectangle x={x} y={y} width={width} height={height} fill={
                index < 3 ? '#8884d8' : index < 5 ? '#82ca9d' : '#ffc658'
            } fillOpacity="1" />
            <text
                textAnchor={isOut ? 'end' : 'start'}
                x={isOut ? x - 6 : x + width + 6}
                y={y + height / 2}
                fontSize="12"
                fill="#fff" // Dashboard is dark
                dominantBaseline="middle"
            >
                {payload.name}
            </text>
            <text
                textAnchor={isOut ? 'end' : 'start'}
                x={isOut ? x - 6 : x + width + 6}
                y={y + height / 2 + 13}
                fontSize="10"
                fill="#666"
                dominantBaseline="middle"
            >
                {payload.value} visits
            </text>
        </Layer>
    );
};

export default function AIConversionFunnel() {
    return (
        <div className="w-full h-[400px] border border-border bg-surface p-6">
            <div className="flex justify-between items-start mb-2">
                <div>
                    <h3 className="text-lg font-bold text-text-primary">AI Attribution Bridge</h3>
                    <p className="text-sm text-text-secondary">Tracking the "Dark Funnel": AI Discovery → Direct Traffic → Revenue</p>
                </div>
                <div className="text-right">
                    <p className="text-xs text-text-secondary uppercase">AI-Influenced Pipeline</p>
                    <p className="text-xl font-bold text-green-500">$42,500</p>
                </div>
            </div>

            <ResponsiveContainer width="100%" height="85%">
                <Sankey
                    data={MOCK_FUNNEL}
                    node={<DemoSankeyNode />}
                    link={{ stroke: '#333' }}
                    margin={{ top: 20, right: 100, bottom: 20, left: 20 }}
                >
                    <Tooltip
                        contentStyle={{ backgroundColor: '#111', borderColor: '#333', color: '#fff' }}
                        itemStyle={{ color: '#8884d8' }}
                    />
                </Sankey>
            </ResponsiveContainer>
        </div>
    );
}
