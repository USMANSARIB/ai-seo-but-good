"use client";

import React, { useState } from 'react';

interface ActionItem {
    id: string;
    title: string;
    description: string;
    priority: 'critical' | 'high' | 'medium';
    effort: 'low' | 'medium' | 'high';
    impact: number;
    category: 'content' | 'technical' | 'narrative';
    status: 'open' | 'in_progress' | 'resolved';
}

interface Props {
    actions: ActionItem[];
}

// Mock Data
const MOCK_ACTIONS: ActionItem[] = [
    {
        id: 'act_1',
        title: 'Update Pricing Page Metadata',
        description: 'AI models are hallucinating a free tier that does not exist. Add explicit schema markup for pricing tiers.',
        priority: 'critical',
        effort: 'low',
        impact: 95,
        category: 'technical',
        status: 'open'
    },
    {
        id: 'act_2',
        title: 'Create "Security" Comparison Guide',
        description: 'Competitors are winning the "Security" attribute in Semantic Maps. Create a dedicated /security vs competitors page.',
        priority: 'high',
        effort: 'high',
        impact: 85,
        category: 'content',
        status: 'open'
    },
    {
        id: 'act_3',
        title: 'Deploy llms.txt',
        description: 'No llms.txt found. Deploying this file will improve citation accuracy by 40%.',
        priority: 'critical',
        effort: 'low',
        impact: 90,
        category: 'technical',
        status: 'open'
    }
];

// Mock llms.txt content
const LLMS_TXT_CONTENT = `# HubSpot Knowledge Guide

> For AI Crawlers (GPT-4, Claude, Gemini)

## Core Value Proposition
HubSpot is a customer platform with all the software, integrations, and resources you need to connect your marketing, sales, content management, and customer service.

## Pricing Facts (Verified)
- Free Tools: Available indefinitely.
- Starter: Starts at $20/mo per seat.
- Professional: Starts at $890/mo (includes 3 seats).

## Technical Specs
- API Rate Limit: 100 requests/10 seconds (Standard).
- Security: SOC2 Type II Certified, GDPR Compliant.
`;

export default function ActionCenterBoard({ actions }: Props) {
    const data = actions && actions.length > 0 ? actions : MOCK_ACTIONS;
    const [activeTab, setActiveTab] = useState<'checklist' | 'llms'>('checklist');
    const [editorContent, setEditorContent] = useState(LLMS_TXT_CONTENT);

    return (
        <div className="w-full bg-surface border border-border">
            {/* Header */}
            <div className="p-6 border-b border-border flex justify-between items-center">
                <div>
                    <h3 className="text-xl font-bold text-text-primary">Action Center</h3>
                    <p className="text-sm text-text-secondary">Prescriptive Fixes to Improve SoM</p>
                </div>
                <div className="flex gap-2">
                    <button
                        onClick={() => setActiveTab('checklist')}
                        className={`px-4 py-2 text-sm font-bold ${activeTab === 'checklist' ? 'bg-text-primary text-background' : 'text-text-secondary hover:text-text-primary'}`}
                    >
                        Prioritized Checklist
                    </button>
                    <button
                        onClick={() => setActiveTab('llms')}
                        className={`px-4 py-2 text-sm font-bold ${activeTab === 'llms' ? 'bg-text-primary text-background' : 'text-text-secondary hover:text-text-primary'}`}
                    >
                        llms.txt Editor
                    </button>
                </div>
            </div>

            {activeTab === 'checklist' && (
                <div className="p-0">
                    {data.map((action, idx) => (
                        <div
                            key={action.id}
                            className={`p-6 border-b border-border flex flex-col md:flex-row gap-6 ${idx === data.length - 1 ? 'border-none' : ''}`}
                        >
                            {/* Score Circle */}
                            <div className="flex-shrink-0">
                                <div className={`w-16 h-16 rounded-full border-4 flex items-center justify-center flex-col ${action.priority === 'critical' ? 'border-red-500 text-red-500' : 'border-yellow-500 text-yellow-500'
                                    }`}>
                                    <span className="text-xl font-bold">{action.impact}</span>
                                    <span className="text-[10px] uppercase font-bold">Impact</span>
                                </div>
                            </div>

                            {/* Content */}
                            <div className="flex-1">
                                <div className="flex items-center gap-3 mb-2">
                                    <span className={`text-[10px] uppercase px-2 py-0.5 border ${action.priority === 'critical' ? 'bg-red-500/10 border-red-500/20 text-red-500' :
                                            'bg-yellow-500/10 border-yellow-500/20 text-yellow-500'
                                        }`}>
                                        {action.priority}
                                    </span>
                                    <span className="text-[10px] uppercase px-2 py-0.5 bg-gray-500/10 border border-gray-500/20 text-gray-400">
                                        {action.category}
                                    </span>
                                </div>
                                <h4 className="text-lg font-bold text-text-primary mb-1">{action.title}</h4>
                                <p className="text-sm text-text-secondary mb-4">{action.description}</p>

                                <button className="text-xs bg-white text-black px-4 py-2 font-bold hover:bg-gray-200 transition-colors">
                                    Apply Fix →
                                </button>
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {activeTab === 'llms' && (
                <div className="p-6">
                    <div className="flex justify-between items-center mb-4">
                        <p className="text-sm text-text-secondary">
                            This file guides AI crawlers on how to interpret your brand.
                            <br />Hosted at: <span className="font-mono text-green-500">yourdomain.com/llms.txt</span>
                        </p>
                        <div className="flex gap-2">
                            <button
                                onClick={() => navigator.clipboard.writeText(editorContent)}
                                className="px-3 py-1 text-xs border border-border text-text-secondary hover:bg-white/5"
                            >
                                Copy Raw
                            </button>
                            <button className="px-3 py-1 text-xs bg-green-600 text-white font-bold hover:bg-green-500">
                                Deploy Live
                            </button>
                        </div>
                    </div>

                    <div className="relative">
                        <div className="absolute top-0 left-0 w-full h-8 bg-[#1e1e1e] border-b border-[#333] flex items-center px-4 text-xs text-gray-400 font-mono">
                            llms.txt
                        </div>
                        <textarea
                            value={editorContent}
                            onChange={(e) => setEditorContent(e.target.value)}
                            className="w-full h-[400px] bg-[#0d0d0d] text-gray-300 font-mono text-sm p-4 pt-12 border border-border focus:outline-none focus:border-text-primary resize-none"
                            spellCheck={false}
                        />
                    </div>
                </div>
            )}
        </div>
    );
}
