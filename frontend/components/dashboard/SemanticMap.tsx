"use client";

import React from 'react';
import {
    ScatterChart,
    Scatter,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    ZAxis,
    Cell
} from 'recharts';

interface PerceptualData {
    brand: string;
    x: number; // e.g., Ease of Use score (-10 to 10)
    y: number; // e.g., Value score (-10 to 10)
    z: number; // Bubble size (Mentions)
    color: string;
}

interface Props {
    data: PerceptualData[];
}

// Mock Data
const MOCK_MAP: PerceptualData[] = [
    { brand: 'Your Brand', x: 5, y: -2, z: 200, color: '#3b82f6' }, // Blue
    { brand: 'HubSpot', x: 8, y: 7, z: 500, color: '#f97316' }, // Orange
    { brand: 'Salesforce', x: -5, y: 4, z: 800, color: '#0ea5e9' }, // Sky
    { brand: 'Zoho', x: 2, y: 8, z: 150, color: '#ef4444' }, // Red
    { brand: 'Pipedrive', x: 4, y: 3, z: 300, color: '#22c55e' }, // Green
];

// Custom Tooltip
const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
        const data = payload[0].payload;
        return (
            <div className="bg-surface border border-border p-3 text-xs">
                <p className="font-bold text-text-primary mb-1">{data.brand}</p>
                <p className="text-text-secondary">Ease Score: {data.x}</p>
                <p className="text-text-secondary">Value Score: {data.y}</p>
                <p className="text-text-secondary">Mentions: {data.z}</p>
            </div>
        );
    }
    return null;
};

export default function SemanticPerceptualMap({ data }: Props) {
    const chartData = data && data.length > 0 ? data : MOCK_MAP;

    return (
        <div className="w-full h-[400px] border border-border bg-surface p-4">
            <div className="mb-4">
                <h3 className="text-lg font-bold text-text-primary">Semantic Market Map</h3>
                <p className="text-sm text-text-secondary">
                    AI Perception: Ease of Use (X) vs. Business Value (Y)
                </p>
            </div>

            <ResponsiveContainer width="100%" height="85%">
                <ScatterChart
                    margin={{ top: 20, right: 20, bottom: 20, left: 20 }}
                >
                    <CartesianGrid strokeDasharray="3 3" stroke="#333" />

                    {/* X Axis: Ease of Use (Left=Complex, Right=Easy) */}
                    <XAxis
                        type="number"
                        dataKey="x"
                        name="Ease of Use"
                        label={{ value: 'Complexity <---> Ease', position: 'bottom', fill: '#666', fontSize: 12 }}
                        domain={[-10, 10]}
                        tick={{ fill: '#666' }}
                        stroke="#444"
                    />

                    {/* Y Axis: Value (Bottom=Costly, Top=High Value) */}
                    <YAxis
                        type="number"
                        dataKey="y"
                        name="Value"
                        label={{ value: 'Low Value <---> High Value', angle: -90, position: 'left', fill: '#666', fontSize: 12 }}
                        domain={[-10, 10]}
                        tick={{ fill: '#666' }}
                        stroke="#444"
                    />

                    <ZAxis type="number" dataKey="z" range={[60, 400]} name="Mentions" />

                    <Tooltip content={<CustomTooltip />} cursor={{ strokeDasharray: '3 3' }} />

                    <Scatter name="Brands" data={chartData} fill="#8884d8">
                        {chartData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                    </Scatter>
                </ScatterChart>
            </ResponsiveContainer>
        </div>
    );
}
