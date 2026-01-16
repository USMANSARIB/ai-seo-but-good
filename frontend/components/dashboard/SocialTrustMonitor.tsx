"use client";

import React from 'react';
import {
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    ReferenceLine
} from 'recharts';

interface CommunityThread {
    id: string;
    source: 'Reddit' | 'Quora' | 'Hackernews';
    title: string;
    url: string;
    sentiment: 'positive' | 'neutral' | 'negative';
    impactScore: number; // 0-100 based on Karma/Age
    status: 'active' | 'outdated' | 'urgent';
    reason: string;
}

interface SentimentData {
    date: string;
    score: number; // -100 to 100
}

interface Props {
    threads: CommunityThread[];
    sentimentHistory: SentimentData[];
}

// Mock Data
const MOCK_THREADS: CommunityThread[] = [
    {
        id: 'th_1',
        source: 'Reddit',
        title: 'Is [Brand] worth it in 2025? (r/SaaS)',
        url: 'reddit.com/r/saas/...',
        sentiment: 'negative',
        impactScore: 85,
        status: 'urgent',
        reason: 'Top comment claims pricing is hidden. 240 upvotes.'
    },
    {
        id: 'th_2',
        source: 'Quora',
        title: 'Best alternatives to Salesforce?',
        url: 'quora.com/...',
        sentiment: 'positive',
        impactScore: 60,
        status: 'active',
        reason: 'Cited as top alternative for small biz.'
    },
    {
        id: 'th_3',
        source: 'Reddit',
        title: 'Security concern with API keys (r/sysadmin)',
        url: 'reddit.com/r/sysadmin/...',
        sentiment: 'negative',
        impactScore: 92,
        status: 'outdated',
        reason: 'Thread is 2 years old but still ranking #1 in search.'
    }
];

const MOCK_HISTORY: SentimentData[] = [
    { date: 'Jan 1', score: 10 },
    { date: 'Jan 5', score: 15 },
    { date: 'Jan 10', score: -20 }, // Dip due to bad thread
    { date: 'Jan 15', score: -5 },
    { date: 'Today', score: 5 },
];

export default function SocialTrustMonitor({ threads, sentimentHistory }: Props) {
    const threadData = threads && threads.length > 0 ? threads : MOCK_THREADS;
    const chartData = sentimentHistory && sentimentHistory.length > 0 ? sentimentHistory : MOCK_HISTORY;

    return (
        <div className="w-full border border-border bg-surface p-6">
            <div className="flex justify-between items-start mb-6">
                <div>
                    <h3 className="text-lg font-bold text-text-primary">Community Trust Monitor</h3>
                    <p className="text-sm text-text-secondary">Tracking the "Consensus Layer" (Reddit, Forums)</p>
                </div>
                <div className="text-right">
                    <span className="text-xs text-text-secondary uppercase">Net Sentiment</span>
                    <p className="text-xl font-bold text-yellow-500">Neutral (+5)</p>
                </div>
            </div>

            {/* 1. Pulse Chart */}
            <div className="h-[200px] mb-8 bg-background border border-border/50 p-2">
                <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={chartData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#333" vertical={false} />
                        <XAxis dataKey="date" hide />
                        <YAxis domain={[-100, 100]} hide />
                        <Tooltip
                            contentStyle={{ backgroundColor: '#111', border: '1px solid #333' }}
                            itemStyle={{ color: '#fff' }}
                        />
                        <ReferenceLine y={0} stroke="#666" strokeDasharray="3 3" />
                        <Line
                            type="monotone"
                            dataKey="score"
                            stroke="#3b82f6"
                            strokeWidth={2}
                            dot={{ fill: '#3b82f6' }}
                        />
                    </LineChart>
                </ResponsiveContainer>
                <p className="text-xs text-center text-text-secondary mt-2">30-Day Sentiment Trend</p>
            </div>

            {/* 2. Red Flag Threads */}
            <div>
                <h4 className="text-sm font-bold text-text-primary mb-3 text-red-400">🚨 Detected Risks (AI is reading these)</h4>
                <div className="space-y-3">
                    {threadData.filter(t => t.sentiment === 'negative' || t.status === 'outdated').map(thread => (
                        <div key={thread.id} className="p-3 bg-red-500/5 border border-red-500/20 flex justify-between items-start">
                            <div>
                                <div className="flex items-center gap-2 mb-1">
                                    <span className="text-[10px] font-bold bg-white/10 px-1.5 py-0.5 rounded text-text-secondary">
                                        {thread.source}
                                    </span>
                                    <a href="#" className="text-sm font-bold text-text-primary hover:underline truncate max-w-[250px]">
                                        {thread.title}
                                    </a>
                                </div>
                                <p className="text-xs text-text-secondary">{thread.reason}</p>
                            </div>

                            <div className="text-right flex flex-col items-end gap-1">
                                <span className="text-xs font-bold text-red-500">{thread.impactScore} Impact</span>
                                {thread.status === 'outdated' ? (
                                    <button className="text-[10px] px-2 py-1 bg-yellow-500/10 text-yellow-500 border border-yellow-500/20">
                                        Refresh Thread
                                    </button>
                                ) : (
                                    <button className="text-[10px] px-2 py-1 bg-red-500/10 text-red-500 border border-red-500/20">
                                        Counter Narrative
                                    </button>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
