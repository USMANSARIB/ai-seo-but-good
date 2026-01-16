"use client";

import React from 'react';
import {
    Radar,
    RadarChart,
    PolarGrid,
    PolarAngleAxis,
    PolarRadiusAxis,
    ResponsiveContainer,
    Legend,
    Tooltip
} from 'recharts';

interface PersonaData {
    category: string; // The Axis (e.g., Security, Price)
    skepticScore: number;
    powerUserScore: number;
    budgetScore: number;
}

interface Props {
    data: PersonaData[];
}

// Sample Data for Skeleton/Empty State
const MOCK_DATA: PersonaData[] = [
    { category: 'Security', skepticScore: 20, powerUserScore: 90, budgetScore: 40 },
    { category: 'Price', skepticScore: 40, powerUserScore: 30, budgetScore: 95 },
    { category: 'Ease of Use', skepticScore: 60, powerUserScore: 40, budgetScore: 80 },
    { category: 'Reliability', skepticScore: 30, powerUserScore: 85, budgetScore: 50 },
    { category: 'Performance', skepticScore: 50, powerUserScore: 95, budgetScore: 45 },
];

export default function PersonaRadar({ data }: Props) {
    const chartData = data && data.length > 0 ? data : MOCK_DATA;

    return (
        <div className="w-full h-[400px] border border-border bg-surface p-4">
            <div className="mb-4">
                <h3 className="text-lg font-bold text-text-primary">Persona Stress-Test</h3>
                <p className="text-sm text-text-secondary">Visibility across specialized buyer "Brain Regions"</p>
            </div>

            <ResponsiveContainer width="100%" height="90%">
                <RadarChart cx="50%" cy="50%" outerRadius="80%" data={chartData}>
                    <PolarGrid stroke="#333" />
                    <PolarAngleAxis dataKey="category" tick={{ fill: '#9ca3af', fontSize: 12 }} />
                    <PolarRadiusAxis angle={30} domain={[0, 100]} tick={false} axisLine={false} />

                    <Radar
                        name="The Skeptic"
                        dataKey="skepticScore"
                        stroke="#ef4444" // Red for Skeptic
                        strokeWidth={2}
                        fill="#ef4444"
                        fillOpacity={0.1}
                    />
                    <Radar
                        name="Power User"
                        dataKey="powerUserScore"
                        stroke="#3b82f6" // Blue for Power User
                        strokeWidth={2}
                        fill="#3b82f6"
                        fillOpacity={0.1}
                    />
                    <Radar
                        name="Budget Optimizer"
                        dataKey="budgetScore"
                        stroke="#10b981" // Green for Budget
                        strokeWidth={2}
                        fill="#10b981"
                        fillOpacity={0.1}
                    />

                    <Legend wrapperStyle={{ color: '#fff' }} />
                    <Tooltip
                        contentStyle={{ backgroundColor: '#111', borderColor: '#333' }}
                        itemStyle={{ color: '#fff' }}
                    />
                </RadarChart>
            </ResponsiveContainer>
        </div>
    );
}
