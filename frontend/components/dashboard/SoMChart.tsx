"use client";

import { Bar, BarChart, ResponsiveContainer, XAxis, YAxis, Tooltip } from "recharts";

interface DataPoint {
    model: string;
    value: number;
}

export default function SoMChart({ data }: { data: DataPoint[] }) {
    return (
        <ResponsiveContainer width="100%" height={350}>
            <BarChart data={data}>
                <XAxis
                    dataKey="model"
                    stroke="#888888"
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                />
                <YAxis
                    stroke="#888888"
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                    tickFormatter={(value) => `${value}%`}
                />
                <Tooltip
                    cursor={{ fill: '#333333', opacity: 0.2 }}
                    contentStyle={{ backgroundColor: '#121212', borderColor: '#333333', color: '#EDEDED' }}
                    itemStyle={{ color: '#EDEDED' }}
                />
                <Bar dataKey="value" fill="#EDEDED" radius={[4, 4, 0, 0]} barSize={40} />
            </BarChart>
        </ResponsiveContainer>
    );
}
