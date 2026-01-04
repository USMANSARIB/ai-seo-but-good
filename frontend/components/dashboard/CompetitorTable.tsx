"use client";

interface Competitor {
    name: string;
    som: number;
    trend: number;
}

export default function CompetitorTable({ data }: { data: Competitor[] }) {
    return (
        <div className="w-full">
            <div className="grid grid-cols-3 gap-4 border-b border-border pb-2 mb-2 text-xs font-mono text-text-secondary uppercase">
                <div>Brand</div>
                <div className="text-right">Share of Model</div>
                <div className="text-right">Trend (24h)</div>
            </div>
            <div className="flex flex-col gap-2">
                {data.map((item) => (
                    <div key={item.name} className="grid grid-cols-3 gap-4 py-2 border-b border-border/50 hover:bg-surface transition-colors items-center">
                        <div className="font-bold text-text-primary">{item.name}</div>
                        <div className="text-right font-mono text-text-secondary">{item.som}%</div>
                        <div className={`text-right font-mono text-xs ${item.trend >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                            {item.trend >= 0 ? '+' : ''}{item.trend}%
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
